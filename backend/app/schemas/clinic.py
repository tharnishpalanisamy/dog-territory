from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core import (
    ClinicRequestStatus,
    MedicalAssignmentStatus,
    MedicalAssignmentUpdateType,
    VeterinarianApprovalStatus,
)


class ClinicCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(min_length=2, max_length=150)
    address: str = Field(min_length=1)
    city: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    pincode: str = Field(min_length=1, max_length=10)
    phone: str = Field(min_length=7, max_length=20)
    email: EmailStr | None = None
    is_active: bool = True


class ClinicUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=2, max_length=150)
    address: str | None = Field(default=None, min_length=1)
    city: str | None = Field(default=None, min_length=2, max_length=100)
    state: str | None = Field(default=None, min_length=2, max_length=100)
    pincode: str | None = Field(default=None, min_length=1, max_length=10)
    phone: str | None = Field(default=None, min_length=7, max_length=20)
    email: EmailStr | None = None
    is_active: bool | None = None


class ClinicFilterParams(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    city: str | None = Field(default=None, min_length=1, max_length=100)
    state: str | None = Field(default=None, min_length=1, max_length=100)
    pincode: str | None = Field(default=None, min_length=1, max_length=10)
    is_active: bool | None = None
    search: str | None = Field(default=None, min_length=1, max_length=150)


class ClinicResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    address: str
    city: str
    state: str
    pincode: str
    phone: str
    email: str | None
    is_active: bool
    created_at: datetime


class ClinicListResponse(BaseModel):
    items: list["ClinicListItem"]
    total: int
    limit: int
    offset: int


class ClinicStatistics(BaseModel):
    total: int
    active: int
    inactive: int
    with_veterinarians: int
    without_veterinarians: int


class ClinicVeterinarianResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    phone: str
    qualification: str
    license_number: str
    specialization: str | None
    approval_status: VeterinarianApprovalStatus


class ClinicAssignmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    status: MedicalAssignmentStatus
    created_at: datetime
    veterinarian_id: int | None
    updates: list["ClinicAssignmentUpdateResponse"]


class ClinicAssignmentUpdateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    update_type: MedicalAssignmentUpdateType
    description: str
    created_at: datetime


class ClinicDetailResponse(ClinicResponse):
    veterinarians: list["ClinicDetailVeterinarianResponse"]
    medical_assignments: list[ClinicAssignmentResponse]


class ClinicDetailVeterinarianResponse(ClinicVeterinarianResponse):
    clinic_id: int | None


class ClinicListItem(ClinicResponse):
    veterinarian_count: int


class VeterinarianClinicAssignment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    clinic_id: int | None = Field(default=None, gt=0)


class ClinicRegistrationRequestCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    clinic_name: str = Field(min_length=2, max_length=150)
    address: str = Field(min_length=1)
    city: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    pincode: str = Field(min_length=1, max_length=10)
    phone: str = Field(min_length=7, max_length=20)
    email: EmailStr | None = None
    contact_person_name: str = Field(min_length=2, max_length=150)
    contact_person_designation: str | None = Field(default=None, max_length=100)
    contact_person_phone: str = Field(min_length=7, max_length=20)
    registration_number: str | None = Field(default=None, max_length=100)
    message: str | None = None


class ClinicRegistrationRequestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    clinic_name: str
    address: str
    city: str
    state: str
    pincode: str
    phone: str
    email: str | None
    contact_person_name: str
    contact_person_designation: str | None
    contact_person_phone: str
    registration_number: str | None
    message: str | None
    submitted_by: int | None
    submitted_role: str
    status: ClinicRequestStatus
    reviewed_by: int | None
    reviewed_at: datetime | None
    rejection_reason: str | None
    clinic_id: int | None
    created_at: datetime
    updated_at: datetime


class ClinicRequestReview(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    rejection_reason: str | None = Field(default=None, min_length=1, max_length=2000)
