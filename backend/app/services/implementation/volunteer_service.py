from sqlalchemy.ext.asyncio import AsyncSession

from app.core import UserRole, VolunteerApprovalStatus, VolunteerAvailability

# Use your project's existing custom exceptions here.
from app.exceptions import (
    UserNotFoundException,
    VolunteerAlreadyExistsException,
    VolunteerNotApprovedException,
    VolunteerNotFoundException,
)
from app.models import User, Volunteer
from app.repositories.protocols import (
    UserRepositoryProtocol,
    VolunteerRepositoryProtocol,
)
from app.schemas.volunteer import (
    VolunteerApprovalUpdate,
    VolunteerCreate,
    VolunteerUpdate,
)
from app.services.protocol import VolunteerServiceProtocol


class VolunteerService(VolunteerServiceProtocol):
    def __init__(
        self,
        db: AsyncSession,
        repository: VolunteerRepositoryProtocol,
        user_repository: UserRepositoryProtocol,
    ):
        self.db = db
        self.repository = repository
        self.user_repository = user_repository

    async def create_profile(self, user_id: int, data: VolunteerCreate) -> Volunteer:

        user = await self.user_repository.get_by_id(user_id)

        if user is None:
            raise UserNotFoundException()

        existing = await self.repository.get_by_user_id(user_id)

        if existing:
            raise VolunteerAlreadyExistsException()

        try:
            volunteer = Volunteer(
                user_id=user_id,
                **data.model_dump(),
                approval_status=VolunteerApprovalStatus.PENDING,
            )

            volunteer = await self.repository.create(volunteer)

            await self.db.commit()

            return volunteer

        except Exception:
            await self.db.rollback()
            raise

    async def get_by_user_id(self, user_id: int) -> Volunteer:

        volunteer = await self.repository.get_by_user_id(user_id)

        if volunteer is None:
            raise VolunteerNotFoundException()

        return volunteer

    async def require_approved_volunteer(self, user_id: int) -> Volunteer:
        volunteer = await self.get_by_user_id(user_id)
        if volunteer.approval_status != VolunteerApprovalStatus.APPROVED:
            raise VolunteerNotApprovedException(
                "Volunteer approval is required to perform this action"
            )
        return volunteer

    async def update_profile(self, user_id: int, data: VolunteerUpdate) -> Volunteer:

        volunteer = await self.get_by_user_id(user_id)

        try:
            update_data = data.model_dump(exclude_unset=True)

            await self.repository.update(volunteer, update_data)

            await self.db.commit()

            return volunteer

        except Exception:
            await self.db.rollback()
            raise

    async def get_all(self, limit: int, offset: int):

        return await self.repository.get_all(
            limit=limit,
            offset=offset,
        )

    async def get_nearby(
        self,
        pincode: str | None,
        limit: int,
        offset: int,
        availability: VolunteerAvailability | None = None,
        search: str | None = None,
    ) -> list[Volunteer]:
        if not pincode:
            return []
        return await self.repository.get_nearby(
            pincode=pincode,
            limit=limit,
            offset=offset,
            availability=availability,
            search=search,
        )

    async def get_by_id(self, volunteer_id: int) -> Volunteer:

        volunteer = await self.repository.get_by_id(volunteer_id)

        if volunteer is None:
            raise VolunteerNotFoundException()

        return volunteer

    async def update_approval(
        self,
        volunteer_id: int,
        data: VolunteerApprovalUpdate,
    ) -> Volunteer:

        volunteer = await self.get_by_id(volunteer_id)
        user = await self.user_repository.get_by_id(volunteer.user_id)

        if user is None:
            raise UserNotFoundException(
                "User corresponding to the volunteer profile not found"
            )
        try:
            await self.repository.update(
                volunteer,
                {"approval_status": data.approval_status},
            )
            if data.approval_status == VolunteerApprovalStatus.APPROVED:
                user.role = UserRole.VOLUNTEER
            await self.db.commit()

            return volunteer

        except Exception:
            await self.db.rollback()
            raise

    async def delete(self, volunteer_id: int) -> None:

        volunteer = await self.get_by_id(volunteer_id)

        user = await self.user_repository.get_by_id(volunteer.user_id)

        try:
            await self.repository.delete(volunteer)

            if user:
                user.role = UserRole.USER

            await self.db.commit()

        except Exception:
            await self.db.rollback()
            raise

    async def get_volunteer_statistics(self, user: User):
        result = await self.repository.get_statistics(user)

        return result
