from datetime import datetime
from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from app.core import UserRole
from app.dependencies import get_dog_vaccination_service, require_roles
from app.models import User
from app.schemas import DogVaccinationCreate, DogVaccinationFilterParams, DogVaccinationResponse, DogVaccinationUpdate

router = APIRouter(prefix="/dog-vaccinations", tags=["Dog Vaccinations"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=DogVaccinationResponse)
async def create_vaccination(data: DogVaccinationCreate, user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VETERINARIAN))], service=Depends(get_dog_vaccination_service)):
    return await service.create(data, user)


@router.get("/", response_model=list[DogVaccinationResponse])
async def list_vaccinations(user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VETERINARIAN))], filters: Annotated[DogVaccinationFilterParams, Depends()], service=Depends(get_dog_vaccination_service), limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    return await service.list(filters, limit, offset, user)


@router.get("/stats/workspace")
async def vaccination_stats(user: Annotated[User, Depends(require_roles(UserRole.VETERINARIAN))], service=Depends(get_dog_vaccination_service)):
    return await service.workspace_stats(user)


@router.get("/upcoming", response_model=list[DogVaccinationResponse])
async def upcoming_vaccinations(user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VETERINARIAN))], service=Depends(get_dog_vaccination_service), due_before: datetime | None = None, limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    return await service.upcoming(due_before, limit, offset, user)


@router.get("/dog/{dog_id}", response_model=list[DogVaccinationResponse])
async def dog_vaccination_history(dog_id: int, user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VETERINARIAN))], service=Depends(get_dog_vaccination_service), limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    return await service.dog_history(dog_id, limit, offset, user)


@router.get("/{vaccination_id}", response_model=DogVaccinationResponse)
async def vaccination_detail(vaccination_id: int, user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VETERINARIAN))], service=Depends(get_dog_vaccination_service)):
    return await service.get(vaccination_id, user)


@router.patch("/{vaccination_id}", response_model=DogVaccinationResponse)
async def update_vaccination(vaccination_id: int, data: DogVaccinationUpdate, user: Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.VETERINARIAN))], service=Depends(get_dog_vaccination_service)):
    return await service.update(vaccination_id, data, user)
