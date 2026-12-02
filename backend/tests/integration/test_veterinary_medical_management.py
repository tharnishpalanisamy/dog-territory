from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select

from app.core import DogVaccinationStatus, MedicalAssignmentMode, UserRole
from app.models import Dog, MedicalAssignment, User, Veterinarian


async def _registered_dog(db_session, user_id: int, suffix: str = "1"):
    dog = Dog(
        dog_code=f"560001-{suffix}", dog_number=int(suffix), estimated_age=3,
        color="brown", description="Test dog", is_sterilized=False, status="active",
        state="Karnataka", district="Bengaluru", area_name="Central", pincode="560001",
        latitude=Decimal("12.9716000"), longitude=Decimal("77.5946000"),
        vaccination_status=DogVaccinationStatus.UNKNOWN, created_by=user_id,
    )
    db_session.add(dog)
    await db_session.flush()
    return dog


async def test_veterinary_record_create_history_and_access(
    approved_veterinarian_client, ordinary_user_client, db_session
):
    veterinarian = await db_session.scalar(
        select(User).where(User.email == "approved-vet@example.com")
    )
    dog = await _registered_dog(db_session, veterinarian.id)
    await db_session.commit()

    created = await approved_veterinarian_client.post(
        "/api/v1/veterinary-records/",
        json={"dog_id": dog.id, "diagnosis": "Skin irritation", "treatment": "Topical care"},
    )
    assert created.status_code == 201, created.text
    record_id = created.json()["id"]
    assert created.json()["dog_id"] == dog.id

    history = await approved_veterinarian_client.get(
        f"/api/v1/veterinary-records/dog/{dog.id}?limit=1"
    )
    assert history.status_code == 200, history.text
    assert [record["id"] for record in history.json()] == [record_id]
    assert (await approved_veterinarian_client.get(f"/api/v1/veterinary-records/{record_id}")).status_code == 200
    assert (await ordinary_user_client.post(
        "/api/v1/veterinary-records/", json={"dog_id": dog.id, "diagnosis": "Unauthorized"}
    )).status_code == 403


async def test_vaccination_create_history_upcoming_and_duplicate_idempotency(
    approved_veterinarian_client, ordinary_user_client, db_session
):
    veterinarian = await db_session.scalar(
        select(User).where(User.email == "approved-vet@example.com")
    )
    dog = await _registered_dog(db_session, veterinarian.id)
    await db_session.commit()
    administered_at = datetime.now(UTC) - timedelta(days=2)
    due_at = datetime.now(UTC) + timedelta(days=30)
    payload = {
        "dog_id": dog.id, "vaccine_name": "Rabies", "dosage": "1 ml",
        "administered_at": administered_at.isoformat(), "next_due_date": due_at.isoformat(),
    }
    created = await approved_veterinarian_client.post("/api/v1/dog-vaccinations/", json=payload)
    assert created.status_code == 201, created.text
    duplicate = await approved_veterinarian_client.post("/api/v1/dog-vaccinations/", json=payload)
    assert duplicate.status_code == 201, duplicate.text
    assert duplicate.json()["id"] == created.json()["id"]

    history = await approved_veterinarian_client.get(f"/api/v1/dog-vaccinations/dog/{dog.id}")
    assert history.status_code == 200 and len(history.json()) == 1
    upcoming = await approved_veterinarian_client.get(
        f"/api/v1/dog-vaccinations/upcoming?due_before={(due_at + timedelta(days=1)).isoformat()}"
    )
    assert upcoming.status_code == 200
    assert [row["id"] for row in upcoming.json()] == [created.json()["id"]]
    denied = await ordinary_user_client.post("/api/v1/dog-vaccinations/", json=payload)
    assert denied.status_code == 403


async def test_vaccination_rejects_unregistered_dog_and_invalid_dates(
    approved_veterinarian_client,
):
    future = datetime.now(UTC) + timedelta(days=1)
    response = await approved_veterinarian_client.post(
        "/api/v1/dog-vaccinations/",
        json={"dog_id": 999999, "vaccine_name": "Rabies", "administered_at": future.isoformat()},
    )
    assert response.status_code == 422


async def test_available_assignments_exclude_cases_preassigned_to_another_vet(
    approved_veterinarian_client, authenticated_client, db_session
):
    from app.core import VeterinarianApprovalStatus

    first_user = await db_session.scalar(select(User).where(User.email == "approved-vet@example.com"))
    first_vet = await db_session.scalar(select(Veterinarian).where(Veterinarian.user_id == first_user.id))
    second_client, _ = await authenticated_client(email="second-vet-medical@example.com", username="second-vet-medical")
    second_user = await db_session.scalar(select(User).where(User.email == "second-vet-medical@example.com"))
    second_user.role = UserRole.VETERINARIAN
    db_session.add(Veterinarian(
        user_id=second_user.id, clinic_id=first_vet.clinic_id, full_name="Second Vet",
        phone="9876543211", qualification="DVM", license_number="SECOND-TEST-LICENSE",
        approval_status=VeterinarianApprovalStatus.APPROVED,
    ))
    assignment = MedicalAssignment(
        clinic_id=first_vet.clinic_id, created_by=first_user.id, veterinarian_id=first_vet.id,
        title="Assigned case", description="Do not expose to other clinic veterinarians",
        mode=MedicalAssignmentMode.CLINIC,
    )
    db_session.add(assignment)
    await db_session.commit()

    available = await second_client.get("/api/v1/medical-assignments/available")
    assert available.status_code == 200, available.text
    assert assignment.id not in [row["id"] for row in available.json()]
    await second_client.aclose()
