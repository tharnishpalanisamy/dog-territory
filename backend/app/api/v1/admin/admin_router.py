from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime

from pydantic import BaseModel, ConfigDict
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import admin_required, get_dashboard_service
from app.models import User
from app.services.protocol import DashboardServiceProtocol
from app.database import get_db
from app.repositories.implementation import UserRepository


class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: str
    phone_number: str | None
    role: str
    state: str | None
    district: str | None
    area_name: str | None
    pincode: str | None
    is_active: bool
    created_at: datetime


class AdminUserPage(BaseModel):
    items: list[AdminUserResponse]
    total: int
    limit: int
    offset: int


class UserActiveUpdate(BaseModel):
    is_active: bool

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/statistics")
async def get_admin_statistics(
    _admin: Annotated[User, Depends(admin_required)],
    service: Annotated[DashboardServiceProtocol, Depends(get_dashboard_service)],
):
    return await service.get_admin_statistics(_admin)


@router.get("/users", response_model=AdminUserPage)
async def list_admin_users(
    _admin: Annotated[User, Depends(admin_required)],
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    search: str | None = Query(default=None, max_length=100),
    role: str | None = Query(default=None, pattern="^(user|volunteer|veterinarian|admin)$"),
    is_active: bool | None = None,
):
    items, total = await UserRepository(db).list_admin_users(offset=offset, limit=limit, search=search, role=role, is_active=is_active)
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/users/{user_id}", response_model=AdminUserResponse)
async def get_admin_user(
    user_id: int,
    _admin: Annotated[User, Depends(admin_required)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    user = await UserRepository(db).get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/users/{user_id}/status", response_model=AdminUserResponse)
async def update_admin_user_status(
    user_id: int,
    payload: UserActiveUpdate,
    admin: Annotated[User, Depends(admin_required)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    repository = UserRepository(db)
    user = await repository.get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin.id and not payload.is_active:
        raise HTTPException(status_code=400, detail="You cannot deactivate your own account")
    await repository.set_active(user, payload.is_active)
    await db.commit()
    return user

__all__ = ["router"]
