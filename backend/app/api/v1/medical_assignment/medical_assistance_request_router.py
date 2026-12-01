from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status

from app.core import MedicalRequestStatus, MedicalSeverity, UserRole
from app.dependencies import get_medical_assistance_request_service, require_roles
from app.models import User
from app.schemas import (
    MedicalAssignmentFromRequest,
    MedicalAssistanceRequestCreate,
    MedicalAssistanceRequestResponse,
    MedicalAssistanceReview,
)
from app.services.implementation import MedicalAssistanceRequestService

router = APIRouter(prefix="/medical-assistance-requests", tags=["Medical Assistance Requests"])


def response(request):
    return MedicalAssistanceRequestResponse.from_request(request)


@router.post("/assignments/{assignment_id}", status_code=status.HTTP_201_CREATED, response_model=MedicalAssistanceRequestResponse)
async def create_request(assignment_id: int,
    issue_type: Annotated[str, Form()], severity: Annotated[str, Form()],
    description: Annotated[str, Form()],
    user: Annotated[User, Depends(require_roles(UserRole.VOLUNTEER))],
    service: Annotated[MedicalAssistanceRequestService, Depends(get_medical_assistance_request_service)],
    additional_notes: Annotated[str | None, Form()] = None,
    images: Annotated[list[UploadFile] | None, File()] = None):
    data = MedicalAssistanceRequestCreate(
        issue_type=issue_type, severity=severity, description=description,
        additional_notes=additional_notes, image_references=[],
    )
    return response(await service.create(assignment_id, data, user, images))


@router.get("/assignments/{assignment_id}", response_model=MedicalAssistanceRequestResponse | None)
async def get_assignment_request(assignment_id: int,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VOLUNTEER))],
    service: Annotated[MedicalAssistanceRequestService, Depends(get_medical_assistance_request_service)]):
    request = await service.for_assignment(assignment_id, user)
    return response(request) if request else None


@router.get("/", response_model=dict)
async def list_requests(status_filter: MedicalRequestStatus | None = Query(alias="status", default=None),
    severity: MedicalSeverity | None = None,
    limit: int = Query(default=20, ge=1, le=100), offset: int = Query(default=0, ge=0),
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))] = None,
    service: Annotated[MedicalAssistanceRequestService, Depends(get_medical_assistance_request_service)] = None):
    items, total = await service.list(status_filter, severity, limit, offset, user)
    return {"items": [response(item) for item in items], "total": total, "limit": limit, "offset": offset}


@router.get("/{request_id:int}", response_model=MedicalAssistanceRequestResponse)
async def get_request(request_id: int,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[MedicalAssistanceRequestService, Depends(get_medical_assistance_request_service)]):
    return response(await service.get_admin(request_id, user))


@router.patch("/{request_id}/approve", response_model=MedicalAssistanceRequestResponse)
async def approve_request(request_id: int, data: MedicalAssistanceReview,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[MedicalAssistanceRequestService, Depends(get_medical_assistance_request_service)]):
    return response(await service.review(request_id, MedicalRequestStatus.APPROVED, data, user))


@router.patch("/{request_id}/reject", response_model=MedicalAssistanceRequestResponse)
async def reject_request(request_id: int, data: MedicalAssistanceReview,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[MedicalAssistanceRequestService, Depends(get_medical_assistance_request_service)]):
    return response(await service.review(request_id, MedicalRequestStatus.REJECTED, data, user))


@router.post("/{request_id}/medical-assignment", status_code=status.HTTP_201_CREATED)
async def create_medical_assignment(request_id: int, data: MedicalAssignmentFromRequest,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[MedicalAssistanceRequestService, Depends(get_medical_assistance_request_service)]):
    return await service.create_medical_assignment(request_id, data, user)
