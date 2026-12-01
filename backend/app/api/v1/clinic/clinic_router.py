from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core import UserRole
from app.dependencies import get_clinic_service, require_roles
from app.models import User
from app.schemas import (
    ClinicCreate,
    ClinicDetailResponse,
    ClinicFilterParams,
    ClinicListItem,
    ClinicListResponse,
    ClinicRegistrationRequestCreate,
    ClinicRegistrationRequestResponse,
    ClinicRequestReview,
    ClinicResponse,
    ClinicStatistics,
    ClinicUpdate,
    VeterinarianClinicAssignment,
    VeterinarianResponse,
)
from app.services.protocol import ClinicServiceProtocol

router = APIRouter(prefix="/clinics", tags=["Clinics"])


@router.post("/", response_model=ClinicResponse, status_code=status.HTTP_201_CREATED)
async def create_clinic(
    data: ClinicCreate,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    return await service.create(data)


@router.get("/statistics", response_model=ClinicStatistics)
async def clinic_statistics(
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    return await service.statistics()


@router.post(
    "/requests",
    response_model=ClinicRegistrationRequestResponse,
    status_code=status.HTTP_201_CREATED,
)
async def submit_clinic_request(
    data: ClinicRegistrationRequestCreate,
    user: Annotated[
        User,
        Depends(
            require_roles(UserRole.USER, UserRole.VOLUNTEER, UserRole.VETERINARIAN)
        ),
    ],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    return await service.create_request(data, user)


@router.get("/requests/mine", response_model=list[ClinicRegistrationRequestResponse])
async def list_my_clinic_requests(
    user: Annotated[
        User,
        Depends(
            require_roles(UserRole.USER, UserRole.VOLUNTEER, UserRole.VETERINARIAN)
        ),
    ],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    return await service.list_my_requests(user, limit, offset)


@router.get("/requests", response_model=list[ClinicRegistrationRequestResponse])
async def list_admin_clinic_requests(
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    return await service.list_all_requests(limit, offset)


@router.get("/requests/{request_id}", response_model=ClinicRegistrationRequestResponse)
async def get_my_clinic_request(
    request_id: int,
    user: Annotated[
        User,
        Depends(
            require_roles(UserRole.USER, UserRole.VOLUNTEER, UserRole.VETERINARIAN)
        ),
    ],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    return await service.get_my_request(request_id, user)


@router.put("/requests/{request_id}", response_model=ClinicRegistrationRequestResponse)
async def update_my_clinic_request(
    request_id: int,
    data: ClinicRegistrationRequestCreate,
    user: Annotated[
        User,
        Depends(
            require_roles(UserRole.USER, UserRole.VOLUNTEER, UserRole.VETERINARIAN)
        ),
    ],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    return await service.update_my_request(request_id, data, user)


@router.delete("/requests/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_my_clinic_request(
    request_id: int,
    user: Annotated[
        User,
        Depends(
            require_roles(UserRole.USER, UserRole.VOLUNTEER, UserRole.VETERINARIAN)
        ),
    ],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    await service.delete_my_request(request_id, user)


@router.post(
    "/requests/{request_id}/approve", response_model=ClinicRegistrationRequestResponse
)
async def approve_clinic_request(
    request_id: int,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    return await service.review_request(request_id, ClinicRequestReview(), user, True)


@router.post(
    "/requests/{request_id}/reject", response_model=ClinicRegistrationRequestResponse
)
async def reject_clinic_request(
    request_id: int,
    data: ClinicRequestReview,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    return await service.review_request(request_id, data, user, False)


@router.get("/", response_model=ClinicListResponse)
async def get_all_clinics(
    user: Annotated[
        User,
        Depends(
            require_roles(
                UserRole.ADMIN, UserRole.USER, UserRole.VOLUNTEER, UserRole.VETERINARIAN
            )
        ),
    ],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
    filters: Annotated[ClinicFilterParams, Depends()],
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    if user.role != UserRole.ADMIN:
        filters.is_active = True
    items, total = await service.get_all(filters, limit, offset)
    return {
        "items": [
            ClinicListItem.model_validate(
                {
                    **ClinicResponse.model_validate(item).model_dump(),
                    "veterinarian_count": len(item.veterinarians),
                }
            )
            for item in items
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/{clinic_id}", response_model=ClinicDetailResponse)
async def get_clinic_by_id(
    clinic_id: int,
    user: Annotated[
        User,
        Depends(
            require_roles(
                UserRole.ADMIN, UserRole.USER, UserRole.VOLUNTEER, UserRole.VETERINARIAN
            )
        ),
    ],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    clinic = await service.get_by_id(clinic_id)
    if user.role != UserRole.ADMIN and not clinic.is_active:
        raise HTTPException(status_code=404, detail="Clinic not found")
    return clinic


@router.patch("/{clinic_id}", response_model=ClinicResponse)
async def update_clinic(
    clinic_id: int,
    data: ClinicUpdate,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    return await service.update(clinic_id, data)


@router.delete("/{clinic_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_clinic(
    clinic_id: int,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    await service.delete(clinic_id)


@router.put(
    "/veterinarians/{veterinarian_id}/clinic",
    response_model=VeterinarianResponse,
)
async def assign_veterinarian_clinic(
    veterinarian_id: int,
    data: VeterinarianClinicAssignment,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[ClinicServiceProtocol, Depends(get_clinic_service)],
):
    return await service.assign_veterinarian(veterinarian_id, data.clinic_id)
