from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, model_validator
from datetime import UTC
from typing import Literal


class VeterinaryRecordCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dog_id: int | None = Field(default=None, gt=0)
    medical_assignment_id: int | None = Field(default=None, gt=0)
    diagnosis: str | None = None
    treatment: str | None = None
    medication: str | None = None
    notes: str | None = None
    examined_at: datetime | None = None
    # Deprecated request-only fields accepted for the pre-existing veterinarian UI.
    vaccination_administered: bool = False
    vaccination_date: datetime | None = None
    next_booster_due_date: datetime | None = None

    @model_validator(mode="after")
    def validate_case_reference(self):
        if self.dog_id is None and self.medical_assignment_id is None:
            raise ValueError("A dog or medical assignment is required")
        if self.vaccination_administered:
            if self.vaccination_date is None:
                raise ValueError("Vaccination date is required when vaccination was administered")
            if self.vaccination_date.tzinfo is None or self.vaccination_date.utcoffset() is None or self.vaccination_date > datetime.now(UTC):
                raise ValueError("Vaccination date must be timezone-aware and cannot be in the future")
            if self.next_booster_due_date is not None:
                if self.next_booster_due_date.tzinfo is None or self.next_booster_due_date.utcoffset() is None or self.next_booster_due_date < self.vaccination_date:
                    raise ValueError("Next booster date must be timezone-aware and not precede vaccination")
        elif self.vaccination_date is not None or self.next_booster_due_date is not None:
            raise ValueError("Vaccination dates require vaccination to be marked as administered")
        if self.examined_at is not None and (self.examined_at.tzinfo is None or self.examined_at.utcoffset() is None):
            raise ValueError("Examination date must include a timezone")
        return self


class VeterinaryRecordUpdate(BaseModel):
    diagnosis: str | None = None
    treatment: str | None = None
    medication: str | None = None
    notes: str | None = None


class VeterinaryRecordFilterParams(BaseModel):
    scope: str | None = None
    dog_id: int | None = Field(default=None, gt=0)
    veterinarian_id: int | None = Field(default=None, gt=0)
    medical_assignment_id: int | None = Field(default=None, gt=0)
    examined_from: datetime | None = None
    examined_to: datetime | None = None
    search: str | None = Field(default=None, min_length=1, max_length=200)
    diagnosis: str | None = Field(default=None, min_length=1, max_length=200)
    sort_by: Literal["examined_at", "diagnosis"] = "examined_at"
    order: Literal["asc", "desc"] = "desc"
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.examined_from and self.examined_to and self.examined_from > self.examined_to:
            raise ValueError("Examination start date must precede end date")
        return self


class VeterinaryRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dog_id: int | None
    dog_creation_request_id: int | None
    medical_assignment_id: int | None
    veterinarian_id: int
    assignment_id: int | None
    diagnosis: str | None
    treatment: str | None
    medication: str | None
    notes: str | None
    examined_at: datetime
    dog: "VeterinaryRecordDogSummary | None" = None
    veterinarian: "VeterinaryRecordVeterinarianSummary | None" = None


class VeterinaryRecordDogSummary(BaseModel):
    id: int
    dog_code: str
    area_name: str
    image_url: str | None = None

    model_config = ConfigDict(from_attributes=True)


class VeterinaryRecordVeterinarianSummary(BaseModel):
    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)
