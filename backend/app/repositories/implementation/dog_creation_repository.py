from datetime import datetime

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Dog, DogCreationRequest


class DogCreationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, request_id: int, lock: bool = False) -> DogCreationRequest | None:
        query = select(DogCreationRequest).options(selectinload(DogCreationRequest.images), selectinload(DogCreationRequest.medical_assistance_requests), selectinload(DogCreationRequest.submitter)).where(DogCreationRequest.id == request_id)
        if lock:
            query = query.with_for_update()
        return await self.db.scalar(query)

    async def list(self, *, user_id: int | None, status: str | None, pincode: str | None, area: str | None, limit: int, offset: int, search: str | None = None, collar_status: str | None = None, source: str | None = None, date_from: datetime | None = None, date_to: datetime | None = None):
        query = select(DogCreationRequest).options(selectinload(DogCreationRequest.images), selectinload(DogCreationRequest.medical_assistance_requests), selectinload(DogCreationRequest.submitter))
        count_query = select(func.count()).select_from(DogCreationRequest)
        filters = []
        if user_id is not None:
            filters.append(DogCreationRequest.submitted_by == user_id)
        if status:
            filters.append(DogCreationRequest.status == status)
        if pincode:
            filters.append(DogCreationRequest.pincode == pincode)
        if area:
            filters.append(DogCreationRequest.area_name.ilike(f"%{area}%"))
        if search:
            term = f"%{search}%"
            filters.append(or_(DogCreationRequest.dog_code.ilike(term), DogCreationRequest.description.ilike(term), DogCreationRequest.area_name.ilike(term), DogCreationRequest.pincode.ilike(term)))
        if collar_status:
            filters.append(DogCreationRequest.collar_status == collar_status)
        if source == "independent":
            filters.append(DogCreationRequest.work_assignment_id.is_(None))
        elif source == "assignment":
            filters.append(DogCreationRequest.work_assignment_id.is_not(None))
        if date_from:
            filters.append(DogCreationRequest.created_at >= date_from)
        if date_to:
            filters.append(DogCreationRequest.created_at <= date_to)
        query = query.where(*filters).order_by(DogCreationRequest.created_at.desc()).limit(limit).offset(offset)
        return list((await self.db.scalars(query)).unique().all()), (await self.db.scalar(count_query.where(*filters)) or 0)

    async def max_reserved_number(self, pincode: str) -> int:
        registered = await self.db.scalar(select(func.max(Dog.dog_number)).where(Dog.pincode == pincode)) or 0
        reserved = await self.db.scalar(select(func.max(DogCreationRequest.dog_number)).where(DogCreationRequest.pincode == pincode)) or 0
        return max(registered, reserved)
