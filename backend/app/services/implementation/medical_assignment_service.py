from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    MedicalAssignmentStatus,
    UserRole,
    VeterinarianApprovalStatus,
    VolunteerApprovalStatus,
)
from app.exceptions import (
    AssignmentNotFoundException,
    NotAuthorizedException,
    VolunteerNotApprovedException,
    VolunteerNotFoundException,
)
from app.models import Clinic, MedicalAssignment, User, Veterinarian
from app.repositories.protocols import (
    MedicalAssignmentRepositoryProtocol,
    WorkAssignmentRepositoryProtocol,
)
from app.schemas import MedicalAssignmentCreate, MedicalAssignmentFilterParams


class MedicalAssignmentService:
    def __init__(
        self,
        db: AsyncSession,
        repository: MedicalAssignmentRepositoryProtocol,
        work_assignment_repository: WorkAssignmentRepositoryProtocol | None = None,
    ):
        self.db = db
        self.repository = repository
        self.work_assignment_repository = work_assignment_repository

    async def create(
        self, data: MedicalAssignmentCreate, user: User
    ) -> MedicalAssignment:
        if user.role != UserRole.VOLUNTEER:
            raise NotAuthorizedException("Only volunteers can admit dogs to a clinic")
        await self._require_approved_volunteer(user)
        clinic = await self.db.get(Clinic, data.clinic_id)
        if clinic is None:
            raise NotAuthorizedException("Selected clinic does not exist")
        if not clinic.is_active:
            raise NotAuthorizedException(
                "New medical assignments require an active clinic"
            )
        if data.veterinarian_id is not None:
            veterinarian = await self.db.get(Veterinarian, data.veterinarian_id)
            if (
                veterinarian is None
                or veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED
                or veterinarian.clinic_id != clinic.id
            ):
                raise NotAuthorizedException(
                    "Select an approved veterinarian at the chosen clinic"
                )
        assignment = MedicalAssignment(
            **data.model_dump(exclude={"veterinarian_id"}),
            created_by=user.id,
            volunteer_id=user.id,
            veterinarian_id=data.veterinarian_id,
        )
        try:
            result = await self.repository.create(assignment)
            await self.db.commit()
            return await self.repository.get_by_id(result.id) or result
        except Exception:
            await self.db.rollback()
            raise

    async def get_all(
        self,
        filters: MedicalAssignmentFilterParams,
        limit: int,
        offset: int,
        user: User | None = None,
    ) -> list[MedicalAssignment]:
        if user and user.role == UserRole.VETERINARIAN:
            veterinarian = await self.repository.get_veterinarian_for_user(user.id)
            if (
                veterinarian is None
                or veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED
            ):
                raise NotAuthorizedException(
                    "An approved veterinarian profile is required"
                )
            filters = MedicalAssignmentFilterParams(
                **{
                    **filters.model_dump(),
                    "clinic_id": veterinarian.clinic_id,
                    "veterinarian_id": veterinarian.id,
                }
            )
        elif user and user.role == UserRole.VOLUNTEER:
            await self._require_approved_volunteer(user)
            filters = MedicalAssignmentFilterParams(
                **{**filters.model_dump(), "volunteer_id": user.id}
            )
        return await self.repository.get_all(filters, limit, offset)

    async def get_available_for_veterinarian(
        self, limit: int, offset: int, user: User, filters: MedicalAssignmentFilterParams | None = None
    ) -> list[MedicalAssignment]:
        veterinarian = await self.repository.get_veterinarian_for_user(user.id)
        if (
            user.role != UserRole.VETERINARIAN
            or veterinarian is None
            or veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED
            or veterinarian.clinic_id is None
        ):
            raise NotAuthorizedException(
                "An approved veterinarian profile with a clinic is required"
            )
        return await self.repository.get_available_for_veterinarian(
            veterinarian.clinic_id, veterinarian.id, filters, limit, offset
        )

    async def get_my_assignments(self, limit: int, offset: int, user: User):
        veterinarian = await self.repository.get_veterinarian_for_user(user.id)
        if (user.role != UserRole.VETERINARIAN or veterinarian is None or
                veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED):
            raise NotAuthorizedException("An approved veterinarian profile is required")
        return await self.repository.get_all(
            MedicalAssignmentFilterParams(veterinarian_id=veterinarian.id), limit, offset
        )

    async def get_by_id(self, assignment_id: int) -> MedicalAssignment:
        assignment = await self.repository.get_by_id(assignment_id)
        if assignment is None:
            raise AssignmentNotFoundException(
                f"Medical assignment with id {assignment_id} not found"
            )
        return assignment

    async def get_authorized_by_id(
        self, assignment_id: int, user: User
    ) -> MedicalAssignment:
        assignment = await self.get_by_id(assignment_id)
        if user.role == UserRole.ADMIN:
            return assignment
        if user.role == UserRole.VOLUNTEER and assignment.volunteer_id == user.id:
            await self._require_approved_volunteer(user)
            return assignment
        if user.role == UserRole.VETERINARIAN:
            veterinarian = await self.repository.get_veterinarian_for_user(user.id)
            if (veterinarian and veterinarian.approval_status == VeterinarianApprovalStatus.APPROVED
                    and assignment.veterinarian_id == veterinarian.id):
                return assignment
        raise NotAuthorizedException(
            "You are not authorized to view this medical assignment"
        )

    async def get_by_work_assignment_id(
        self, work_assignment_id: int
    ) -> list[MedicalAssignment]:
        return await self.repository.get_by_work_assignment_id(work_assignment_id)

    async def claim(self, assignment_id: int, user: User) -> MedicalAssignment:
        veterinarian = await self.repository.get_veterinarian_for_user(user.id)
        assignment = await self.get_by_id(assignment_id)
        if (
            user.role != UserRole.VETERINARIAN
            or veterinarian is None
            or veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED
            or veterinarian.clinic_id != assignment.clinic_id
        ):
            raise NotAuthorizedException(
                "Only an approved veterinarian of this clinic can claim it"
            )
        try:
            result = await self.repository.claim_if_open(assignment_id, veterinarian.id)
            if result is None:
                raise NotAuthorizedException("Only open medical assignments can be claimed")
            await self.db.commit()
            return result
        except Exception:
            await self.db.rollback()
            raise

    async def start(self, assignment_id: int, user: User) -> MedicalAssignment:
        assignment = await self.get_by_id(assignment_id)
        await self._require_assigned_veterinarian(assignment, user)
        if assignment.status != MedicalAssignmentStatus.CLAIMED:
            raise NotAuthorizedException("Only claimed assignments can be started")
        return await self._transition(
            assignment, status=MedicalAssignmentStatus.IN_PROGRESS
        )

    async def ready_for_pickup(
        self, assignment_id: int, user: User
    ) -> MedicalAssignment:
        assignment = await self.get_by_id(assignment_id)
        await self._require_assigned_veterinarian(assignment, user)
        if assignment.status != MedicalAssignmentStatus.IN_PROGRESS:
            raise NotAuthorizedException(
                "Only assignments in progress can be marked ready"
            )
        return await self._transition(
            assignment,
            status=MedicalAssignmentStatus.READY_FOR_PICKUP,
        )

    async def update_status(self, assignment_id: int, status: MedicalAssignmentStatus, user: User):
        if user.role == UserRole.ADMIN:
            if status not in (MedicalAssignmentStatus.CANCELLED, MedicalAssignmentStatus.COMPLETED):
                raise NotAuthorizedException("Administrators may complete or cancel an assignment")
            assignment = await self.get_by_id(assignment_id)
            return await self._transition(assignment, status=status, completed_at=datetime.now(UTC) if status == MedicalAssignmentStatus.COMPLETED else assignment.completed_at)
        assignment = await self.get_by_id(assignment_id)
        await self._require_assigned_veterinarian(assignment, user)
        actions = {
            MedicalAssignmentStatus.IN_PROGRESS: self.start,
            MedicalAssignmentStatus.READY_FOR_PICKUP: self.ready_for_pickup,
            MedicalAssignmentStatus.COMPLETED: self.complete,
        }
        action = actions.get(status)
        if action is None:
            raise NotAuthorizedException("Veterinarians may advance assigned cases only")
        return await action(assignment_id, user)

    async def complete(self, assignment_id: int, user: User):
        assignment = await self.get_by_id(assignment_id)
        await self._require_assigned_veterinarian(assignment, user)
        if assignment.status != MedicalAssignmentStatus.IN_PROGRESS:
            raise NotAuthorizedException("Only assignments in progress can be completed")
        return await self._transition(assignment, status=MedicalAssignmentStatus.COMPLETED, completed_at=datetime.now(UTC))

    async def release(self, assignment_id: int, user: User) -> MedicalAssignment:
        assignment = await self.get_by_id(assignment_id)
        if user.role == UserRole.VOLUNTEER:
            await self._require_approved_volunteer(user)
        if user.role != UserRole.ADMIN and assignment.volunteer_id != user.id:
            raise NotAuthorizedException(
                "Only the assigned volunteer or an admin can release it"
            )
        if assignment.status != MedicalAssignmentStatus.READY_FOR_PICKUP:
            raise NotAuthorizedException(
                "Only assignments ready for pickup can be released"
            )
        try:
            now = datetime.now(UTC)
            assignment = await self.repository.update(
                assignment,
                {"status": MedicalAssignmentStatus.RELEASED, "completed_at": now},
            )
            await self.db.commit()
            return assignment
        except Exception:
            await self.db.rollback()
            raise

    async def cancel(self, assignment_id: int, user: User) -> MedicalAssignment:
        if user.role != UserRole.ADMIN:
            raise NotAuthorizedException("Only admins can cancel medical assignments")
        assignment = await self.get_by_id(assignment_id)
        if assignment.status in (
            MedicalAssignmentStatus.RELEASED,
            MedicalAssignmentStatus.CANCELLED,
        ):
            raise NotAuthorizedException("This medical assignment cannot be cancelled")
        return await self._transition(
            assignment, status=MedicalAssignmentStatus.CANCELLED
        )

    async def reassign(
        self, assignment_id: int, veterinarian_user_id: int, user: User
    ) -> MedicalAssignment:
        if user.role != UserRole.ADMIN:
            raise NotAuthorizedException("Only admins can reassign medical assignments")
        assignment = await self.get_by_id(assignment_id)
        veterinarian = await self.repository.get_veterinarian_for_user(
            veterinarian_user_id
        )
        if (
            veterinarian is None
            or veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED
            or veterinarian.clinic_id != assignment.clinic_id
        ):
            raise NotAuthorizedException(
                "The replacement must be an approved veterinarian of this clinic"
            )
        if assignment.status in (
            MedicalAssignmentStatus.RELEASED,
            MedicalAssignmentStatus.CANCELLED,
        ):
            raise NotAuthorizedException(
                "Released or cancelled assignments cannot be reassigned"
            )
        return await self._transition(
            assignment,
            veterinarian_id=veterinarian.id,
            status=MedicalAssignmentStatus.CLAIMED,
        )

    async def _require_assigned_veterinarian(
        self, assignment: MedicalAssignment, user: User
    ) -> None:
        veterinarian = await self.repository.get_veterinarian_for_user(user.id)
        if (
            user.role != UserRole.VETERINARIAN
            or veterinarian is None
            or veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED
            or assignment.veterinarian_id != veterinarian.id
        ):
            raise NotAuthorizedException(
                "Only the assigned veterinarian can perform this action"
            )

    async def _transition(
        self, assignment: MedicalAssignment, **fields
    ) -> MedicalAssignment:
        try:
            result = await self.repository.update(assignment, fields)
            await self.db.commit()
            return result
        except Exception:
            await self.db.rollback()
            raise

    async def _require_approved_volunteer(self, user: User) -> None:
        volunteer = await self.repository.get_volunteer_by_user_id(user.id)
        if volunteer is None:
            raise VolunteerNotFoundException(
                "Volunteer profile associated with user is not found"
            )
        if volunteer.approval_status != VolunteerApprovalStatus.APPROVED:
            raise VolunteerNotApprovedException(
                "Volunteer approval is required to perform this action"
            )
