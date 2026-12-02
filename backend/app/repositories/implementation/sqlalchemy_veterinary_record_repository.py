from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import selectinload

from app.models import Dog, MedicalAssignment, VeterinaryRecord

SORT_COLUMNS = {"examined_at": VeterinaryRecord.examined_at, "diagnosis": VeterinaryRecord.diagnosis}


class VeterinaryRecordRepository:
    def __init__(self, db):
        self.db = db

    async def create(self, veterinary_record: VeterinaryRecord) -> VeterinaryRecord:
        self.db.add(veterinary_record)
        await self.db.flush()
        await self.db.refresh(veterinary_record)

        return veterinary_record

    async def get_by_id(self, record_id: int):
        return await self.db.scalar(select(VeterinaryRecord).where(VeterinaryRecord.id == record_id).options(selectinload(VeterinaryRecord.dog).selectinload(Dog.images), selectinload(VeterinaryRecord.veterinarian)))

    async def list(self, filters, limit: int, offset: int, clinic_ids=None):
        query = select(VeterinaryRecord).outerjoin(Dog, VeterinaryRecord.dog_id == Dog.id).options(
            selectinload(VeterinaryRecord.dog).selectinload(Dog.images),
            selectinload(VeterinaryRecord.veterinarian),
        )
        conditions = []
        if clinic_ids is not None:
            conditions.append(VeterinaryRecord.medical_assignment_id.in_(select(MedicalAssignment.id).where(MedicalAssignment.clinic_id.in_(clinic_ids))))
        for name in ("dog_id", "medical_assignment_id"):
            value = getattr(filters, name, None)
            if value is not None:
                conditions.append(getattr(VeterinaryRecord, name) == value)
        if filters.examined_from is not None:
            conditions.append(VeterinaryRecord.examined_at >= filters.examined_from)
        if filters.examined_to is not None:
            conditions.append(VeterinaryRecord.examined_at <= filters.examined_to)
        if filters.search:
            pattern = f"%{filters.search}%"
            conditions.append(or_(Dog.dog_code.ilike(pattern), Dog.area_name.ilike(pattern), VeterinaryRecord.diagnosis.ilike(pattern), VeterinaryRecord.treatment.ilike(pattern), VeterinaryRecord.medication.ilike(pattern), VeterinaryRecord.notes.ilike(pattern)))
        if getattr(filters, "diagnosis", None): conditions.append(VeterinaryRecord.diagnosis.ilike(f"%{filters.diagnosis}%"))
        veterinarian_id = getattr(filters, "veterinarian_id", None)
        if veterinarian_id is not None: conditions.append(VeterinaryRecord.veterinarian_id == veterinarian_id)
        sort_column = SORT_COLUMNS.get(filters.sort_by, VeterinaryRecord.examined_at)
        ordering = asc if filters.order == "asc" else desc
        return (await self.db.scalars(query.where(*conditions).order_by(ordering(sort_column), VeterinaryRecord.id.desc()).limit(limit).offset(offset))).unique().all()

    async def count(self, filters, clinic_ids=None):
        query = select(func.count(VeterinaryRecord.id)).outerjoin(Dog, VeterinaryRecord.dog_id == Dog.id)
        conditions = []
        if clinic_ids is not None:
            conditions.append(VeterinaryRecord.medical_assignment_id.in_(select(MedicalAssignment.id).where(MedicalAssignment.clinic_id.in_(clinic_ids))))
        if filters.veterinarian_id is not None: conditions.append(VeterinaryRecord.veterinarian_id == filters.veterinarian_id)
        if filters.dog_id is not None: conditions.append(VeterinaryRecord.dog_id == filters.dog_id)
        if filters.examined_from: conditions.append(VeterinaryRecord.examined_at >= filters.examined_from)
        if filters.examined_to: conditions.append(VeterinaryRecord.examined_at <= filters.examined_to)
        if filters.search:
            pattern = f"%{filters.search}%"
            conditions.append(or_(Dog.dog_code.ilike(pattern), Dog.area_name.ilike(pattern), VeterinaryRecord.diagnosis.ilike(pattern), VeterinaryRecord.treatment.ilike(pattern), VeterinaryRecord.medication.ilike(pattern), VeterinaryRecord.notes.ilike(pattern)))
        if filters.diagnosis: conditions.append(VeterinaryRecord.diagnosis.ilike(f"%{filters.diagnosis}%"))
        return await self.db.scalar(query.where(*conditions)) or 0
