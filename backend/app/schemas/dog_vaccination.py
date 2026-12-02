from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing import Literal


class DogVaccinationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    dog_id: int = Field(gt=0)
    vaccine_name: str = Field(min_length=1, max_length=150)
    dosage: str | None = Field(default=None, max_length=100)
    administered_at: datetime
    next_due_date: datetime | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def check_dates(self):
        if self.administered_at.tzinfo is None or self.administered_at.utcoffset() is None:
            raise ValueError("Administration date must include a timezone")
        if self.next_due_date is not None and (self.next_due_date.tzinfo is None or self.next_due_date.utcoffset() is None):
            raise ValueError("Next due date must include a timezone")
        if self.administered_at > datetime.now(self.administered_at.tzinfo):
            raise ValueError("Administration date cannot be in the future")
        if self.next_due_date is not None and self.next_due_date < self.administered_at:
            raise ValueError("Next due date cannot precede administration")
        return self


class DogVaccinationUpdate(BaseModel):
    vaccine_name: str | None = Field(default=None, min_length=1, max_length=150)
    dosage: str | None = Field(default=None, max_length=100)
    administered_at: datetime | None = None
    next_due_date: datetime | None = None
    notes: str | None = None


class DogVaccinationFilterParams(BaseModel):
    scope: str | None = None
    dog_id: int | None = Field(default=None, gt=0)
    veterinarian_id: int | None = Field(default=None, gt=0)
    vaccine_name: str | None = None
    administered_from: datetime | None = None
    administered_to: datetime | None = None
    due_before: datetime | None = None
    due_after: datetime | None = None
    search: str | None = None
    status: Literal["upcoming", "overdue"] | None = None
    sort_by: Literal["administered_at", "next_due_date", "vaccine_name"] = "administered_at"
    order: Literal["asc", "desc"] = "desc"
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.administered_from and self.administered_to and self.administered_from > self.administered_to:
            raise ValueError("Administration start date must precede end date")
        if self.due_after and self.due_before and self.due_after > self.due_before:
            raise ValueError("Due start date must precede end date")
        return self


class DogVaccinationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    dog_id: int
    veterinarian_id: int
    vaccine_name: str
    dosage: str | None
    administered_at: datetime
    next_due_date: datetime | None
    notes: str | None
    created_at: datetime
    dog: "DogVaccinationDogSummary | None" = None
    veterinarian: "DogVaccinationVeterinarianSummary | None" = None


class DogVaccinationDogSummary(BaseModel):
    id: int
    dog_code: str
    area_name: str
    image_url: str | None = None

    model_config = ConfigDict(from_attributes=True)


class DogVaccinationVeterinarianSummary(BaseModel):
    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)
