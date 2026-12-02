from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import DogCreationRequest, MedicalAssistanceRequest, Volunteer
from app.utilities import delete_image, save_image

from app.core import MedicalRequestStatus, MedicalSeverity, UserRole
from app.dependencies import get_medical_assistance_request_service, require_roles
from app.models import User
from app.models import Dog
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


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=MedicalAssistanceRequestResponse)
async def create_user_request(
    data: MedicalAssistanceRequestCreate,
    user: Annotated[User, Depends(require_roles(UserRole.USER))],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    if data.dog_id is None:
        raise HTTPException(422, "Select a registered dog")
    dog = await db.get(Dog, data.dog_id)
    if dog is None:
        raise HTTPException(404, "Registered dog not found")
    request = MedicalAssistanceRequest(
        dog_id=dog.id, requested_by=user.id, issue_type=data.issue_type,
        severity=data.severity, description=data.description,
        additional_notes=data.additional_notes, image_references=[],
    )
    db.add(request)
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise
    from app.repositories.implementation.medical_assistance_request_repository import MedicalAssistanceRequestRepository
    return response(await MedicalAssistanceRequestRepository(db).get_by_id(request.id))


@router.get("/mine", response_model=list[MedicalAssistanceRequestResponse])
async def my_user_requests(
    user: Annotated[User, Depends(require_roles(UserRole.USER))],
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    rows = await db.scalars(select(MedicalAssistanceRequest).where(
        MedicalAssistanceRequest.requested_by == user.id,
        MedicalAssistanceRequest.work_assignment_id.is_(None),
        MedicalAssistanceRequest.dog_creation_request_id.is_(None),
    ).order_by(MedicalAssistanceRequest.created_at.desc()).limit(limit).offset(offset))
    return [response(row) for row in rows.all()]


@router.post("/dog-creation/{dog_request_id}", status_code=status.HTTP_201_CREATED, response_model=MedicalAssistanceRequestResponse)
async def create_provisional_dog_request(dog_request_id: int,
    issue_type: Annotated[str, Form()], severity: Annotated[str, Form()],
    description: Annotated[str, Form()], user: Annotated[User, Depends(require_roles(UserRole.VOLUNTEER))],
    db: Annotated[AsyncSession, Depends(get_db)], additional_notes: Annotated[str | None, Form()] = None,
    images: Annotated[list[UploadFile] | None, File()] = None):
    volunteer = await db.scalar(select(Volunteer).where(Volunteer.user_id == user.id))
    dog_request = await db.get(DogCreationRequest, dog_request_id)
    if volunteer is None or volunteer.approval_status.value != "approved": raise HTTPException(403, "Approved volunteers only")
    if dog_request is None or dog_request.submitted_by != user.id: raise HTTPException(404, "Your provisional dog request was not found")
    if len(images or []) > 8: raise HTTPException(400, "A maximum of 8 supporting images is allowed")
    data = MedicalAssistanceRequestCreate(issue_type=issue_type, severity=severity, description=description, additional_notes=additional_notes)
    paths = []
    try:
        for image in images or []: paths.append(await save_image(image))
        medical_request = MedicalAssistanceRequest(dog_creation_request_id=dog_request.id, dog_id=dog_request.dog_id,
            work_assignment_id=dog_request.work_assignment_id, requested_by=user.id, issue_type=data.issue_type,
            severity=data.severity, description=data.description, image_references=paths, additional_notes=data.additional_notes)
        db.add(medical_request); await db.commit()
        from app.repositories.implementation.medical_assistance_request_repository import MedicalAssistanceRequestRepository
        return response(await MedicalAssistanceRequestRepository(db).get_by_id(medical_request.id))
    except Exception:
        await db.rollback()
        for path in paths: delete_image(path)
        raise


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
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.USER))],
    service: Annotated[MedicalAssistanceRequestService, Depends(get_medical_assistance_request_service)]):
    if user.role == UserRole.ADMIN:
        return response(await service.get_admin(request_id, user))
    request = await service.repository.get_by_id(request_id)
    if request is None or request.requested_by != user.id or request.work_assignment_id is not None or request.dog_creation_request_id is not None:
        raise HTTPException(404, "Medical assistance request not found")
    return response(request)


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
