from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repositories.implementation import DogVaccinationRepository
from app.repositories.protocols import DogVaccinationRepositoryProtocol
from app.services.implementation import DogVaccinationService
from app.services.protocol import DogVaccinationServiceProtocol


def get_dog_vaccination_repository(db: Annotated[AsyncSession, Depends(get_db)]) -> DogVaccinationRepositoryProtocol:
    return DogVaccinationRepository(db)


def get_dog_vaccination_service(
    db: Annotated[AsyncSession, Depends(get_db)],
    repository: Annotated[DogVaccinationRepositoryProtocol, Depends(get_dog_vaccination_repository)],
) -> DogVaccinationServiceProtocol:
    return DogVaccinationService(db, repository)
