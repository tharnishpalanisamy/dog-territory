from datetime import UTC, datetime

from fastapi import HTTPException
from sqlalchemy import select, text

from app.core import UserRole, VeterinarianApprovalStatus, DogVaccinationStatus
from app.models import Clinic, Dog, DogVaccination, DogVaccinationAudit, MedicalAssignment, Veterinarian


class DogVaccinationService:
    def __init__(self, db, repository):
        self.db, self.repository = db, repository

    async def _authorize(self, user):
        if user.role == UserRole.ADMIN:
            return None
        vet = await self.db.scalar(select(Veterinarian).where(Veterinarian.user_id == user.id))
        if user.role != UserRole.VETERINARIAN or vet is None or vet.approval_status != VeterinarianApprovalStatus.APPROVED:
            raise HTTPException(403, "An approved veterinarian or administrator is required")
        return vet

    async def _clinic_ids(self, vet):
        if vet is None or vet.clinic_id is None or vet.approval_status != VeterinarianApprovalStatus.APPROVED:
            return []
        clinic = await self.db.get(Clinic, vet.clinic_id)
        return [vet.clinic_id] if clinic and clinic.is_active else []

    async def create(self, data, user):
        await self._authorize(user)
        if await self.db.get(Dog, data.dog_id) is None:
            raise HTTPException(404, "Registered dog not found")
        if user.role == UserRole.VETERINARIAN:
            veterinarian = await self._authorize(user)
            clinic_ids = await self._clinic_ids(veterinarian)
            if not clinic_ids:
                raise HTTPException(403, "An active clinic association is required")
            assignments = await self.db.scalars(select(MedicalAssignment).where(
                MedicalAssignment.dog_id == data.dog_id,
                MedicalAssignment.veterinarian_id == veterinarian.id,
                MedicalAssignment.clinic_id.in_(clinic_ids),
                MedicalAssignment.status.in_(["claimed", "in_progress"]),
            ))
            assignment = assignments.first()
            if not assignment:
                raise HTTPException(403, "Dog must have a medical assignment assigned to you")
        await self.db.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": data.dog_id})
        vet_user_id = user.id
        duplicate = await self.repository.find_duplicate(data.dog_id, vet_user_id, data.vaccine_name, data.administered_at)
        if duplicate:
            return duplicate
        try:
            row = DogVaccination(**data.model_dump(), veterinarian_id=vet_user_id, origin_assignment_id=assignment.id if user.role == UserRole.VETERINARIAN else None)
            await self.repository.create(row)
            dog = await self.db.get(Dog, data.dog_id)
            dog.vaccination_status = DogVaccinationStatus.VACCINATED
            dog.vaccination_date = data.administered_at
            dog.next_booster_due_date = data.next_due_date
            await self.db.commit()
            return row
        except Exception:
            await self.db.rollback()
            raise

    async def list(self, filters, limit, offset, user):
        await self._authorize(user)
        scope = getattr(filters, "scope", None) or "personal"
        if user.role == UserRole.VETERINARIAN:
            if scope not in ("personal", "clinic"):
                raise HTTPException(422, "Scope must be personal or clinic")
            vet = await self._authorize(user)
            filters = filters.model_copy(update={"veterinarian_id": user.id if scope == "personal" else None})
            clinic_ids = await self._clinic_ids(vet)
            if not clinic_ids:
                return await self.repository.list(filters, limit, offset, [])
        else:
            clinic_ids = None
        return await self.repository.list(filters, limit, offset, clinic_ids)

    async def get(self, vaccination_id, user):
        await self._authorize(user)
        row = await self.repository.get(vaccination_id)
        if row is None:
            raise HTTPException(404, "Vaccination not found")
        if user.role == UserRole.VETERINARIAN:
            vet = await self._authorize(user)
            clinic_ids = await self._clinic_ids(vet)
            authorized = await self.db.scalar(select(MedicalAssignment.id).where(
                MedicalAssignment.dog_id == row.dog_id,
                MedicalAssignment.clinic_id.in_(clinic_ids),
                MedicalAssignment.veterinarian_id == vet.id,
            ).limit(1)) if clinic_ids else None
            if row.veterinarian_id != user.id and authorized is None:
                raise HTTPException(404, "Vaccination not found")
        return row

    async def update(self, vaccination_id, data, user):
        await self._authorize(user)
        row = await self.get(vaccination_id, user)
        values = data.model_dump(exclude_unset=True)
        administered = values.get("administered_at", row.administered_at)
        due = values.get("next_due_date", row.next_due_date)
        if (administered.tzinfo is None or administered.utcoffset() is None or administered > datetime.now(UTC)
                or (due is not None and (due.tzinfo is None or due.utcoffset() is None or due < administered))):
            raise HTTPException(422, "Dates must include timezones and next due date cannot precede administration")
        try:
            self.db.add(DogVaccinationAudit(vaccination_id=row.id, changed_by=user.id, previous_values={
                "vaccine_name": row.vaccine_name, "dosage": row.dosage,
                "administered_at": row.administered_at.isoformat(),
                "next_due_date": row.next_due_date.isoformat() if row.next_due_date else None,
                "notes": row.notes,
            }))
            await self.repository.update(row, values)
            await self.db.commit()
            return row
        except Exception:
            await self.db.rollback()
            raise

    async def dog_history(self, dog_id, limit, offset, user):
        await self._authorize(user)
        if await self.db.get(Dog, dog_id) is None:
            raise HTTPException(404, "Registered dog not found")
        from app.schemas import DogVaccinationFilterParams
        filters = DogVaccinationFilterParams(dog_id=dog_id)
        if user.role == UserRole.VETERINARIAN:
            vet = await self._authorize(user)
            filters = filters.model_copy(update={"scope": "clinic"})
            return await self.repository.list(filters, limit, offset, await self._clinic_ids(vet))
        return await self.repository.list(filters, limit, offset)

    async def upcoming(self, due_before, limit, offset, user):
        await self._authorize(user)
        from app.schemas import DogVaccinationFilterParams
        filters = DogVaccinationFilterParams(due_after=datetime.now(UTC), due_before=due_before)
        if user.role == UserRole.VETERINARIAN:
            vet = await self._authorize(user)
            filters = filters.model_copy(update={"scope": "clinic"})
            return await self.repository.list(filters, limit, offset, await self._clinic_ids(vet))
        return await self.repository.list(filters, limit, offset)

    async def workspace_stats(self, user):
        from sqlalchemy import func
        from datetime import UTC
        vet = await self._authorize(user)
        now = datetime.now(UTC)
        mine = await self.db.scalar(select(func.count(DogVaccination.id)).where(DogVaccination.veterinarian_id == user.id)) or 0
        month = await self.db.scalar(select(func.count(DogVaccination.id)).where(DogVaccination.veterinarian_id == user.id, DogVaccination.administered_at >= now.replace(day=1, hour=0, minute=0, second=0, microsecond=0))) or 0
        clinic_ids = await self._clinic_ids(vet)
        clinic_scope = select(DogVaccination.id).where(DogVaccination.dog_id.in_(select(MedicalAssignment.dog_id).where(MedicalAssignment.clinic_id.in_(clinic_ids), MedicalAssignment.veterinarian_id == vet.id, MedicalAssignment.dog_id.is_not(None)))) if clinic_ids else None
        upcoming = overdue = 0
        if clinic_scope is not None:
            upcoming = await self.db.scalar(select(func.count(func.distinct(DogVaccination.id))).where(DogVaccination.id.in_(clinic_scope), DogVaccination.next_due_date >= now)) or 0
            overdue = await self.db.scalar(select(func.count(func.distinct(DogVaccination.id))).where(DogVaccination.id.in_(clinic_scope), DogVaccination.next_due_date < now)) or 0
        return {"my_vaccinations": mine, "vaccinations_this_month": month, "upcoming_boosters": upcoming, "overdue_boosters": overdue}
