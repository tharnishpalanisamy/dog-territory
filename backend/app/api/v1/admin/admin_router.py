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
from sqlalchemy import String, case, cast, func, literal, select, union_all
from sqlalchemy.orm import aliased
from app.models import (WorkAssignment, MedicalAssignment, Report, Dog, User as DbUser,
                        Veterinarian, Clinic)
from app.core import AssignmentStatus, MedicalAssignmentStatus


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


def _assignment_rows():
    work = (select(
        literal("work").label("category"), cast(WorkAssignment.id, String).label("id"),
        WorkAssignment.title.label("title"), Dog.dog_code.label("dog_code"),
        DbUser.username.label("assignee"), cast(WorkAssignment.priority, String).label("priority"),
        case((WorkAssignment.status == AssignmentStatus.OPEN, "open"),
             (WorkAssignment.status == AssignmentStatus.ASSIGNED, "open"),
             (WorkAssignment.status.in_([AssignmentStatus.ACCEPTED, AssignmentStatus.IN_PROGRESS]), "in_progress"),
             (WorkAssignment.status == AssignmentStatus.COMPLETED, "completed"), else_="cancelled").label("status"),
        cast(WorkAssignment.task_type, String).label("task_type"), WorkAssignment.created_at.label("created_at"),
        Report.pincode.label("pincode"), Report.district.label("district"), Report.state.label("state"),
        WorkAssignment.id.label("sort_id"),
    ).join(Report, Report.id == WorkAssignment.report_id)
      .outerjoin(Dog, Dog.id == WorkAssignment.dog_id)
      .outerjoin(DbUser, DbUser.id == WorkAssignment.assigned_to))
    medical_user = aliased(DbUser)
    medical = (select(
        literal("medical").label("category"), cast(MedicalAssignment.id, String).label("id"),
        MedicalAssignment.title.label("title"), Dog.dog_code.label("dog_code"),
        func.coalesce(Veterinarian.full_name, medical_user.username).label("assignee"), literal(None, type_=String).label("priority"),
        case((MedicalAssignment.status == MedicalAssignmentStatus.OPEN, "open"),
             (MedicalAssignment.status.in_([MedicalAssignmentStatus.CLAIMED, MedicalAssignmentStatus.IN_PROGRESS, MedicalAssignmentStatus.READY_FOR_PICKUP]), "in_progress"),
             (MedicalAssignment.status.in_([MedicalAssignmentStatus.RELEASED, MedicalAssignmentStatus.COMPLETED]), "completed"), else_="cancelled").label("status"),
        cast(MedicalAssignment.mode, String).label("task_type"), MedicalAssignment.created_at.label("created_at"),
        Clinic.pincode.label("pincode"), Clinic.city.label("district"), Clinic.state.label("state"),
        MedicalAssignment.id.label("sort_id"),
    ).outerjoin(Dog, Dog.id == MedicalAssignment.dog_id)
      .outerjoin(Veterinarian, Veterinarian.id == MedicalAssignment.veterinarian_id)
      .outerjoin(medical_user, medical_user.id == MedicalAssignment.volunteer_id)
      .outerjoin(Clinic, Clinic.id == MedicalAssignment.clinic_id))
    return union_all(work, medical).subquery()


@router.get("/assignments")
async def list_admin_assignments(
    _admin: Annotated[User, Depends(admin_required)], db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0),
    search: str | None = Query(None, max_length=100), category: str | None = Query(None, pattern="^(work|medical)$"),
    status_filter: str | None = Query(None, alias="status"), priority: str | None = None,
    task_type: str | None = None, assigned_person: str | None = None,
    pincode: str | None = None, district: str | None = None, state: str | None = None,
    date_from: datetime | None = None, date_to: datetime | None = None,
    sort_by: str = Query("created_at", pattern="^(created_at|title|status|category)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
):
    rows = _assignment_rows()
    conditions = []
    if category: conditions.append(rows.c.category == category)
    if status_filter: conditions.append(rows.c.status == status_filter)
    if priority: conditions.append(cast(rows.c.priority, String) == priority)
    if task_type: conditions.append(cast(rows.c.task_type, String) == task_type)
    if assigned_person: conditions.append(rows.c.assignee.ilike(f"%{assigned_person}%"))
    if pincode: conditions.append(rows.c.pincode == pincode)
    if district: conditions.append(rows.c.district.ilike(f"%{district}%"))
    if state: conditions.append(rows.c.state.ilike(f"%{state}%"))
    if date_from: conditions.append(rows.c.created_at >= date_from)
    if date_to: conditions.append(rows.c.created_at <= date_to)
    if search:
        term = f"%{search}%"
        conditions.append(rows.c.title.ilike(term) | rows.c.dog_code.ilike(term) | rows.c.assignee.ilike(term) | rows.c.id.ilike(term))
    filtered = select(rows).where(*conditions)
    count = await db.scalar(select(func.count()).select_from(filtered.subquery()))
    sort = rows.c[sort_by]
    result = await db.execute(filtered.order_by(sort.asc() if sort_order == "asc" else sort.desc(), rows.c.sort_id.desc()).limit(limit).offset(offset))
    return {"items": [dict(row) for row in result.mappings().all()], "total": count or 0, "limit": limit, "offset": offset}


@router.get("/assignments/statistics")
async def admin_assignment_statistics(_admin: Annotated[User, Depends(admin_required)], db: Annotated[AsyncSession, Depends(get_db)]):
    rows = _assignment_rows()
    result = await db.execute(select(
        func.count().label("total"),
        func.count().filter(rows.c.status == "open").label("open"),
        func.count().filter(rows.c.status == "in_progress").label("in_progress"),
        func.count().filter(rows.c.status == "completed").label("completed"),
        func.count().filter(rows.c.category == "work").label("work"),
        func.count().filter(rows.c.category == "medical").label("medical"),
    ).select_from(rows))
    return dict(result.mappings().one())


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
