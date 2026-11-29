from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from app.core import AssignmentStatus, UserRole, VolunteerApprovalStatus
from app.dependencies.volunteers_dependency import require_approved_volunteer_access
from app.exceptions import NotAuthorizedException, VolunteerNotApprovedException
from app.schemas.work_assignment import WorkAssignmentDetailResponse
from app.services.implementation.work_assignment_service import WorkAssignmentService
from app.services.implementation.work_assignment_update_service import (
    WorkAssignmentUpdateService,
)


def test_assignment_detail_response_serializes_landmark_and_geography():
    report = SimpleNamespace(
        id=13,
        report_type="sick",
        description="Needs treatment",
        state="Karnataka",
        district="Bengaluru",
        pincode="560001",
        area_name="Central",
        landmark="Central Park Gate",
        dog=None,
    )

    assignment = SimpleNamespace(
        id=8,
        report_id=13,
        title="Help a sick dog",
        description="Needs treatment",
        task_type="rescue",
        priority="normal",
        status="open",
        assigned_to=None,
        assigned_by=None,
        created_at=datetime.now(UTC),
        accepted_at=None,
        completed_at=None,
        report=report,
    )
    response = WorkAssignmentDetailResponse.model_validate(assignment)

    assert response.report.model_dump() == {
        "id": 13,
        "report_type": "sick",
        "description": "Needs treatment",
        "state": "Karnataka",
        "district": "Bengaluru",
        "pincode": "560001",
        "area_name": "Central",
        "landmark": "Central Park Gate",
        "dog": None,
    }


@pytest.mark.asyncio
async def test_approval_dependency_allows_approved_volunteer_and_admin():
    volunteer = SimpleNamespace(
        role=UserRole.VOLUNTEER,
        id=22,
    )
    approved_service = SimpleNamespace(
        require_approved_volunteer=lambda user_id: _return_profile(user_id)
    )

    assert (
        await require_approved_volunteer_access(volunteer, approved_service)
        is volunteer
    )
    assert (
        await require_approved_volunteer_access(
            SimpleNamespace(role=UserRole.ADMIN, id=1), approved_service
        )
    ).role == UserRole.ADMIN


@pytest.mark.asyncio
async def test_approval_dependency_rejects_unapproved_volunteer():
    volunteer = SimpleNamespace(role=UserRole.VOLUNTEER, id=22)
    service = SimpleNamespace(require_approved_volunteer=_raise_not_approved)

    with pytest.raises(VolunteerNotApprovedException):
        await require_approved_volunteer_access(volunteer, service)


async def _return_profile(user_id):
    return SimpleNamespace(
        user_id=user_id, approval_status=VolunteerApprovalStatus.APPROVED
    )


async def _raise_not_approved(_user_id):
    raise VolunteerNotApprovedException("Volunteer approval is required")


@pytest.mark.asyncio
async def test_assignment_view_is_limited_to_assignee_or_open_service_area():
    volunteer = SimpleNamespace(
        service_pincodes=["560001"],
        approval_status=VolunteerApprovalStatus.APPROVED,
    )
    service = WorkAssignmentService(
        db=None,
        repository=None,
        report_repository=None,
        volunteer_repository=SimpleNamespace(
            get_by_user_id=lambda _user_id: _return_value(volunteer)
        ),
        user_repository=None,
        assignment_update_repository=None,
    )
    user = SimpleNamespace(id=22, role=UserRole.VOLUNTEER)
    available_assignment = SimpleNamespace(
        assigned_to=None,
        status=AssignmentStatus.OPEN,
        report=SimpleNamespace(pincode="560001"),
    )

    assert await service.volunteer_can_view_available_assignment(
        available_assignment, user
    )
    available_assignment.report.pincode = "560002"
    assert not await service.volunteer_can_view_available_assignment(
        available_assignment, user
    )
    available_assignment.report.pincode = "560001"
    available_assignment.assigned_to = 99
    assert not await service.volunteer_can_view_available_assignment(
        available_assignment, user
    )


async def _return_value(value):
    return value


@pytest.mark.asyncio
async def test_work_assignment_update_service_keeps_authorization_on_update_owner():
    service = WorkAssignmentUpdateService(
        db=None,
        repository=SimpleNamespace(
            get_by_id=lambda _update_id: _return_update()
        ),
        work_assignment_repository=None,
        medical_assignment_repository=None,
        volunteer_repository=None,
    )

    with pytest.raises(NotAuthorizedException):
        await service._get_owned_update(
            1, SimpleNamespace(id=23, role=UserRole.VOLUNTEER)
        )


async def _return_update():
    return SimpleNamespace(id=1, updated_by=22)
