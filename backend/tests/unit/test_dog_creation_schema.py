import pytest
from pydantic import ValidationError

from app.models.dog_creation_request import DogCreationRequest
from app.schemas.dog_creation import DogCreationSubmit


def test_independent_dog_request_does_not_require_assignment_or_coordinates():
    request = DogCreationSubmit(
        state="Tamil Nadu",
        district="Coimbatore",
        area_name="Town Center",
        pincode="641025",
        medical_condition="injured",
    )

    assert request.work_assignment_id is None
    assert request.latitude is None
    assert request.longitude is None
    assert DogCreationRequest.work_assignment_id.property.columns[0].nullable


def test_dog_request_can_reference_an_assignment_without_a_report_dog():
    request = DogCreationSubmit(
        state="Tamil Nadu",
        district="Coimbatore",
        area_name="Town Center",
        pincode="641025",
        work_assignment_id=17,
        latitude=11.0168,
        longitude=76.9558,
    )

    assert request.work_assignment_id == 17


def test_dog_request_rejects_invalid_pincode():
    with pytest.raises(ValidationError):
        DogCreationSubmit(
            state="Tamil Nadu",
            district="Coimbatore",
            area_name="Town Center",
            pincode="123",
        )
