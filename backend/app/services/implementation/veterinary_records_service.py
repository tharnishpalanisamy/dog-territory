from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload
from datetime import UTC, datetime

from app.core import DogVaccinationStatus, MedicalAssignmentStatus, UserRole, VeterinarianApprovalStatus
from app.exceptions import AssignmentNotFoundException, DogNotFoundException
from app.models import Clinic, Dog, DogCreationVaccinationArchive, DogVaccination, MedicalAssignment, MedicalAssistanceRequest, VeterinaryRecord, Veterinarian


class VeterinaryRecordService:
    def __init__(self, db, repository):
        self.db = db
        self.repository = repository

    async def _approved_veterinarian(self, user):
        veterinarian = await self.db.scalar(select(Veterinarian).where(Veterinarian.user_id == user.id))
        if user.role != UserRole.VETERINARIAN or veterinarian is None or veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED:
            from app.exceptions import NotAuthorizedException
            raise NotAuthorizedException("An approved veterinarian profile is required")
        return veterinarian

    async def _clinic_ids(self, veterinarian):
        if veterinarian is None or veterinarian.clinic_id is None or veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED:
            return []
        clinic = await self.db.get(Clinic, veterinarian.clinic_id)
        return [veterinarian.clinic_id] if clinic and clinic.is_active else []

    async def create_veterinary_record(self, data, user):
        veterinarian = await self._approved_veterinarian(user)
        assignment = await self.db.get(MedicalAssignment, data.medical_assignment_id) if data.medical_assignment_id else None
        provisional_id = None
        dog_id = data.dog_id
        if not data.medical_assignment_id:
            from app.exceptions import NotAuthorizedException
            raise NotAuthorizedException("A medical assignment assigned to you is required")
        if data.medical_assignment_id:
            if assignment is None:
                raise AssignmentNotFoundException(f"Medical assignment {data.medical_assignment_id} not found")
            if assignment.veterinarian_id != veterinarian.id or assignment.status != MedicalAssignmentStatus.IN_PROGRESS:
                from app.exceptions import NotAuthorizedException
                raise NotAuthorizedException("An in progress assignment assigned to you is required")
            if assignment.clinic_id != veterinarian.clinic_id:
                from app.exceptions import NotAuthorizedException
                raise NotAuthorizedException("The assignment is outside your clinic")
            medical_request = await self.db.get(MedicalAssistanceRequest, assignment.medical_request_id) if assignment.medical_request_id else None
            case_dog_id = assignment.dog_id or (medical_request.dog_id if medical_request else None)
            if case_dog_id is not None and data.dog_id not in (None, case_dog_id):
                from app.exceptions import NotAuthorizedException
                raise NotAuthorizedException("Record dog does not match the assigned case")
            dog_id = dog_id or case_dog_id
            provisional_id = (
                medical_request.dog_creation_request_id
                if dog_id is None and medical_request else None
            )
        if dog_id is not None and await self.db.get(Dog, dog_id) is None:
            raise DogNotFoundException(f"Registered dog {dog_id} not found")
        if dog_id is None and provisional_id is None:
            from app.exceptions import NotAuthorizedException
            raise NotAuthorizedException("The veterinary record must reference a registered dog or assigned pending dog")
        if data.vaccination_administered and data.vaccination_date is None:
            from fastapi import HTTPException
            raise HTTPException(422, "Vaccination date is required when vaccination was administered")
        if data.vaccination_date and data.next_booster_due_date and data.next_booster_due_date < data.vaccination_date:
            from fastapi import HTTPException
            raise HTTPException(422, "Next booster date cannot precede vaccination date")
        values = data.model_dump(exclude={"medical_assignment_id", "dog_id", "examined_at", "vaccination_administered", "vaccination_date", "next_booster_due_date"})
        record_values = {**values, "medical_assignment_id": assignment.id if assignment else None,
            "assignment_id": assignment.work_assignment_id if assignment else None, "dog_id": dog_id,
            "dog_creation_request_id": provisional_id, "veterinarian_id": user.id}
        if data.examined_at is not None:
            record_values["examined_at"] = data.examined_at
        veterinary_record = VeterinaryRecord(**record_values)

        try:
            result = await self.repository.create(veterinary_record)
            if data.vaccination_administered:
                if dog_id is not None:
                    dog_vaccination = DogVaccination(dog_id=dog_id, veterinarian_id=user.id,
                        vaccine_name="Legacy vaccination", administered_at=data.vaccination_date,
                        next_due_date=data.next_booster_due_date, notes=data.notes,
                        legacy_veterinary_record_id=result.id)
                    self.db.add(dog_vaccination)
                    dog = await self.db.get(Dog, dog_id)
                    dog.vaccination_status = DogVaccinationStatus.VACCINATED
                    dog.vaccination_date = data.vaccination_date
                    dog.next_booster_due_date = data.next_booster_due_date
                elif provisional_id is not None:
                    self.db.add(DogCreationVaccinationArchive(veterinary_record_id=result.id,
                        dog_creation_request_id=provisional_id, veterinarian_id=user.id,
                        vaccine_name="Legacy vaccination", administered_at=data.vaccination_date,
                        next_due_date=data.next_booster_due_date, notes=data.notes))
            await self.db.commit()

            return result
        except Exception:
            await self.db.rollback()
            raise

    async def get_record(self, record_id, user):
        if user.role == UserRole.VETERINARIAN:
            await self._approved_veterinarian(user)
        elif user.role != UserRole.ADMIN:
            from app.exceptions import NotAuthorizedException
            raise NotAuthorizedException("Veterinarian or administrator access is required")
        record = await self.repository.get_by_id(record_id)
        if record is None:
            from app.exceptions import NotAuthorizedException
            raise NotAuthorizedException("Veterinary record not found")
        clinic_ids = await self._clinic_ids(await self._approved_veterinarian(user)) if user.role == UserRole.VETERINARIAN else []
        linked = False
        if clinic_ids and record.medical_assignment_id:
            assignment = await self.db.get(MedicalAssignment, record.medical_assignment_id)
            linked = assignment is not None and assignment.clinic_id in clinic_ids
        if user.role == UserRole.ADMIN or (record.veterinarian_id == user.id and (not clinic_ids or linked)) or linked:
            return record
        from app.exceptions import NotAuthorizedException
        raise NotAuthorizedException("You are not authorized to view this veterinary record")

    async def list_records(self, filters, limit, offset, user):
        veterinarian = await self._approved_veterinarian(user) if user.role == UserRole.VETERINARIAN else None
        if user.role not in (UserRole.ADMIN, UserRole.VETERINARIAN):
            from app.exceptions import NotAuthorizedException
            raise NotAuthorizedException("Veterinarian or administrator access is required")
        scope = getattr(filters, "scope", None) or "personal"
        if veterinarian:
            if scope not in ("personal", "clinic"):
                from fastapi import HTTPException
                raise HTTPException(422, "Scope must be personal or clinic")
            filters = filters.model_copy(update={"veterinarian_id": user.id if scope == "personal" else None})
            if scope == "personal":
                clinic_ids = None
            else:
                clinic_ids = await self._clinic_ids(veterinarian)
                if not clinic_ids:
                    clinic_ids = []
        else:
            clinic_ids = None
        rows = await self.repository.list(filters, limit, offset, clinic_ids)
        return rows

    async def workspace_stats(self, user):
        veterinarian = await self._approved_veterinarian(user)
        clinic_ids = await self._clinic_ids(veterinarian)
        base = select(func.count(VeterinaryRecord.id)).where(VeterinaryRecord.veterinarian_id == user.id)
        total = await self.db.scalar(base) or 0
        patients = await self.db.scalar(select(func.count(func.distinct(VeterinaryRecord.dog_id))).where(VeterinaryRecord.veterinarian_id == user.id, VeterinaryRecord.dog_id.is_not(None))) or 0
        now = datetime.now(UTC)
        month = await self.db.scalar(base.where(VeterinaryRecord.examined_at >= now.replace(day=1, hour=0, minute=0, second=0, microsecond=0))) or 0
        clinic_count = 0
        if clinic_ids:
            clinic_count = await self.db.scalar(select(func.count(func.distinct(VeterinaryRecord.id))).where(VeterinaryRecord.medical_assignment_id.in_(select(MedicalAssignment.id).where(MedicalAssignment.clinic_id.in_(clinic_ids))))) or 0
        return {"my_records": total, "my_patients": patients, "records_this_month": month, "clinic_records": clinic_count}

    async def get_dog_options(self, user, search=None):
        veterinarian = await self._approved_veterinarian(user)
        query = select(Dog).join(MedicalAssignment, MedicalAssignment.dog_id == Dog.id).where(
            MedicalAssignment.clinic_id == veterinarian.clinic_id,
            MedicalAssignment.veterinarian_id == veterinarian.id,
            MedicalAssignment.status == MedicalAssignmentStatus.IN_PROGRESS,
        ).distinct().options(selectinload(Dog.images)).order_by(Dog.dog_code).limit(50)
        if search:
            pattern = f"%{search}%"
            query = query.where(or_(Dog.dog_code.ilike(pattern), Dog.area_name.ilike(pattern)))
        dogs = (await self.db.scalars(query)).all()
        return [{"id": dog.id, "dog_code": dog.dog_code, "name": dog.area_name, "image_url": dog.image_url} for dog in dogs]

    async def get_assignment_options(self, user):
        veterinarian = await self._approved_veterinarian(user)
        rows = (await self.db.scalars(select(MedicalAssignment).where(MedicalAssignment.veterinarian_id == veterinarian.id, MedicalAssignment.clinic_id == veterinarian.clinic_id, MedicalAssignment.status == MedicalAssignmentStatus.IN_PROGRESS).order_by(MedicalAssignment.id.desc()))).all()
        return [{"id": row.id, "title": row.title, "dog_id": row.dog_id} for row in rows]

    async def dog_history(self, dog_id, limit, offset, user):
        from app.schemas import VeterinaryRecordFilterParams
        filters = VeterinaryRecordFilterParams(dog_id=dog_id)
        if user.role == UserRole.VETERINARIAN:
            filters = filters.model_copy(update={"scope": "clinic"})
        return await self.list_records(filters, limit, offset, user)
