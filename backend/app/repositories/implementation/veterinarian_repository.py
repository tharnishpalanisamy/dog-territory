from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import MedicalAssignmentStatus, VeterinarianApprovalStatus
from app.models import MedicalAssignment, User, Veterinarian
from app.models.clinic import Clinic


class VeterinarianRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, veterinarian: Veterinarian) -> Veterinarian:
        self.db.add(veterinarian)
        await self.db.flush()
        await self.db.refresh(veterinarian)
        return veterinarian

    async def get_by_id(self, veterinarian_id: int) -> Veterinarian | None:
        result = await self.db.execute(
            select(Veterinarian, User)
            .join(User, Veterinarian.user_id == User.id)
            .where(Veterinarian.id == veterinarian_id)
        )
        row = result.first()
        if row is None:
            return None
        veterinarian, user = row
        veterinarian.username, veterinarian.email = user.username, user.email
        return veterinarian

    async def get_by_user_id(self, user_id: int) -> Veterinarian | None:
        result = await self.db.scalars(
            select(Veterinarian).where(Veterinarian.user_id == user_id)
        )
        return result.first()

    async def license_number_exists(
        self, license_number: str, exclude_id: int | None = None
    ) -> bool:
        query = select(Veterinarian.id).where(
            Veterinarian.license_number == license_number
        )
        if exclude_id is not None:
            query = query.where(Veterinarian.id != exclude_id)
        return await self.db.scalar(query) is not None

    async def get_all(
        self,
        approval_status: VeterinarianApprovalStatus | None,
        clinic_id: int | None,
        limit: int,
        offset: int,
        unassigned: bool = False,
    ) -> list[Veterinarian]:
        query = select(Veterinarian, User).join(User, Veterinarian.user_id == User.id)
        if approval_status is not None:
            query = query.where(Veterinarian.approval_status == approval_status)
        if clinic_id is not None:
            query = query.where(Veterinarian.clinic_id == clinic_id)
        if unassigned:
            query = query.where(Veterinarian.clinic_id.is_(None))
        elif clinic_id is None:
            query = query.where(Veterinarian.clinic_id.is_not(None))
        result = await self.db.execute(
            query.order_by(Veterinarian.created_at.desc(), Veterinarian.id.desc())
            .limit(limit)
            .offset(offset)
        )
        veterinarians = []
        for veterinarian, user in result.all():
            veterinarian.username, veterinarian.email = user.username, user.email
            veterinarians.append(veterinarian)
        return veterinarians

    async def get_nearby(
        self,
        pincode: str,
        limit: int,
        offset: int,
        search: str | None = None,
        specialization: str | None = None,
    ) -> list[Veterinarian]:
        query = (
            select(Veterinarian)
            .join(Clinic, Veterinarian.clinic_id == Clinic.id)
            .where(
                Veterinarian.approval_status == VeterinarianApprovalStatus.APPROVED,
                Veterinarian.clinic_id.is_not(None),
                Clinic.is_active.is_(True),
                Clinic.pincode == pincode,
            )
        )
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            query = query.where(
                or_(
                    Veterinarian.full_name.ilike(pattern),
                    Veterinarian.qualification.ilike(pattern),
                    Veterinarian.specialization.ilike(pattern),
                    Clinic.name.ilike(pattern),
                    Clinic.city.ilike(pattern),
                )
            )
        if specialization and specialization.strip():
            query = query.where(
                Veterinarian.specialization.ilike(f"%{specialization.strip()}%")
            )
        result = await self.db.scalars(
            query.order_by(Veterinarian.created_at.desc(), Veterinarian.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.all())

    async def update(self, veterinarian: Veterinarian, fields: dict) -> Veterinarian:
        for field, value in fields.items():
            setattr(veterinarian, field, value)
        await self.db.flush()
        await self.db.refresh(veterinarian)
        return veterinarian

    async def get_statistics(self, user: User):
        query = select(
            func.count(MedicalAssignment.id)
            .filter(MedicalAssignment.veterinarian_id == user.id)
            .label("assigned_dogs"),
            func.count(MedicalAssignment.id)
            .filter(
                MedicalAssignment.veterinarian_id == user.id,
                MedicalAssignment.status == MedicalAssignmentStatus.CLAIMED,
            )
            .label("pending"),
            func.count(MedicalAssignment.id)
            .filter(
                MedicalAssignment.veterinarian_id == user.id,
                MedicalAssignment.status == MedicalAssignmentStatus.IN_PROGRESS,
            )
            .label("ongoing"),
            func.count(MedicalAssignment.id)
            .filter(
                MedicalAssignment.veterinarian_id == user.id,
                MedicalAssignment.status == MedicalAssignmentStatus.COMPLETED,
            )
            .label("completed"),
        )

        result = await self.db.execute(query)
        return result.mappings().one()
