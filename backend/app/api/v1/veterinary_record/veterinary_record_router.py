from typing import Annotated

from app.core import UserRole
from app.dependencies import get_veterinary_record_service, require_roles
from app.models import User
from app.schemas import VeterinaryRecordCreate, VeterinaryRecordFilterParams, VeterinaryRecordResponse
from app.services.protocol import VeterinaryRecordServiceProtocol
from fastapi import APIRouter, Depends, status

router = APIRouter(prefix="/veterinary-records", tags=["Veterinary Records"])
legacy_router = APIRouter(prefix="/veterinary-record", tags=["Veterinary Records"])

@router.post(
    "/", summary="create veterinary record", status_code=status.HTTP_201_CREATED,
    response_model=VeterinaryRecordResponse,
)
async def create_veterinary_record(
    data: VeterinaryRecordCreate,
    user: Annotated[User, Depends(require_roles(UserRole.VETERINARIAN))],
    service: Annotated[
        VeterinaryRecordServiceProtocol, Depends(get_veterinary_record_service)
    ],
):
    return await service.create_veterinary_record(data, user)


legacy_router.add_api_route(
    "/", create_veterinary_record, methods=["POST"],
    status_code=status.HTTP_201_CREATED, response_model=VeterinaryRecordResponse,
)


@router.get("/", response_model=list[VeterinaryRecordResponse])
async def list_veterinary_records(
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VETERINARIAN))],
    service: Annotated[VeterinaryRecordServiceProtocol, Depends(get_veterinary_record_service)],
    filters: Annotated[VeterinaryRecordFilterParams, Depends()],
    limit: int = 20,
    offset: int = 0,
):
    return await service.list_records(filters, limit, offset, user)


@router.get("/stats/workspace")
async def veterinary_record_stats(user: Annotated[User, Depends(require_roles(UserRole.VETERINARIAN))], service: Annotated[VeterinaryRecordServiceProtocol, Depends(get_veterinary_record_service)]):
    return await service.workspace_stats(user)


@router.get("/dogs/options")
async def veterinary_dog_options(user: Annotated[User, Depends(require_roles(UserRole.VETERINARIAN))], service: Annotated[VeterinaryRecordServiceProtocol, Depends(get_veterinary_record_service)], search: str | None = None):
    return await service.get_dog_options(user, search)


@router.get("/assignments/options")
async def veterinary_assignment_options(user: Annotated[User, Depends(require_roles(UserRole.VETERINARIAN))], service: Annotated[VeterinaryRecordServiceProtocol, Depends(get_veterinary_record_service)]):
    return await service.get_assignment_options(user)


@router.get("/dog/{dog_id}", response_model=list[VeterinaryRecordResponse])
async def dog_veterinary_history(
    dog_id: int,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VETERINARIAN))],
    service: Annotated[VeterinaryRecordServiceProtocol, Depends(get_veterinary_record_service)],
    limit: int = 20,
    offset: int = 0,
):
    return await service.dog_history(dog_id, limit, offset, user)


@router.get("/{record_id}", response_model=VeterinaryRecordResponse)
async def veterinary_record_detail(
    record_id: int,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VETERINARIAN))],
    service: Annotated[VeterinaryRecordServiceProtocol, Depends(get_veterinary_record_service)],
):
    return await service.get_record(record_id, user)


