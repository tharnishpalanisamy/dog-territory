from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import UserRole
from app.database import get_db
from app.dependencies.auth_dependency import get_current_user, get_user_repository
from app.models import User
from app.repositories.implementation import VolunteerRepository
from app.repositories.protocols import (
    UserRepositoryProtocol,
    VolunteerRepositoryProtocol,
)
from app.services.implementation import VolunteerService
from app.services.protocol import VolunteerServiceProtocol


def get_volunteer_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> VolunteerRepositoryProtocol:
    return VolunteerRepository(db)


def get_volunteer_service(
    db: Annotated[AsyncSession, Depends(get_db)],
    repository: Annotated[
        VolunteerRepositoryProtocol,
        Depends(get_volunteer_repository),
    ],
    user_repository: Annotated[
        UserRepositoryProtocol,
        Depends(get_user_repository),
    ],
) -> VolunteerServiceProtocol:
    return VolunteerService(db, repository, user_repository)


async def require_approved_volunteer_access(
    user: Annotated[User, Depends(get_current_user)],
    volunteer_service: Annotated[
        VolunteerServiceProtocol, Depends(get_volunteer_service)
    ],
) -> User:
    """Require approval when the authenticated account is a volunteer."""
    if user.role == UserRole.VOLUNTEER:
        await volunteer_service.require_approved_volunteer(user.id)
    return user
