from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class DogCreationSubmit(BaseModel):
    estimated_age: int | None = Field(default=None, ge=0, le=30)
    color: str | None = Field(default=None, max_length=50)
    description: str | None = Field(default=None, max_length=255)
    state: str = Field(min_length=1, max_length=50)
    district: str = Field(min_length=1, max_length=50)
    area_name: str = Field(min_length=1, max_length=100)
    pincode: str = Field(pattern=r"^[1-9][0-9]{5}$")
    latitude: Decimal | None = Field(default=None, ge=-90, le=90)
    longitude: Decimal | None = Field(default=None, ge=-180, le=180)
    medical_condition: str = "unknown"
    medical_notes: str | None = None
    work_assignment_id: int | None = None


class DogCreationImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    image_url: str | None
    image_type: str
    storage_key: str
    created_at: datetime


class DogCreationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    dog_code: str | None
    dog_number: int | None
    estimated_age: int | None
    color: str | None
    description: str | None
    state: str
    district: str
    area_name: str
    pincode: str
    latitude: Decimal | None
    longitude: Decimal | None
    medical_condition: str
    medical_notes: str | None
    collar_status: str
    collar_attached_at: datetime | None
    collar_failure_reason: str | None
    status: str
    submitted_by: int
    submitter_name: str | None = None
    reviewed_by: int | None
    reviewed_at: datetime | None
    rejection_reason: str | None
    dog_id: int | None
    work_assignment_id: int | None
    created_at: datetime
    images: list[DogCreationImageOut] = []
    medical_assistance_status: str | None = None


class DogCreationReview(BaseModel):
    reason: str | None = None


class DogCreationCollarUpdate(BaseModel):
    status: str = Field(pattern="^(printed|attached|pending)$")
    failure_reason: str | None = None
