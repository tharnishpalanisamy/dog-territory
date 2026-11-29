from datetime import UTC, datetime

from sqlalchemy import or_, select
from sqlalchemy.orm import selectinload

from app.core import AssignmentStatus
from app.models import Report, Volunteer, WorkAssignment


class WorkAssignmentRepository:
    def __init__(self, db):
        self.db = db

    async def create(self, assignment) -> WorkAssignment:
        self.db.add(assignment)
        await self.db.flush()
        await self.db.refresh(assignment)

        return assignment

    async def get_all(self, filters, limit, offset) -> list[WorkAssignment]:
        # Report filters need an explicit join; otherwise SQLAlchemy adds a
        # disconnected reports table to the FROM clause.
        query = select(WorkAssignment).join(WorkAssignment.report)

        conditions = []

        if filters.search is not None:
            conditions.append(
                or_(
                    WorkAssignment.title.ilike(f"%{filters.search}%"),
                    WorkAssignment.description.ilike(f"%{filters.search}%"),
                )
            )

        if filters.report_id is not None:
            conditions.append(WorkAssignment.report_id == filters.report_id)
        if filters.task_type is not None:
            conditions.append(WorkAssignment.task_type == filters.task_type)
        if filters.priority is not None:
            conditions.append(WorkAssignment.priority == filters.priority)
        if filters.status is not None:
            conditions.append(WorkAssignment.status == filters.status)

        if filters.assigned_to is not None:
            conditions.append(WorkAssignment.assigned_to == filters.assigned_to)
        if filters.assigned_by is not None:
            conditions.append(WorkAssignment.assigned_by == filters.assigned_by)

        if filters.created_from is not None:
            conditions.append(WorkAssignment.created_at >= filters.created_from)
        if filters.created_to is not None:
            conditions.append(WorkAssignment.created_at <= filters.created_to)

        if filters.pincode is not None:
            conditions.append(Report.pincode == filters.pincode)
        if filters.state is not None:
            conditions.append(Report.state == filters.state)

        if filters.district is not None:
            conditions.append(Report.district == filters.district)

        if filters.area_name is not None:
            conditions.append(Report.area_name == filters.area_name)

        query = (
            query.where(*conditions)
            .order_by(WorkAssignment.created_at.desc(), WorkAssignment.id.desc())
            .limit(limit)
            .offset(offset)
        )

        result = await self.db.scalars(query)

        return result.all()

    async def get_available(
        self, filters, limit, offset, service_pincodes: list[str] | None = None
    ) -> list[WorkAssignment]:
        query = select(WorkAssignment).join(WorkAssignment.report)
        conditions = []

        conditions.append(WorkAssignment.status == AssignmentStatus.OPEN)
        conditions.append(WorkAssignment.assigned_to.is_(None))

        if service_pincodes is not None:
            if not service_pincodes:
                return []
            conditions.append(Report.pincode.in_(service_pincodes))

        if filters.state is not None:
            conditions.append(Report.state == filters.state)
        if service_pincodes is None and filters.district is not None:
            conditions.append(Report.district == filters.district)

        if filters.area_name is not None:
            conditions.append(Report.area_name == filters.area_name)

        if service_pincodes is None and filters.pincode is not None:
            conditions.append(Report.pincode == filters.pincode)

        if filters.priority is not None:
            conditions.append(WorkAssignment.priority == filters.priority)

        if filters.task_type is not None:
            conditions.append(WorkAssignment.task_type == filters.task_type)

        if filters.search is not None:
            conditions.append(
                or_(
                    WorkAssignment.title.ilike(f"%{filters.search}%"),
                    WorkAssignment.description.ilike(f"%{filters.search}%"),
                )
            )

        query = (
            query.where(*conditions)
            .order_by(WorkAssignment.created_at)
            .limit(limit)
            .offset(offset)
        )

        result = await self.db.scalars(query)

        return result.all()

    async def get_assignments_by_volunteer_id(
        self, id: int, filters
    ) -> list[WorkAssignment]:
        query = select(WorkAssignment).where(WorkAssignment.assigned_to == id)

        if filters.status is not None:
            query = query.where(WorkAssignment.status == filters.status)
        if filters.task_type is not None:
            query = query.where(WorkAssignment.task_type == filters.task_type)
        if filters.priority is not None:
            query = query.where(WorkAssignment.priority == filters.priority)
        if filters.dog_id is not None:
            query = query.where(WorkAssignment.dog_id == filters.dog_id)
        if filters.report_id is not None:
            query = query.where(WorkAssignment.report_id == filters.report_id)
        if filters.search is not None:
            query = query.where(
                or_(
                    WorkAssignment.title.ilike(f"%{filters.search}%"),
                    WorkAssignment.description.ilike(f"%{filters.search}%"),
                )
            )
        if filters.created_from is not None:
            query = query.where(WorkAssignment.created_at >= filters.created_from)
        if filters.created_to is not None:
            query = query.where(WorkAssignment.created_at <= filters.created_to)

        sort_column = getattr(WorkAssignment, filters.sort_by)
        sort_clause = sort_column.asc() if filters.sort_order == "asc" else sort_column.desc()
        query = query.order_by(sort_clause, WorkAssignment.id.desc()).offset(
            (filters.page - 1) * filters.page_size
        ).limit(filters.page_size)
        result = await self.db.scalars(query)
        return result.all()

    async def get_by_id(self, id) -> WorkAssignment | None:
        query = (
            select(WorkAssignment)
            .options(selectinload(WorkAssignment.report).selectinload(Report.dog))
            .where(WorkAssignment.id == id)
        )
        result = await self.db.scalar(query)
        return result

    async def get_volunteer_by_user_id(self, user_id: int) -> Volunteer | None:
        query = select(Volunteer).where(Volunteer.user_id == user_id)
        return await self.db.scalar(query)

    async def update_assigned_to(
        self, assignment: WorkAssignment, assigned_to: int, assigned_by: int
    ) -> WorkAssignment:

        assignment.assigned_to = assigned_to
        assignment.assigned_by = assigned_by
        assignment.status = AssignmentStatus.ASSIGNED
        await self.db.flush()
        await self.db.refresh(assignment)

        return assignment

    async def claim_assignment(
        self, assignment: WorkAssignment, assigned_to
    ) -> WorkAssignment:
        assignment.assigned_to = assigned_to
        assignment.accepted_at = datetime.now(UTC)
        assignment.status = AssignmentStatus.ACCEPTED
        await self.db.flush()
        await self.db.refresh(assignment)
        return assignment

    async def update_status(self, assignment, status) -> WorkAssignment:
        assignment.status = status
        await self.db.flush()
        await self.db.refresh(assignment)
        return assignment

    async def update(self, assignment: WorkAssignment, fields: dict) -> WorkAssignment:
        for field, value in fields.items():
            setattr(assignment, field, value)
        await self.db.flush()
        await self.db.refresh(assignment)
        return assignment

    async def delete(self, assignment: WorkAssignment) -> None:
        await self.db.delete(assignment)
        await self.db.flush()
