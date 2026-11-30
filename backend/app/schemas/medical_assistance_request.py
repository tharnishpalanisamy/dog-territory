from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core import (
    MedicalAssignmentMode,
    MedicalIssueType,
    MedicalRequestStatus,
    MedicalSeverity,
)


class MedicalAssistanceRequestCreate(BaseModel):
    issue_type: MedicalIssueType
    severity: MedicalSeverity
    description: str = Field(min_length=1, max_length=10000)
    image_references: list[str] = Field(default_factory=list, max_length=8)
    additional_notes: str | None = Field(default=None, max_length=5000)

    @model_validator(mode="after")
    def validate_images(self):
        if any(len(image) > 2000 for image in self.image_references):
            raise ValueError("Image references must be at most 2000 characters")
        return self


class MedicalAssistanceReview(BaseModel):
    review_notes: str | None = Field(default=None, max_length=5000)


class MedicalAssignmentFromRequest(BaseModel):
    clinic_id: int = Field(gt=0)
    veterinarian_id: int | None = Field(default=None, gt=0)
    mode: MedicalAssignmentMode = MedicalAssignmentMode.CLINIC


class MedicalAssistanceRequestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dog_id: int | None
    work_assignment_id: int
    requested_by: int
    issue_type: MedicalIssueType
    severity: MedicalSeverity
    description: str
    image_references: list[str]
    additional_notes: str | None
    status: MedicalRequestStatus
    reviewed_by: int | None
    review_notes: str | None
    created_at: datetime
    updated_at: datetime
    reviewed_at: datetime | None
    medical_assignment_id: int | None = None

    @classmethod
    def from_request(cls, request):
        return cls(
            id=request.id, dog_id=request.dog_id,
            work_assignment_id=request.work_assignment_id,
            requested_by=request.requested_by, issue_type=request.issue_type,
            severity=request.severity, description=request.description,
            image_references=request.image_references,
            additional_notes=request.additional_notes, status=request.status,
            reviewed_by=request.reviewed_by, review_notes=request.review_notes,
            created_at=request.created_at, updated_at=request.updated_at,
            reviewed_at=request.reviewed_at,
            medical_assignment_id=request.medical_assignment.id if request.medical_assignment else None,
        )
