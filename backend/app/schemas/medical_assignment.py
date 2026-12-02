from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core import AssignmentPriority, MedicalAssignmentMode, MedicalAssignmentStatus


class MedicalAssignmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dog_id: int | None = Field(default=None, gt=0)
    work_assignment_id: int | None = Field(default=None, gt=0)
    clinic_id: int = Field(gt=0)
    veterinarian_id: int | None = Field(default=None, gt=0)
    title: str = Field(min_length=1, max_length=150)
    description: str = Field(min_length=1)
    mode: MedicalAssignmentMode = MedicalAssignmentMode.CLINIC


class MedicalAssignmentFilterParams(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    dog_id: int | None = Field(default=None, gt=0)
    work_assignment_id: int | None = Field(default=None, gt=0)
    clinic_id: int | None = Field(default=None, gt=0)
    created_by: int | None = Field(default=None, gt=0)
    volunteer_id: int | None = Field(default=None, gt=0)
    veterinarian_id: int | None = Field(default=None, gt=0)
    mode: MedicalAssignmentMode | None = None
    status: MedicalAssignmentStatus | None = None
    priority: AssignmentPriority | None = None
    state: str | None = Field(default=None, min_length=1, max_length=100)
    city: str | None = Field(default=None, min_length=1, max_length=100)
    pincode: str | None = Field(default=None, min_length=1, max_length=10)
    search: str | None = Field(default=None, min_length=1, max_length=200)


class MedicalAssignmentReassign(BaseModel):
    veterinarian_id: int = Field(gt=0)


class MedicalAssignmentStatusUpdate(BaseModel):
    status: MedicalAssignmentStatus


class MedicalAssignmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dog_id: int | None
    work_assignment_id: int | None
    clinic_id: int
    created_by: int
    volunteer_id: int | None
    veterinarian_id: int | None
    title: str
    description: str
    mode: MedicalAssignmentMode
    status: MedicalAssignmentStatus
    priority: AssignmentPriority | None = None
    created_at: datetime
    claimed_at: datetime | None
    completed_at: datetime | None
    provisional_dog: dict | None = None
    dog: dict | None = None
    clinic: dict | None = None
    referral: dict | None = None
    instructions: str | None = None

    @model_validator(mode="before")
    @classmethod
    def include_related_details(cls, obj):
        if isinstance(obj, dict):
            return obj
        dog = getattr(obj, "dog", None)
        clinic = getattr(obj, "clinic", None)
        return {
            "id": obj.id,
            "dog_id": obj.dog_id,
            "work_assignment_id": obj.work_assignment_id,
            "clinic_id": obj.clinic_id,
            "created_by": obj.created_by,
            "volunteer_id": obj.volunteer_id,
            "veterinarian_id": obj.veterinarian_id,
            "title": obj.title,
            "description": obj.description,
            "mode": obj.mode,
            "status": obj.status,
            "priority": getattr(obj.work_assignment, "priority", None),
            "created_at": obj.created_at,
            "claimed_at": obj.claimed_at,
            "completed_at": obj.completed_at,
            "instructions": obj.description,
            "provisional_dog": obj.provisional_dog,
            "dog": ({
                "id": dog.id,
                "dog_code": dog.dog_code,
                "estimated_age": dog.estimated_age,
                "color": dog.color,
                "description": dog.description,
                "state": dog.state,
                "district": dog.district,
                "area_name": dog.area_name,
                "pincode": dog.pincode,
            } if dog else None),
            "clinic": ({
                "id": clinic.id,
                "name": clinic.name,
                "address": clinic.address,
                "city": clinic.city,
                "state": clinic.state,
                "pincode": clinic.pincode,
                "phone": clinic.phone,
                "email": clinic.email,
            } if clinic else None),
            "referral": ({
                "report_id": obj.work_assignment.report.id,
                "report_type": obj.work_assignment.report.report_type,
                "description": obj.work_assignment.report.description,
                "state": obj.work_assignment.report.state,
                "district": obj.work_assignment.report.district,
                "area_name": obj.work_assignment.report.area_name,
                "pincode": obj.work_assignment.report.pincode,
                "landmark": obj.work_assignment.report.landmark,
            } if getattr(obj, "work_assignment", None) and obj.work_assignment.report else None),
        }
