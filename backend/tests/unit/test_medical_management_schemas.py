from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.core import UserRole, VeterinarianApprovalStatus
from app.exceptions import NotAuthorizedException
from app.models import DogVaccination
from app.schemas import DogVaccinationCreate, VeterinaryRecordCreate
from app.services.implementation.dog_vaccination_service import DogVaccinationService
from app.services.implementation.medical_assignment_service import MedicalAssignmentService


def test_medical_record_can_be_unassigned_for_registered_dog():
    record = VeterinaryRecordCreate(dog_id=3, diagnosis="Dermatitis")
    assert record.medical_assignment_id is None


def test_medical_record_requires_dog_or_assignment():
    with pytest.raises(ValidationError):
        VeterinaryRecordCreate(diagnosis="No case")


def test_vaccination_requires_timezone_and_valid_due_date():
    with pytest.raises(ValidationError):
        DogVaccinationCreate(dog_id=1, vaccine_name="Rabies", administered_at=datetime.now())
    with pytest.raises(ValidationError):
        DogVaccinationCreate(
            dog_id=1,
            vaccine_name="Rabies",
            administered_at=datetime.now(UTC),
            next_due_date=datetime.now(UTC) - timedelta(days=1),
        )


def test_vaccination_model_requires_registered_dog():
    assert DogVaccination.__table__.c.dog_id.nullable is False
    assert next(iter(DogVaccination.__table__.c.dog_id.foreign_keys)).target_fullname == "dogs.id"


@pytest.mark.asyncio
async def test_unapproved_veterinarian_cannot_use_vaccination_service():
    service = DogVaccinationService(AsyncMock(), AsyncMock())
    service.db.scalar.return_value = SimpleNamespace(approval_status=VeterinarianApprovalStatus.PENDING)
    user = SimpleNamespace(id=4, role=UserRole.VETERINARIAN)
    with pytest.raises(HTTPException) as error:
        await service._authorize(user)
    assert getattr(error.value, "status_code", None) == 403


@pytest.mark.asyncio
async def test_claim_uses_atomic_repository_claim_operation():
    db = AsyncMock()
    assignment = SimpleNamespace(id=8, clinic_id=2, status="open")
    repository = AsyncMock()
    repository.get_by_id.return_value = assignment
    repository.get_veterinarian_for_user.return_value = SimpleNamespace(
        id=7, clinic_id=2, approval_status=VeterinarianApprovalStatus.APPROVED
    )
    claimed = SimpleNamespace(id=8, status="claimed")
    repository.claim_if_open.return_value = claimed
    service = MedicalAssignmentService(db, repository)
    result = await service.claim(8, SimpleNamespace(id=10, role=UserRole.VETERINARIAN))
    assert result is claimed
    repository.claim_if_open.assert_awaited_once_with(8, 7)
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_veterinarian_cannot_read_another_vet_assignment():
    repository = AsyncMock()
    repository.get_by_id.return_value = SimpleNamespace(id=8, veterinarian_id=99)
    repository.get_veterinarian_for_user.return_value = SimpleNamespace(
        id=7, approval_status=VeterinarianApprovalStatus.APPROVED
    )
    service = MedicalAssignmentService(AsyncMock(), repository)
    with pytest.raises(NotAuthorizedException):
        await service.get_authorized_by_id(8, SimpleNamespace(id=10, role=UserRole.VETERINARIAN))
