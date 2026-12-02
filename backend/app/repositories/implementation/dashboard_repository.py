from sqlalchemy import func, literal, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import AssignmentStatus, ReportStatus, VolunteerApprovalStatus
from app.models import Dog, Report, User, Volunteer, WorkAssignment


class DashboardRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_statistics(self, user: User):

        dogs_nearby_query = (
            select(func.count(Dog.id))
            .where(Dog.pincode == user.pincode)
            .scalar_subquery()
            if user.pincode
            else select(literal(None)).scalar_subquery()
        )

        query = select(
            dogs_nearby_query.label("dogs_nearby"),
            select(func.count(Report.id))
            .where(Report.reporter_id == user.id)
            .scalar_subquery()
            .label("my_reports"),
            select(func.count(Report.id))
            .where(
                Report.reporter_id == user.id,
                Report.status == ReportStatus.IN_PROGRESS,
            )
            .scalar_subquery()
            .label("under_review"),
            select(func.count(Report.id))
            .where(
                Report.reporter_id == user.id,
                Report.status == ReportStatus.RESOLVED,
            )
            .scalar_subquery()
            .label("resolved"),
        )

        result = await self.db.execute(query)
        return result.mappings().one()

    async def get_volunteer_statistics(self, user: User):
        volunteer = await self.db.scalar(select(Volunteer).where(Volunteer.user_id == user.id))
        if volunteer is None:
            return {"my_assignments": 0, "available_tasks": 0, "in_progress": 0, "completed": 0}
        in_scope = Report.pincode.in_(list(dict.fromkeys([*(volunteer.service_pincodes or []), volunteer.pincode])))
        mine = select(func.count(WorkAssignment.id)).where(WorkAssignment.assigned_to == user.id)
        return {
            "my_assignments": await self.db.scalar(mine) or 0,
            "available_tasks": await self.db.scalar(select(func.count(WorkAssignment.id)).join(Report).where(WorkAssignment.status == AssignmentStatus.OPEN, WorkAssignment.assigned_to.is_(None), in_scope)) or 0,
            "in_progress": await self.db.scalar(mine.where(WorkAssignment.status.in_([AssignmentStatus.ACCEPTED, AssignmentStatus.IN_PROGRESS]))) or 0,
            "completed": await self.db.scalar(mine.where(WorkAssignment.status == AssignmentStatus.COMPLETED)) or 0,
        }

    async def get_veterinarian_statistics(self, user: User): ...

    async def get_admin_statistics(self, user: User) -> dict[str, int]:
        query = select(
            select(func.count(Dog.id)).scalar_subquery().label("total_dogs"),
            select(func.count(Report.id))
            .where(Report.status == ReportStatus.PENDING)
            .scalar_subquery()
            .label("pending_reports"),
            select(func.count(Volunteer.id))
            .where(Volunteer.approval_status == VolunteerApprovalStatus.APPROVED)
            .scalar_subquery()
            .label("approved_volunteers"),
            select(func.count(Volunteer.id))
            .where(Volunteer.approval_status == VolunteerApprovalStatus.PENDING)
            .scalar_subquery()
            .label("pending_applications"),
            select(func.count(WorkAssignment.id))
            .where(WorkAssignment.status == AssignmentStatus.OPEN)
            .scalar_subquery()
            .label("available_assignments"),
            select(func.count(WorkAssignment.id))
            .where(WorkAssignment.status == AssignmentStatus.ACCEPTED)
            .scalar_subquery()
            .label("accepted_assignments"),
            select(func.count(WorkAssignment.id))
            .where(WorkAssignment.status == AssignmentStatus.IN_PROGRESS)
            .scalar_subquery()
            .label("in_progress_assignments"),
            select(func.count(WorkAssignment.id))
            .where(WorkAssignment.status == AssignmentStatus.COMPLETED)
            .scalar_subquery()
            .label("completed_assignments"),
        )
        result = await self.db.execute(query)
        statistics = dict(result.mappings().one())

        pending_applications_query = (
            select(
                Volunteer.id,
                Volunteer.user_id,
                Volunteer.state,
                Volunteer.district,
                Volunteer.area_name,
                Volunteer.created_at,
                User.username,
                User.email,
            )
            .join(User, User.id == Volunteer.user_id)
            .where(Volunteer.approval_status == VolunteerApprovalStatus.PENDING)
            .order_by(Volunteer.created_at.desc())
            .limit(4)
        )
        applications_result = await self.db.execute(pending_applications_query)
        statistics["recent_applications"] = [
            {**dict(application), "created_at": application["created_at"].isoformat()}
            for application in applications_result.mappings().all()
        ]

        recent_reports_query = (
            select(
                Report.id,
                Report.report_type,
                Report.description,
                Report.state,
                Report.district,
                Report.area_name,
                Report.status,
                Report.created_at,
            )
            .order_by(Report.created_at.desc())
            .limit(4)
        )
        reports_result = await self.db.execute(recent_reports_query)
        statistics["recent_reports"] = [
            {
                **dict(report),
                "report_type": report["report_type"].value,
                "status": report["status"].value,
                "created_at": report["created_at"].isoformat(),
            }
            for report in reports_result.mappings().all()
        ]
        return statistics
