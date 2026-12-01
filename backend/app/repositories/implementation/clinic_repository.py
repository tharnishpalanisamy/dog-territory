from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import (
    Clinic,
    ClinicRegistrationRequest,
    MedicalAssignment,
    Veterinarian,
)
from app.schemas import ClinicFilterParams


class ClinicRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, clinic: Clinic) -> Clinic:
        self.db.add(clinic)
        await self.db.flush()
        await self.db.refresh(clinic)
        return clinic

    async def get_by_id(self, clinic_id: int) -> Clinic | None:
        result = await self.db.scalars(
            select(Clinic)
            .options(
                selectinload(Clinic.veterinarians),
                selectinload(Clinic.medical_assignments).selectinload(
                    MedicalAssignment.updates
                ),
            )
            .where(Clinic.id == clinic_id)
        )
        return result.first()

    async def create_request(
        self, request: ClinicRegistrationRequest
    ) -> ClinicRegistrationRequest:
        self.db.add(request)
        await self.db.flush()
        await self.db.refresh(request)
        return request

    async def get_request(
        self, request_id: int, *, lock: bool = False
    ) -> ClinicRegistrationRequest | None:
        query = select(ClinicRegistrationRequest).where(
            ClinicRegistrationRequest.id == request_id
        )
        if lock:
            query = query.with_for_update()
        return await self.db.scalar(query)

    async def list_requests(
        self, *, submitter_id: int | None = None, limit: int = 50, offset: int = 0
    ):
        query = select(ClinicRegistrationRequest)
        if submitter_id is not None:
            query = query.where(ClinicRegistrationRequest.submitted_by == submitter_id)
        return list(
            (
                await self.db.scalars(
                    query.order_by(
                        ClinicRegistrationRequest.created_at.desc(),
                        ClinicRegistrationRequest.id.desc(),
                    )
                    .limit(limit)
                    .offset(offset)
                )
            ).all()
        )

    async def delete_request(self, request: ClinicRegistrationRequest) -> None:
        await self.db.delete(request)
        await self.db.flush()

    @staticmethod
    def _conditions(filters: ClinicFilterParams):
        conditions = []
        if filters.city is not None:
            conditions.append(Clinic.city.ilike(filters.city))
        if filters.state is not None:
            conditions.append(Clinic.state.ilike(filters.state))
        if filters.pincode is not None:
            conditions.append(Clinic.pincode == filters.pincode)
        if filters.is_active is not None:
            conditions.append(Clinic.is_active == filters.is_active)
        if filters.search is not None:
            conditions.append(Clinic.name.ilike(f"%{filters.search}%"))
        return conditions

    async def get_all(
        self, filters: ClinicFilterParams, limit: int, offset: int
    ) -> list[Clinic]:
        query = select(Clinic)
        result = await self.db.scalars(
            query.options(selectinload(Clinic.veterinarians))
            .where(*self._conditions(filters))
            .order_by(Clinic.name, Clinic.id)
            .limit(limit)
            .offset(offset)
        )
        return result.all()

    async def count(self, filters: ClinicFilterParams) -> int:
        return int(
            await self.db.scalar(
                select(func.count(Clinic.id)).where(*self._conditions(filters))
            )
            or 0
        )

    async def statistics(self) -> dict[str, int]:
        result = await self.db.execute(
            select(
                func.count(Clinic.id),
                func.count(Clinic.id).filter(Clinic.is_active.is_(True)),
                func.count(Clinic.id).filter(Clinic.is_active.is_(False)),
                func.count(Clinic.id).filter(
                    Clinic.id.in_(select(Veterinarian.clinic_id).distinct())
                ),
            )
        )
        total, active, inactive, with_vets = result.one()
        return {
            "total": total,
            "active": active,
            "inactive": inactive,
            "with_veterinarians": with_vets,
            "without_veterinarians": total - with_vets,
        }

    async def update(self, clinic: Clinic, fields: dict) -> Clinic:
        for field, value in fields.items():
            setattr(clinic, field, value)
        await self.db.flush()
        await self.db.refresh(clinic)
        return clinic

    async def delete(self, clinic: Clinic) -> None:
        await self.db.delete(clinic)
        await self.db.flush()
