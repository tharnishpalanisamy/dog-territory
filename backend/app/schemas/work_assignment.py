from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core import (
    AssignmentPriority,
    AssignmentStatus,
    AssignmentType,
)
from app.schemas.dog import DogSummaryResponse


class WorkAssignmentCreate(BaseModel):
    report_id: int
    title: str = Field(min_length=3, max_length=150)
    description: str | None = None
    task_type: AssignmentType
    priority: AssignmentPriority = AssignmentPriority.NORMAL
    assigned_to: int | None = None


class WorkAssignmentUpdate(BaseModel):
    report_id: int | None = Field(default=None, gt=0)
    title: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = None
    task_type: AssignmentType | None = None
    priority: AssignmentPriority | None = None
    assigned_to: int | None = Field(default=None, gt=0)


class WorkAssignmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_id: int

    title: str
    description: str | None

    task_type: AssignmentType
    priority: AssignmentPriority
    status: AssignmentStatus

    assigned_to: int | None
    assigned_by: int | None

    created_at: datetime
    accepted_at: datetime | None
    completed_at: datetime | None


class WorkAssignmentSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_id: int

    title: str
    task_type: AssignmentType
    priority: AssignmentPriority
    status: AssignmentStatus

    assigned_to: int | None
    created_at: datetime


class WorkAssignmentFilterParams(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    # Assignment filters
    report_id: int | None = Field(default=None, gt=0)
    task_type: AssignmentType | None = None
    priority: AssignmentPriority | None = None
    status: AssignmentStatus | None = None

    # Assignment ownership (primarily for admins)
    assigned_to: int | None = Field(default=None, gt=0)
    assigned_by: int | None = Field(default=None, gt=0)

    # Geographical filters (from associated report)
    state: str | None = Field(default=None, min_length=2, max_length=100)
    district: str | None = Field(default=None, min_length=2, max_length=100)
    pincode: str | None = Field(default=None, min_length=6, max_length=6)
    area_name: str | None = Field(default=None, min_length=1, max_length=20)

    # Date filters
    created_from: datetime | None = None
    created_to: datetime | None = None

    # Search
    search: str | None = Field(default=None, min_length=1, max_length=100)

    @model_validator(mode="after")
    def validate_date_range(self):
        if (
            self.created_from
            and self.created_to
            and self.created_from > self.created_to
        ):
            raise ValueError("created_from cannot be later than created_to")

        return self


class AssignmentReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_type: str
    description: str | None
    state: str
    district: str
    pincode: str
    area_name: str
    landmark: str
    dog: DogSummaryResponse | None


class WorkAssignmentDetailResponse(WorkAssignmentResponse):
    report: AssignmentReportResponse


from pydantic import BaseModel, ConfigDict, Field

from app.core import AssignmentPriority, AssignmentType


class AvailableAssignmentFilterParams(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)
    state: str | None = Field(default=None, min_length=2, max_length=100)
    district: str | None = Field(default=None, min_length=2, max_length=100)
    area_name: str | None = Field(default=None, min_length=1, max_length=100)
    priority: AssignmentPriority | None = None
    pincode: str | None = Field(
        default=None, min_length=6, max_length=6, pattern=r"^\d{6}$"
    )
    task_type: AssignmentType | None = None
    search: str | None = None


class AssignAssignment(BaseModel):
    assigned_to: int


class UpdateAssignmentStatus(BaseModel):
    status: AssignmentStatus
    completion_note: str | None = Field(default=None, min_length=1, max_length=2000)


class WorkAssignmentFilter(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Filtering
    status: AssignmentStatus | None = None
    task_type: AssignmentType | None = None
    priority: AssignmentPriority | None = None

    dog_id: int | None = Field(default=None, gt=0)
    report_id: int | None = Field(default=None, gt=0)

    # Search
    search: str | None = Field(default=None, min_length=2, max_length=150)

    # Date filtering
    created_from: datetime | None = None
    created_to: datetime | None = None

    # Sorting
    sort_by: Literal[
        "created_at",
        "priority",
        "accepted_at",
        "completed_at",
    ] = "created_at"

    sort_order: Literal["asc", "desc"] = "desc"

    # Pagination
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)
