from datetime import datetime
from decimal import Decimal
from typing import Annotated

from app.core import DogVaccinationStatus, UserRole
from app.dependencies import get_dog_service, get_volunteer_service, require_roles
from app.models import User
from app.schemas import (
    DogCreate,
    DogDetailResponse,
    DogFilterParams,
    DogSummaryResponse,
    DogUpdate,
)
from app.services.protocol import DogServiceProtocol, VolunteerServiceProtocol
from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from pydantic import ValidationError

router = APIRouter(prefix="/dogs", tags=["Dog"])


@router.post(
    "/admin-direct",
    response_model=DogDetailResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_admin_dog_directly(
    state: Annotated[str, Form(min_length=1, max_length=50)],
    district: Annotated[str, Form(min_length=1, max_length=50)],
    area_name: Annotated[str, Form(min_length=1, max_length=100)],
    pin_code: Annotated[str, Form(pattern=r"^[1-9][0-9]{5}$")],
    latitude: Annotated[Decimal, Form(ge=-90, le=90)],
    longitude: Annotated[Decimal, Form(ge=-180, le=180)],
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[DogServiceProtocol, Depends(get_dog_service)],
    estimated_age: Annotated[int | None, Form(ge=0, le=30)] = None,
    color: Annotated[str | None, Form(max_length=50)] = None,
    description: Annotated[str | None, Form(max_length=255)] = None,
    is_sterilized: Annotated[bool | None, Form()] = None,
    vaccination_status: Annotated[DogVaccinationStatus, Form()] = DogVaccinationStatus.UNKNOWN,
    vaccination_date: Annotated[datetime | None, Form()] = None,
    booster_dose_date: Annotated[datetime | None, Form()] = None,
    images: Annotated[list[UploadFile] | None, File()] = None,
) -> DogDetailResponse:
    try:
        dog_data = DogCreate(
            state=state,
            district=district,
            area_name=area_name,
            pin_code=pin_code,
            latitude=latitude,
            longitude=longitude,
            estimated_age=estimated_age,
            color=color,
            description=description,
            is_sterilized=is_sterilized,
            vaccination_status=vaccination_status,
            vaccination_date=vaccination_date,
            booster_dose_date=booster_dose_date,
        )
    except ValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return await service.create_dog(dog_data, user, images)


# CREATE DOG
@router.post(
    "/",
    response_model=DogDetailResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_dog(
    dog_data: DogCreate,
    service: Annotated[DogServiceProtocol, Depends(get_dog_service)],
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VOLUNTEER))],
    volunteer_service: Annotated[
        VolunteerServiceProtocol, Depends(get_volunteer_service)
    ],
) -> DogDetailResponse:
    if user.role == UserRole.VOLUNTEER:
        await volunteer_service.require_approved_volunteer(user.id)
    return await service.create_dog(dog_data, user)


# GET ALL DOGS (SUMMARY)
@router.get(
    "/",
    response_model=list[DogSummaryResponse],
)
async def get_all_dogs(
    user: Annotated[
        User,
        Depends(
            require_roles(
                UserRole.ADMIN, UserRole.VOLUNTEER, UserRole.USER, UserRole.VETERINARIAN
            )
        ),
    ],
    service: Annotated[DogServiceProtocol, Depends(get_dog_service)],
    filters: Annotated[DogFilterParams, Depends()],
    volunteer_service: Annotated[
        VolunteerServiceProtocol, Depends(get_volunteer_service)
    ],
) -> list[DogSummaryResponse]:
    if user.role == UserRole.VOLUNTEER:
        await volunteer_service.require_approved_volunteer(user.id)
    return await service.get_all_dogs(
        filters=filters,
        limit=filters.limit,
        offset=filters.offset,
    )


# GET DOG BY ID (DETAIL)
@router.get(
    "/{dog_id:int}",
    response_model=DogDetailResponse,
)
async def get_dog_by_id(
    dog_id: int,
    user: Annotated[
        User,
        Depends(
            require_roles(
                UserRole.USER,
                UserRole.ADMIN,
                UserRole.VOLUNTEER,
                UserRole.VETERINARIAN,
            )
        ),
    ],
    service: Annotated[DogServiceProtocol, Depends(get_dog_service)],
    volunteer_service: Annotated[
        VolunteerServiceProtocol, Depends(get_volunteer_service)
    ],
) -> DogDetailResponse:
    if user.role == UserRole.VOLUNTEER:
        await volunteer_service.require_approved_volunteer(user.id)
    return await service.get_dog_by_id(dog_id)


# UPDATE DOG BY ID
@router.patch(
    "/{dog_id:int}",
    response_model=DogDetailResponse,
)
async def update_dog_by_id(
    dog_id: int,
    dog_data: DogUpdate,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VOLUNTEER))],
    service: Annotated[DogServiceProtocol, Depends(get_dog_service)],
    volunteer_service: Annotated[
        VolunteerServiceProtocol, Depends(get_volunteer_service)
    ],
) -> DogDetailResponse:
    if user.role == UserRole.VOLUNTEER:
        await volunteer_service.require_approved_volunteer(user.id)
    return await service.update_dog_by_id(dog_id, dog_data)


# UPDATE DOG BY DOG CODE
@router.patch(
    "/code/{dog_code}",
    response_model=DogDetailResponse,
)
async def update_dog_by_dog_code(
    dog_code: str,
    dog_data: DogUpdate,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VOLUNTEER))],
    service: Annotated[DogServiceProtocol, Depends(get_dog_service)],
    volunteer_service: Annotated[
        VolunteerServiceProtocol, Depends(get_volunteer_service)
    ],
) -> DogDetailResponse:
    if user.role == UserRole.VOLUNTEER:
        await volunteer_service.require_approved_volunteer(user.id)
    return await service.update_dog_by_dog_code(dog_code, dog_data)


# DELETE DOG BY ID
@router.delete(
    "/{dog_id:int}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_dog_by_id(
    dog_id: int,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[DogServiceProtocol, Depends(get_dog_service)],
) -> None:
    await service.delete_dog_by_id(dog_id)


# GET DOG BY DOG CODE (DETAIL)
@router.get(
    "/code/{dog_code}",
    response_model=DogDetailResponse,
)
async def get_dog_by_dog_code(
    dog_code: str,
    user: Annotated[
        User,
        Depends(
            require_roles(
                UserRole.USER,
                UserRole.ADMIN,
                UserRole.VOLUNTEER,
                UserRole.VETERINARIAN,
            )
        ),
    ],
    service: Annotated[DogServiceProtocol, Depends(get_dog_service)],
    volunteer_service: Annotated[
        VolunteerServiceProtocol, Depends(get_volunteer_service)
    ],
) -> DogDetailResponse:
    if user.role == UserRole.VOLUNTEER:
        await volunteer_service.require_approved_volunteer(user.id)
    return await service.get_dog_by_dog_code(dog_code)


# DELETE DOG BY DOG CODE
@router.delete(
    "/code/{dog_code}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_dog_by_dog_code(
    dog_code: str,
    user: Annotated[User, Depends(require_roles(UserRole.ADMIN))],
    service: Annotated[DogServiceProtocol, Depends(get_dog_service)],
) -> None:
    await service.delete_dog_by_dog_code(dog_code)
