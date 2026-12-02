from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import selectinload

from app.models import Dog, DogVaccination, MedicalAssignment

SORT_COLUMNS = {"administered_at": DogVaccination.administered_at, "next_due_date": DogVaccination.next_due_date, "vaccine_name": DogVaccination.vaccine_name}


class DogVaccinationRepository:
    def __init__(self, db):
        self.db = db

    async def create(self, row):
        self.db.add(row)
        await self.db.flush()
        await self.db.refresh(row)
        return row

    async def get(self, vaccination_id):
        return await self.db.scalar(select(DogVaccination).where(DogVaccination.id == vaccination_id).options(selectinload(DogVaccination.dog).selectinload(Dog.images), selectinload(DogVaccination.veterinarian)))

    async def find_duplicate(self, dog_id, veterinarian_id, name, administered_at):
        return await self.db.scalar(select(DogVaccination).where(
            DogVaccination.dog_id == dog_id,
            DogVaccination.veterinarian_id == veterinarian_id,
            DogVaccination.vaccine_name == name,
            DogVaccination.administered_at == administered_at,
        ))

    async def list(self, filters, limit, offset, clinic_ids=None):
        query = select(DogVaccination).join(Dog, DogVaccination.dog_id == Dog.id).options(selectinload(DogVaccination.dog).selectinload(Dog.images), selectinload(DogVaccination.veterinarian))
        conditions = []
        if clinic_ids is not None:
            conditions.append(DogVaccination.origin_assignment_id.in_(select(MedicalAssignment.id).where(MedicalAssignment.clinic_id.in_(clinic_ids), MedicalAssignment.veterinarian_id == filters.veterinarian_id if filters.veterinarian_id is not None else True)))
        for field in ("dog_id",):
            value = getattr(filters, field, None)
            if value is not None:
                conditions.append(getattr(DogVaccination, field) == value)
        if filters.vaccine_name:
            conditions.append(DogVaccination.vaccine_name.ilike(f"%{filters.vaccine_name}%"))
        for name, operator in (("administered_from", lambda c,v:c>=v), ("administered_to", lambda c,v:c<=v), ("due_before", lambda c,v:c<=v), ("due_after", lambda c,v:c>=v)):
            value = getattr(filters, name, None)
            if value is not None:
                col = DogVaccination.administered_at if name.startswith("administered") else DogVaccination.next_due_date
                conditions.append(operator(col, value))
        if filters.search:
            p = f"%{filters.search}%"
            conditions.append(or_(DogVaccination.vaccine_name.ilike(p), DogVaccination.notes.ilike(p), Dog.dog_code.ilike(p), Dog.area_name.ilike(p)))
        if filters.status == "upcoming": conditions.append(DogVaccination.next_due_date >= func.now())
        if filters.status == "overdue": conditions.append(DogVaccination.next_due_date < func.now())
        if filters.veterinarian_id is not None: conditions.append(DogVaccination.veterinarian_id == filters.veterinarian_id)
        sort_column = SORT_COLUMNS.get(filters.sort_by, DogVaccination.administered_at)
        ordering = asc if filters.order == "asc" else desc
        return (await self.db.scalars(query.where(*conditions).order_by(ordering(sort_column), DogVaccination.id.desc()).limit(limit).offset(offset))).unique().all()

    async def count(self, filters, clinic_ids=None):
        query = select(func.count(func.distinct(DogVaccination.id))).join(Dog, DogVaccination.dog_id == Dog.id)
        conditions = []
        if clinic_ids is not None:
            conditions.append(DogVaccination.origin_assignment_id.in_(select(MedicalAssignment.id).where(MedicalAssignment.clinic_id.in_(clinic_ids), MedicalAssignment.veterinarian_id == filters.veterinarian_id if filters.veterinarian_id is not None else True)))
        if filters.dog_id is not None: conditions.append(DogVaccination.dog_id == filters.dog_id)
        if filters.veterinarian_id is not None: conditions.append(DogVaccination.veterinarian_id == filters.veterinarian_id)
        if filters.vaccine_name: conditions.append(DogVaccination.vaccine_name.ilike(f"%{filters.vaccine_name}%"))
        if filters.administered_from: conditions.append(DogVaccination.administered_at >= filters.administered_from)
        if filters.administered_to: conditions.append(DogVaccination.administered_at <= filters.administered_to)
        if filters.due_after: conditions.append(DogVaccination.next_due_date >= filters.due_after)
        if filters.due_before: conditions.append(DogVaccination.next_due_date <= filters.due_before)
        if filters.status == "upcoming": conditions.append(DogVaccination.next_due_date >= func.now())
        if filters.status == "overdue": conditions.append(DogVaccination.next_due_date < func.now())
        if filters.search:
            p = f"%{filters.search}%"
            conditions.append(or_(DogVaccination.vaccine_name.ilike(p), DogVaccination.notes.ilike(p), Dog.dog_code.ilike(p), Dog.area_name.ilike(p)))
        return await self.db.scalar(query.where(*conditions)) or 0

    async def update(self, row, values):
        for key, value in values.items():
            setattr(row, key, value)
        await self.db.flush()
        await self.db.refresh(row)
        return row
