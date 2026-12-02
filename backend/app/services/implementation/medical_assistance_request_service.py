from datetime import UTC, datetime

from sqlalchemy.exc import IntegrityError
from fastapi import UploadFile
from app.utilities import delete_image, save_image

from app.core import (
    AssignmentStatus,
    MedicalAssignmentStatus,
    MedicalRequestStatus,
    UserRole,
    VeterinarianApprovalStatus,
    VolunteerApprovalStatus,
)
from app.exceptions import AssignmentNotFoundException, NotAuthorizedException
from app.models import MedicalAssignment, MedicalAssistanceRequest, User


class MedicalAssistanceRequestService:
    def __init__(self, db, repository, assignment_repository, medical_repository, veterinarian_repository, clinic_repository):
        self.db = db
        self.repository = repository
        self.assignment_repository = assignment_repository
        self.medical_repository = medical_repository
        self.veterinarian_repository = veterinarian_repository
        self.clinic_repository = clinic_repository

    async def create(self, assignment_id: int, data, user: User, images: list[UploadFile] | None = None):
        if user.role != UserRole.VOLUNTEER:
            raise NotAuthorizedException("Only volunteers can request medical assistance")
        assignment = await self.assignment_repository.get_by_id(assignment_id)
        if assignment is None:
            raise AssignmentNotFoundException(f"Assignment with id {assignment_id} not found")
        if assignment.assigned_to != user.id:
            raise NotAuthorizedException("You are not authorized to request assistance for this assignment")
        volunteer = await self.assignment_repository.get_volunteer_by_user_id(user.id)
        if volunteer is None or volunteer.approval_status != VolunteerApprovalStatus.APPROVED:
            raise NotAuthorizedException("An approved volunteer profile is required")
        if assignment.status not in (AssignmentStatus.ACCEPTED, AssignmentStatus.IN_PROGRESS, AssignmentStatus.COMPLETED):
            raise NotAuthorizedException("This assignment is not in a valid state for medical assistance")
        if await self.repository.has_pending(assignment_id):
            raise NotAuthorizedException("A pending medical request already exists for this assignment")
        image_paths = []
        try:
            if len(images or []) > 8:
                raise NotAuthorizedException("A maximum of 8 supporting images is allowed")
            for image in images or []:
                image_paths.append(await save_image(image))
        except Exception:
            for path in image_paths:
                delete_image(path)
            raise
        request = MedicalAssistanceRequest(
            dog_id=assignment.dog_id or (assignment.report.dog_id if assignment.report else None),
            work_assignment_id=assignment.id,
            requested_by=user.id,
            **data.model_dump(exclude={"image_references", "dog_id"}),
            image_references=image_paths,
        )
        try:
            result = await self.repository.create(request)
            await self.db.commit()
            return await self.repository.get_by_id(result.id)
        except IntegrityError as error:
            await self.db.rollback()
            for path in image_paths:
                delete_image(path)
            raise NotAuthorizedException(
                "A pending medical request already exists for this assignment"
            ) from error
        except Exception:
            await self.db.rollback()
            for path in image_paths:
                delete_image(path)
            raise

    async def for_assignment(self, assignment_id: int, user: User):
        assignment = await self.assignment_repository.get_by_id(assignment_id)
        if assignment is None:
            raise AssignmentNotFoundException(f"Assignment with id {assignment_id} not found")
        if user.role != UserRole.ADMIN and assignment.assigned_to != user.id:
            raise NotAuthorizedException("You are not authorized to view this assignment")
        request = await self.repository.get_for_assignment(assignment_id)
        if request and user.role != UserRole.ADMIN and request.requested_by != user.id:
            raise NotAuthorizedException("You are not authorized to view this request")
        return request

    async def list(self, status_filter, severity, limit, offset, user):
        if user.role != UserRole.ADMIN:
            raise NotAuthorizedException("Only admins can review medical requests")
        return await self.repository.list(status_filter, severity, limit, offset)

    async def get_admin(self, request_id, user):
        if user.role != UserRole.ADMIN:
            raise NotAuthorizedException("Only admins can review medical requests")
        request = await self.repository.get_by_id(request_id)
        if request is None:
            raise AssignmentNotFoundException("Medical assistance request not found")
        return request

    async def review(self, request_id, status, data, user):
        request = await self.get_admin(request_id, user)
        if request.status != MedicalRequestStatus.PENDING:
            raise NotAuthorizedException("Only pending requests can be reviewed")
        if status == MedicalRequestStatus.REJECTED and not (data.review_notes or "").strip():
            raise NotAuthorizedException("A rejection explanation is required")
        try:
            request.status = status
            request.reviewed_by = user.id
            request.review_notes = data.review_notes
            request.reviewed_at = datetime.now(UTC)
            await self.db.commit()
            return await self.repository.get_by_id(request_id)
        except Exception:
            await self.db.rollback()
            raise

    async def create_medical_assignment(self, request_id, data, user):
        request = await self.get_admin(request_id, user)
        if request.status != MedicalRequestStatus.APPROVED:
            raise NotAuthorizedException("Approve the request before creating a medical assignment")
        if request.medical_assignment is not None or await self.repository.get_medical_assignment_for_request(request_id):
            raise NotAuthorizedException("A medical assignment already exists for this request")
        clinic = await self.clinic_repository.get_by_id(data.clinic_id)
        if clinic is None or not clinic.is_active:
            raise NotAuthorizedException("Select an active clinic")
        veterinarian_id = None
        if data.veterinarian_id is not None:
            veterinarian = await self.veterinarian_repository.get_by_id(data.veterinarian_id)
            if veterinarian is None or veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED or veterinarian.clinic_id != clinic.id:
                raise NotAuthorizedException("Select an approved veterinarian at the chosen clinic")
            veterinarian_id = veterinarian.id
        assignment = MedicalAssignment(
            medical_request_id=request.id,
            request=request,
            dog_id=request.dog_id,
            work_assignment_id=request.work_assignment_id,
            clinic_id=clinic.id,
            created_by=user.id,
            volunteer_id=request.requested_by,
            veterinarian_id=veterinarian_id,
            title=f"{request.issue_type.value.title()} assistance: {request.description[:100]}",
            description=request.description + (f"\n\nAdditional notes: {request.additional_notes}" if request.additional_notes else ""),
            mode=data.mode,
            status=MedicalAssignmentStatus.OPEN,
        )
        try:
            await self.medical_repository.create(assignment)
            await self.db.commit()
            return assignment
        except Exception:
            await self.db.rollback()
            raise
