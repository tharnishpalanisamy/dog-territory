from sqlalchemy import select

from app.core import UserRole
from app.models import User


async def _create_report_and_assignment(
    *, admin_client, ordinary_user_client, assigned_to: int
):
    report_response = await ordinary_user_client.post(
        "/api/v1/reports/create",
        data={
            "report_type": "sick",
            "description": "Dog needs care",
            "state": "Karnataka",
            "district": "Bengaluru",
            "area_name": "Central",
            "pincode": "560001",
            "landmark": "Central Park Gate",
        },
    )
    assert report_response.status_code == 201, report_response.text
    assignment_response = await admin_client.post(
        "/api/v1/assignments/",
        json={
            "report_id": report_response.json()["id"],
            "title": "Help a sick dog",
            "description": "Check the dog and arrange care.",
            "task_type": "rescue",
            "assigned_to": assigned_to,
        },
    )
    assert assignment_response.status_code == 201, assignment_response.text
    return assignment_response.json()["id"]


async def test_assignment_detail_serializes_report_geography_and_landmark(
    admin_client, ordinary_user_client, approved_volunteer_client, db_session
):
    volunteer = await db_session.scalar(
        select(User).where(User.email == "approved-volunteer@example.com")
    )
    assignment_id = await _create_report_and_assignment(
        admin_client=admin_client,
        ordinary_user_client=ordinary_user_client,
        assigned_to=volunteer.id,
    )

    response = await approved_volunteer_client.get(
        f"/api/v1/assignments/{assignment_id}"
    )

    assert response.status_code == 200, response.text
    report = response.json()["report"]
    assert report["state"] == "Karnataka"
    assert report["district"] == "Bengaluru"
    assert report["pincode"] == "560001"
    assert report["area_name"] == "Central"
    assert report["landmark"] == "Central Park Gate"
    assert "location" not in report
    assert report["dog"] is None


async def test_assignment_updates_access_requires_approval_and_assignment_access(
    admin_client,
    ordinary_user_client,
    approved_volunteer_client,
    approved_veterinarian_client,
    authenticated_client,
    db_session,
):
    first_volunteer = await db_session.scalar(
        select(User).where(User.email == "approved-volunteer@example.com")
    )
    assignment_id = await _create_report_and_assignment(
        admin_client=admin_client,
        ordinary_user_client=ordinary_user_client,
        assigned_to=first_volunteer.id,
    )
    update_response = await admin_client.post(
        "/api/v1/assignments/updates",
        json={
            "assignment_id": assignment_id,
            "update_type": "progress",
            "description": "The dog has been assessed.",
        },
    )
    assert update_response.status_code == 200, update_response.text

    path = f"/api/v1/assignments/{assignment_id}/updates"
    assert (await approved_volunteer_client.get(path)).status_code == 200
    assert (await admin_client.get(path)).status_code == 200

    pending_user_client, _ = await authenticated_client(
        email="pending-volunteer@example.com", username="pending-volunteer"
    )
    profile = await pending_user_client.post(
        "/api/v1/volunteers/",
        json={
            "phone_number": "9876543214",
            "state": "Karnataka",
            "district": "Bengaluru",
            "area_name": "Central",
            "pincode": "560001",
            "service_pincodes": ["560001"],
        },
    )
    assert profile.status_code == 201, profile.text
    pending_user = await db_session.scalar(
        select(User).where(User.email == "pending-volunteer@example.com")
    )
    pending_user.role = UserRole.VOLUNTEER
    await db_session.commit()
    assert (await pending_user_client.get(path)).status_code == 403
    await pending_user_client.aclose()

    second_volunteer, _ = await authenticated_client(
        email="second-approved-volunteer@example.com",
        username="second-approved-volunteer",
    )
    second_profile = await second_volunteer.post(
        "/api/v1/volunteers/",
        json={
            "phone_number": "9876543215",
            "state": "Karnataka",
            "district": "Bengaluru",
            "area_name": "Central",
            "pincode": "560001",
            "service_pincodes": ["560001"],
        },
    )
    assert second_profile.status_code == 201, second_profile.text
    await admin_client.patch(
        f"/api/v1/volunteers/{second_profile.json()['id']}/approval",
        json={"approval_status": "approved"},
    )
    assert (await second_volunteer.get(path)).status_code == 403

    assert (await approved_veterinarian_client.get(path)).status_code == 403
