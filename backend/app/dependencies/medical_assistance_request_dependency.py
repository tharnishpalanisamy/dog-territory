from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies.medical_assignment_rependecny import (
    get_medical_assignment_repository,
)
from app.dependencies.work_assignment_dependency import get_work_assignment_repository
from app.repositories.implementation import (
    MedicalAssistanceRequestRepository,
    VeterinarianRepository,
)
from app.repositories.implementation.clinic_repository import ClinicRepository
from app.services.implementation import MedicalAssistanceRequestService


def get_medical_assistance_request_repository(db: Annotated[AsyncSession, Depends(get_db)]):
    return MedicalAssistanceRequestRepository(db)


def get_medical_assistance_request_service(
    db: Annotated[AsyncSession, Depends(get_db)],
    repository: Annotated[MedicalAssistanceRequestRepository, Depends(get_medical_assistance_request_repository)],
    assignment_repository: Annotated[object, Depends(get_work_assignment_repository)],
    medical_repository: Annotated[object, Depends(get_medical_assignment_repository)],
) -> MedicalAssistanceRequestService:
    return MedicalAssistanceRequestService(
        db, repository, assignment_repository, medical_repository,
        VeterinarianRepository(db), ClinicRepository(db),
    )
