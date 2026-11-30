from collections.abc import Sequence

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import AssignmentStatus, VolunteerApprovalStatus, VolunteerAvailability
from app.models import Report, User, Volunteer, WorkAssignment


class VolunteerRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, volunteer: Volunteer) -> Volunteer:
        self.db.add(volunteer)

        await self.db.flush()
        await self.db.refresh(volunteer)

        return volunteer

    async def get_by_id(self, volunteer_id: int) -> Volunteer | None:
        result = await self.db.execute(
            select(Volunteer, User).join(User, Volunteer.user_id == User.id).where(Volunteer.id == volunteer_id)
        )
        row = result.first()
        if row is None:
            return None
        volunteer, user = row
        volunteer.username, volunteer.email = user.username, user.email
        return volunteer

    async def get_by_user_id(self, user_id: int) -> Volunteer | None:
        query = select(Volunteer).where(Volunteer.user_id == user_id)

        result = await self.db.scalars(query)

        return result.first()

    async def get_all(self, limit: int, offset: int) -> Sequence[Volunteer]:

        query = (
            select(Volunteer, User).join(User, Volunteer.user_id == User.id).order_by(Volunteer.id.desc()).offset(offset).limit(limit)
        )

        result = await self.db.execute(query)
        volunteers = []
        for volunteer, user in result.all():
            volunteer.username, volunteer.email = user.username, user.email
            volunteers.append(volunteer)
        return volunteers

    async def get_nearby(
        self,
        pincode: str,
        limit: int,
        offset: int,
        availability: VolunteerAvailability | None = None,
        search: str | None = None,
    ) -> Sequence[Volunteer]:
        query = (
            select(Volunteer)
            .join(User, Volunteer.user_id == User.id)
            .where(
                Volunteer.approval_status == VolunteerApprovalStatus.APPROVED,
                or_(
                    Volunteer.pincode == pincode,
                    Volunteer.service_pincodes.any(pincode),
                ),
            )
        )
        if availability is not None:
            query = query.where(Volunteer.availability == availability)
        if search:
            pattern = f"%{search.strip()}%"
            query = query.where(
                or_(User.username.ilike(pattern), Volunteer.area_name.ilike(pattern))
            )

        result = await self.db.scalars(
            query.order_by(Volunteer.id.desc()).offset(offset).limit(limit)
        )
        return result.all()

    async def update(
        self,
        volunteer: Volunteer,
        data: dict,
    ) -> Volunteer:

        for field, value in data.items():
            setattr(volunteer, field, value)

        await self.db.flush()
        await self.db.refresh(volunteer)

        return volunteer

    async def delete(self, volunteer: Volunteer) -> None:
        await self.db.delete(volunteer)
        await self.db.flush()

    async def get_total_volunteer(self) -> int:
        query = (
            select(func.count())
            .select_from(Volunteer)
            .where(Volunteer.approval_status == VolunteerApprovalStatus.APPROVED)
        )

        return await self.db.scalar(query)

    async def get_statistics(self, user: User):
        volunteer = await self.get_by_user_id(user.id)
        service_pincodes = set()
        if volunteer is not None:
            service_pincodes.update(volunteer.service_pincodes or [])
            if volunteer.pincode:
                service_pincodes.add(volunteer.pincode)

        available_tasks = func.count(WorkAssignment.id).filter(
            WorkAssignment.status == AssignmentStatus.OPEN,
            WorkAssignment.assigned_to.is_(None),
            Report.pincode.in_(service_pincodes) if service_pincodes else False,
        )

        query = select(
            func.count(WorkAssignment.id)
            .filter(WorkAssignment.assigned_to == user.id)
            .label("my_assignments"),
            available_tasks.label("available_tasks"),
            func.count(WorkAssignment.id)
            .filter(
                WorkAssignment.assigned_to == user.id,
                WorkAssignment.status == AssignmentStatus.IN_PROGRESS,
            )
            .label("in_progress"),
            func.count(WorkAssignment.id)
            .filter(
                WorkAssignment.assigned_to == user.id,
                WorkAssignment.status == AssignmentStatus.COMPLETED,
            )
            .label("completed"),
        ).select_from(WorkAssignment).join(Report, WorkAssignment.report_id == Report.id)

        result = await self.db.execute(query)

        return result.mappings().one()
