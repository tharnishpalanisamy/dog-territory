from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.core import AssignmentStatus, MedicalRequestStatus, UserRole
from app.exceptions import NotAuthorizedException
from app.schemas import MedicalAssistanceRequestCreate, MedicalAssistanceReview
from app.services.implementation.medical_assistance_request_service import (
    MedicalAssistanceRequestService,
)


def make_service(assignment=None, pending=False, request=None):
    db = SimpleNamespace(commit=AsyncMock(), rollback=AsyncMock())
    assignments = SimpleNamespace(
        get_by_id=AsyncMock(return_value=assignment),
        get_volunteer_by_user_id=AsyncMock(return_value=SimpleNamespace(approval_status="approved")),
    )
    requests = SimpleNamespace(
        has_pending=AsyncMock(return_value=pending),
        create=AsyncMock(side_effect=lambda value: value),
        get_by_id=AsyncMock(return_value=request),
        get_for_assignment=AsyncMock(return_value=request),
        get_medical_assignment_for_request=AsyncMock(return_value=None),
        list=AsyncMock(return_value=([], 0)),
    )
    return MedicalAssistanceRequestService(db, requests, assignments, SimpleNamespace(), SimpleNamespace(), SimpleNamespace()), db, requests


@pytest.mark.asyncio
async def test_volunteer_can_submit_without_changing_work_assignment():
    assignment = SimpleNamespace(
        id=4, assigned_to=8, status=AssignmentStatus.IN_PROGRESS, dog_id=2,
        report=SimpleNamespace(dog_id=2),
    )
    service, db, requests = make_service(assignment)
    data = MedicalAssistanceRequestCreate(issue_type="injury", severity="high", description="Paw injury")
    await service.create(4, data, SimpleNamespace(id=8, role=UserRole.VOLUNTEER))
    assert assignment.status == AssignmentStatus.IN_PROGRESS
    assert requests.create.await_args.args[0].requested_by == 8
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_other_volunteer_cannot_submit_for_assignment():
    assignment = SimpleNamespace(id=4, assigned_to=8, status=AssignmentStatus.IN_PROGRESS)
    service, _, _ = make_service(assignment)
    with pytest.raises(NotAuthorizedException):
        await service.create(4, MedicalAssistanceRequestCreate(issue_type="illness", severity="low", description="Sick"), SimpleNamespace(id=9, role=UserRole.VOLUNTEER))


@pytest.mark.asyncio
async def test_duplicate_pending_request_is_rejected():
    assignment = SimpleNamespace(id=4, assigned_to=8, status=AssignmentStatus.ACCEPTED)
    service, _, _ = make_service(assignment, pending=True)
    with pytest.raises(NotAuthorizedException):
        await service.create(4, MedicalAssistanceRequestCreate(issue_type="wound", severity="critical", description="Wound"), SimpleNamespace(id=8, role=UserRole.VOLUNTEER))


@pytest.mark.asyncio
async def test_rejection_requires_reason():
    request = SimpleNamespace(status=MedicalRequestStatus.PENDING)
    service, _, _ = make_service(request=request)
    with pytest.raises(NotAuthorizedException):
        await service.review(1, MedicalRequestStatus.REJECTED, MedicalAssistanceReview(), SimpleNamespace(id=1, role=UserRole.ADMIN))
