from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import CollarStatus, DogCreationStatus, DogMedicalCondition, DogVaccinationStatus
from app.models import Dog, DogCreationRequest, DogImage
from app.core.enums import DogCreationImageType
from app.repositories.implementation.dog_creation_repository import DogCreationRepository


class DogCreationService:
    def __init__(self, db: AsyncSession, repository: DogCreationRepository):
        self.db, self.repository = db, repository

    async def submit(self, values: dict, user_id: int) -> DogCreationRequest:
        assignment_id = values.get("work_assignment_id")
        if assignment_id:
            from app.models import WorkAssignment
            from app.core import AssignmentStatus, AssignmentType
            assignment = await self.db.get(WorkAssignment, assignment_id)
            if assignment is None or assignment.assigned_to != user_id or assignment.task_type != AssignmentType.DOG_IDENTIFICATION or assignment.status not in (AssignmentStatus.ACCEPTED, AssignmentStatus.IN_PROGRESS):
                raise HTTPException(403, "An active dog identification assignment is required")
        try:
            values["medical_condition"] = DogMedicalCondition(values.get("medical_condition", "unknown"))
        except ValueError:
            raise HTTPException(422, "Invalid medical condition")
        row = DogCreationRequest(**values, submitted_by=user_id)
        self.db.add(row)
        await self.db.commit()
        return await self.repository.get(row.id)

    async def reserve_code(self, request_id: int) -> DogCreationRequest:
        row = await self.repository.get(request_id, lock=True)
        if row is None: raise HTTPException(404, "Dog creation request not found")
        if row.status != DogCreationStatus.PENDING: raise HTTPException(409, "Only pending requests can be assigned a code")
        if row.dog_code:
            return row
        # Serialize reservations within a pincode so independently submitted requests never collide.
        await self.db.execute(text("SELECT pg_advisory_xact_lock(hashtext(:pin))"), {"pin": row.pincode})
        number = await self.repository.max_reserved_number(row.pincode) + 1
        row.dog_number, row.dog_code = number, f"{row.pincode}-{number:04d}"
        await self.db.commit()
        return row

    async def review(self, request_id: int, admin_id: int, action: str, reason: str | None = None, dog_id: int | None = None):
        row = await self.repository.get(request_id, lock=True)
        if row is None: raise HTTPException(404, "Dog creation request not found")
        if row.status != DogCreationStatus.PENDING: raise HTTPException(409, "Request has already been reviewed")
        if action == "reject":
            if not reason or not reason.strip(): raise HTTPException(422, "A rejection reason is required")
            row.status, row.rejection_reason = DogCreationStatus.REJECTED, reason.strip()
        elif action == "link":
            dog = await self.db.get(Dog, dog_id) if dog_id else None
            if dog is None: raise HTTPException(404, "Registered dog not found")
            row.status, row.dog_id = DogCreationStatus.LINKED, dog.id
        else:
            if row.dog_code is None or row.dog_number is None: raise HTTPException(409, "Reserve a dog code before approval")
            if row.latitude is None or row.longitude is None: raise HTTPException(422, "Coordinates are required before registration")
            if not row.state or not row.district or not row.area_name or not row.pincode: raise HTTPException(422, "Complete location details are required")
            dog = Dog(dog_code=row.dog_code, dog_number=row.dog_number, estimated_age=row.estimated_age, color=row.color,
                      description=row.description, is_sterilized=None, status="active", state=row.state,
                      district=row.district, area_name=row.area_name, pincode=row.pincode,
                      latitude=row.latitude, longitude=row.longitude, vaccination_status=DogVaccinationStatus.UNKNOWN, created_by=admin_id)
            self.db.add(dog)
            await self.db.flush()
            photos = [image for image in row.images if image.image_type == DogCreationImageType.DOG_PHOTO]
            for index, image in enumerate(photos):
                self.db.add(DogImage(dog_id=dog.id, storage_key=image.storage_key, image_url=image.image_url,
                                     uploaded_by=image.uploaded_by, is_primary=index == 0))
            row.dog_id, row.status = dog.id, DogCreationStatus.APPROVED
        if row.dog_id is not None:
            from app.models import MedicalAssignment, MedicalAssistanceRequest, VeterinaryRecord, DogCreationVaccinationArchive, DogVaccination
            medical_requests = await self.db.scalars(select(MedicalAssistanceRequest).where(MedicalAssistanceRequest.dog_creation_request_id == row.id))
            request_ids = []
            for medical_request in medical_requests:
                medical_request.dog_id = row.dog_id
                request_ids.append(medical_request.id)
            if request_ids:
                assignments = await self.db.scalars(select(MedicalAssignment).where(MedicalAssignment.medical_request_id.in_(request_ids)))
                for assignment in assignments:
                    assignment.dog_id = row.dog_id
            veterinary_records = await self.db.scalars(select(VeterinaryRecord).where(VeterinaryRecord.dog_creation_request_id == row.id))
            for record in veterinary_records:
                record.dog_id = row.dog_id
            archived = await self.db.scalars(select(DogCreationVaccinationArchive).where(DogCreationVaccinationArchive.dog_creation_request_id == row.id).order_by(DogCreationVaccinationArchive.administered_at.desc().nullslast(), DogCreationVaccinationArchive.id.desc()))
            for index, entry in enumerate(archived):
                administered_at = entry.administered_at or datetime.now(timezone.utc)
                vaccination = DogVaccination(dog_id=row.dog_id, veterinarian_id=entry.veterinarian_id,
                    vaccine_name=entry.vaccine_name, administered_at=administered_at,
                    next_due_date=entry.next_due_date, notes=entry.notes or "Migrated from provisional veterinary record",
                    legacy_veterinary_record_id=entry.veterinary_record_id)
                self.db.add(vaccination)
                await self.db.flush()
                entry.vaccination_id = vaccination.id
                dog = await self.db.get(Dog, row.dog_id)
                if index == 0:
                    dog.vaccination_status = DogVaccinationStatus.VACCINATED
                    dog.vaccination_date = administered_at
                    dog.next_booster_due_date = entry.next_due_date
        row.reviewed_by, row.reviewed_at = admin_id, datetime.now(timezone.utc)
        await self.db.commit()
        return row

    async def set_collar(self, request_id: int, user_id: int, status: str, failure_reason: str | None, admin: bool = False):
        row = await self.repository.get(request_id, lock=True)
        if row is None: raise HTTPException(404, "Dog creation request not found")
        if not admin and row.submitted_by != user_id: raise HTTPException(403, "You cannot update this request")
        if row.status != DogCreationStatus.PENDING: raise HTTPException(409, "Reviewed request collar details are locked")
        if status == "printed" and not admin: raise HTTPException(403, "Only admins can mark a tag printed")
        if status == "attached" and row.dog_code is None: raise HTTPException(409, "A dog code must be reserved before collar attachment")
        if status == "attached" and not any(image.image_type == DogCreationImageType.COLLAR_EVIDENCE for image in row.images):
            raise HTTPException(422, "Upload collar attachment evidence first")
        row.collar_status = CollarStatus(status)
        if status == "attached": row.collar_attached_at = datetime.now(timezone.utc)
        if failure_reason is not None: row.collar_failure_reason = failure_reason
        await self.db.commit()
        return row
