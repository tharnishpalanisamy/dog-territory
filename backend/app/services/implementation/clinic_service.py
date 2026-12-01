from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import ClinicRequestStatus, UserRole, VeterinarianApprovalStatus
from app.exceptions import ClinicInUseException, ClinicNotFoundException
from app.models import Clinic, ClinicRegistrationRequest, User, Veterinarian
from app.repositories.protocols import ClinicRepositoryProtocol
from app.schemas import (
    ClinicCreate,
    ClinicFilterParams,
    ClinicRegistrationRequestCreate,
    ClinicRequestReview,
    ClinicUpdate,
)


class ClinicService:
    def __init__(self, db: AsyncSession, repository: ClinicRepositoryProtocol):
        self.db = db
        self.repository = repository

    async def create(self, data: ClinicCreate) -> Clinic:
        clinic = Clinic(**data.model_dump())
        try:
            result = await self.repository.create(clinic)
            await self.db.commit()
            return result
        except Exception:
            await self.db.rollback()
            raise

    async def get_all(
        self, filters: ClinicFilterParams, limit: int, offset: int
    ) -> tuple[list[Clinic], int]:
        return (
            await self.repository.get_all(filters, limit, offset),
            await self.repository.count(filters),
        )

    async def create_request(self, data: ClinicRegistrationRequestCreate, user: User):
        request = ClinicRegistrationRequest(
            **data.model_dump(),
            submitted_by=user.id,
            submitted_role=UserRole(user.role).value,
            status=ClinicRequestStatus.PENDING,
        )
        try:
            result = await self.repository.create_request(request)
            await self.db.commit()
            return result
        except Exception:
            await self.db.rollback()
            raise

    async def list_my_requests(self, user: User, limit: int, offset: int):
        return await self.repository.list_requests(
            submitter_id=user.id, limit=limit, offset=offset
        )

    async def get_my_request(self, request_id: int, user: User):
        request = await self.repository.get_request(request_id)
        if request is None or request.submitted_by != user.id:
            raise HTTPException(status_code=404, detail="Clinic request not found")
        return request

    async def update_my_request(
        self, request_id: int, data: ClinicRegistrationRequestCreate, user: User
    ):
        request = await self.get_my_request(request_id, user)
        if request.status != ClinicRequestStatus.PENDING:
            raise HTTPException(
                status_code=409, detail="Only pending requests can be edited"
            )
        try:
            for field, value in data.model_dump().items():
                setattr(request, field, value)
            request.updated_at = datetime.now(UTC)
            await self.db.commit()
            await self.db.refresh(request)
            return request
        except Exception:
            await self.db.rollback()
            raise

    async def delete_my_request(self, request_id: int, user: User):
        request = await self.get_my_request(request_id, user)
        if request.status != ClinicRequestStatus.PENDING:
            raise HTTPException(
                status_code=409, detail="Only pending requests can be deleted"
            )
        try:
            await self.repository.delete_request(request)
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

    async def list_all_requests(self, limit: int, offset: int):
        return await self.repository.list_requests(limit=limit, offset=offset)

    async def review_request(
        self, request_id: int, payload: ClinicRequestReview, admin: User, approve: bool
    ):
        request = await self.repository.get_request(request_id, lock=True)
        if request is None:
            raise HTTPException(status_code=404, detail="Clinic request not found")
        if request.status != ClinicRequestStatus.PENDING:
            return request
        try:
            request.reviewed_by = admin.id
            request.reviewed_at = datetime.now(UTC)
            if approve:
                clinic = Clinic(
                    name=request.clinic_name,
                    address=request.address,
                    city=request.city,
                    state=request.state,
                    pincode=request.pincode,
                    phone=request.phone,
                    email=request.email,
                    is_active=True,
                )
                self.db.add(clinic)
                await self.db.flush()
                request.clinic_id = clinic.id
                request.status = ClinicRequestStatus.APPROVED
                request.rejection_reason = None
            else:
                if not payload.rejection_reason or not payload.rejection_reason.strip():
                    raise HTTPException(
                        status_code=422, detail="A rejection reason is required"
                    )
                request.status = ClinicRequestStatus.REJECTED
                request.rejection_reason = payload.rejection_reason.strip()
            await self.db.commit()
            await self.db.refresh(request)
            return request
        except Exception:
            await self.db.rollback()
            raise

    async def statistics(self) -> dict[str, int]:
        return await self.repository.statistics()

    async def get_by_id(self, clinic_id: int) -> Clinic:
        clinic = await self.repository.get_by_id(clinic_id)
        if clinic is None:
            raise ClinicNotFoundException(f"Clinic with id {clinic_id} not found")
        return clinic

    async def update(self, clinic_id: int, data: ClinicUpdate) -> Clinic:
        clinic = await self.get_by_id(clinic_id)
        fields = data.model_dump(exclude_unset=True)
        try:
            if fields.get("is_active") is False and clinic.is_active:
                await self.db.execute(
                    update(Veterinarian)
                    .where(Veterinarian.clinic_id == clinic_id)
                    .values(clinic_id=None)
                )
            result = await self.repository.update(clinic, fields)
            await self.db.commit()
            return result
        except Exception:
            await self.db.rollback()
            raise

    async def assign_veterinarian(self, veterinarian_id: int, clinic_id: int | None):
        veterinarian = await self.db.get(Veterinarian, veterinarian_id)
        if veterinarian is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Veterinarian not found",
            )
        if veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only approved veterinarians can be assigned to a clinic",
            )
        if clinic_id is not None:
            clinic = await self.get_by_id(clinic_id)
            if not clinic.is_active:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Veterinarians cannot be assigned to an inactive clinic",
                )
        elif veterinarian.clinic_id is not None:
            old_clinic = await self.db.get(Clinic, veterinarian.clinic_id)
            if old_clinic is not None and old_clinic.is_active:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Veterinarians can only be unassigned from inactive clinics",
                )
        if veterinarian.clinic_id == clinic_id:
            return veterinarian
        try:
            veterinarian.clinic_id = clinic_id
            await self.db.commit()
            await self.db.refresh(veterinarian)
            return veterinarian
        except Exception:
            await self.db.rollback()
            raise

    async def delete(self, clinic_id: int) -> None:
        clinic = await self.get_by_id(clinic_id)
        try:
            await self.repository.delete(clinic)
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise ClinicInUseException(
                "Clinic cannot be deleted while veterinarians or assignments refer to it"
            ) from exc
        except Exception:
            await self.db.rollback()
            raise
