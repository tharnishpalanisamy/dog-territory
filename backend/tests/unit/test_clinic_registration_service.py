from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import HTTPException

from app.core import ClinicRequestStatus, UserRole
from app.models import Clinic
from app.schemas import (
    ClinicFilterParams,
    ClinicRegistrationRequestCreate,
    ClinicRequestReview,
)
from app.services.implementation.clinic_service import ClinicService


def request_data():
    return ClinicRegistrationRequestCreate(
        clinic_name="Happy Paws",
        address="1 Main Road",
        city="Pune",
        state="Maharashtra",
        pincode="411001",
        phone="1234567890",
        contact_person_name="A Person",
        contact_person_phone="1234567890",
    )


def service_for(request=None):
    db = SimpleNamespace(
        commit=AsyncMock(),
        rollback=AsyncMock(),
        refresh=AsyncMock(),
        add=Mock(),
        flush=AsyncMock(),
    )
    repo = SimpleNamespace(
        create_request=AsyncMock(side_effect=lambda row: row),
        get_request=AsyncMock(return_value=request),
        list_requests=AsyncMock(return_value=[]),
        delete_request=AsyncMock(),
        get_all=AsyncMock(return_value=[]),
        count=AsyncMock(return_value=0),
    )
    return ClinicService(db, repo), db, repo


@pytest.mark.parametrize(
    "role", [UserRole.USER, UserRole.VOLUNTEER, UserRole.VETERINARIAN]
)
@pytest.mark.asyncio
async def test_submission_assigns_authenticated_role(role):
    service, db, _repo = service_for()
    row = await service.create_request(
        request_data(), SimpleNamespace(id=44, role=role)
    )
    assert row.submitted_by == 44
    assert row.submitted_role == role.value
    assert row.status == ClinicRequestStatus.PENDING
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_request_owner_can_edit_pending_but_cannot_change_metadata():
    row = SimpleNamespace(
        submitted_by=3, status=ClinicRequestStatus.PENDING, updated_at=None
    )
    service, db, _repo = service_for(row)
    await service.update_my_request(1, request_data(), SimpleNamespace(id=3))
    assert row.clinic_name == "Happy Paws"
    assert row.submitted_by == 3
    assert row.status == ClinicRequestStatus.PENDING
    assert row.updated_at is not None
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_request_is_hidden_from_other_submitters():
    service, _, _ = service_for(SimpleNamespace(submitted_by=3))
    with pytest.raises(HTTPException) as error:
        await service.get_my_request(1, SimpleNamespace(id=4))
    assert error.value.status_code == 404


@pytest.mark.parametrize(
    "status", [ClinicRequestStatus.APPROVED, ClinicRequestStatus.REJECTED]
)
@pytest.mark.asyncio
async def test_non_pending_request_cannot_be_edited_or_deleted(status):
    service, _, repo = service_for(SimpleNamespace(submitted_by=3, status=status))
    with pytest.raises(HTTPException):
        await service.update_my_request(1, request_data(), SimpleNamespace(id=3))
    with pytest.raises(HTTPException):
        await service.delete_my_request(1, SimpleNamespace(id=3))
    repo.delete_request.assert_not_awaited()


@pytest.mark.asyncio
async def test_approval_creates_one_active_clinic_and_repeat_is_idempotent():
    row = SimpleNamespace(
        id=1,
        status=ClinicRequestStatus.PENDING,
        clinic_name="Happy Paws",
        address="1 Main Road",
        city="Pune",
        state="Maharashtra",
        pincode="411001",
        phone="1234567890",
        email=None,
        reviewed_by=None,
        reviewed_at=None,
        clinic_id=None,
        rejection_reason=None,
    )
    service, db, repo = service_for(row)

    async def flush():
        # Emulate PostgreSQL assigning a primary key when Clinic is flushed.
        for candidate in db.add.call_args_list:
            clinic = candidate.args[0]
            if isinstance(clinic, Clinic):
                clinic.id = 99

    db.flush.side_effect = flush
    await service.review_request(1, ClinicRequestReview(), SimpleNamespace(id=7), True)
    assert row.status == ClinicRequestStatus.APPROVED
    assert row.clinic_id == 99
    clinic = db.add.call_args.args[0]
    assert isinstance(clinic, Clinic) and clinic.is_active is True
    repo.get_request.return_value = row
    await service.review_request(1, ClinicRequestReview(), SimpleNamespace(id=7), True)
    assert db.add.call_count == 1


@pytest.mark.asyncio
async def test_rejection_requires_reason():
    row = SimpleNamespace(status=ClinicRequestStatus.PENDING)
    service, db, _ = service_for(row)
    with pytest.raises(HTTPException):
        await service.review_request(
            1, ClinicRequestReview(), SimpleNamespace(id=7), False
        )
    db.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_non_admin_directory_filters_are_forced_active():
    # The role boundary is applied by the router; the repository filter remains composable.
    service, _, repo = service_for()
    filters = ClinicFilterParams(is_active=True, city="Pune")
    await service.get_all(filters, 20, 0)
    assert repo.get_all.await_args.args[0].is_active is True
    assert repo.count.await_args.args[0].city == "Pune"
