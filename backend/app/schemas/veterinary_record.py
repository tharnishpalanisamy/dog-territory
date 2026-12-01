from datetime import datetime

from pydantic import BaseModel, model_validator


class VeterinaryRecordCreate(BaseModel):
    medical_assignment_id: int
    diagnosis: str
    treatment: str | None = None
    medication: str | None = None
    notes: str | None = None
    vaccination_administered: bool = False
    vaccination_date: datetime | None = None
    next_booster_due_date: datetime | None = None

    @model_validator(mode="after")
    def validate_vaccination(self):
        if self.vaccination_administered and self.vaccination_date is None:
            raise ValueError("Vaccination date is required when vaccination was administered")
        if not self.vaccination_administered and (self.vaccination_date or self.next_booster_due_date):
            raise ValueError("Vaccination dates require vaccination to be marked as administered")
        return self


class VeterinaryRecordUpdate(BaseModel):
    diagnosis: str | None = None
    treatment: str | None = None
    medication: str | None = None
    notes: str | None = None
