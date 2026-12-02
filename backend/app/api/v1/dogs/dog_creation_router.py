from datetime import datetime
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import UserRole
from app.database import get_db
from app.dependencies.auth_dependency import get_current_user, require_roles
from app.models import DogCreationRequest, DogCreationRequestImage, MedicalAssistanceRequest, User, Volunteer
from app.core.enums import DogCreationImageType
from app.repositories.implementation.dog_creation_repository import DogCreationRepository
from app.schemas.dog_creation import DogCreationCollarUpdate, DogCreationOut, DogCreationReview, DogCreationSubmit
from app.services.implementation.dog_creation_service import DogCreationService

router = APIRouter(prefix="/dog-creation-requests", tags=["Dog Creation"])
UPLOAD_ROOT = Path(__file__).resolve().parents[4] / "uploads" / "dog_creation"
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_BYTES = 5 * 1024 * 1024


def service(db: AsyncSession) -> DogCreationService:
    return DogCreationService(db, DogCreationRepository(db))


@router.post("", response_model=DogCreationOut, status_code=201)
async def submit_request(payload: DogCreationSubmit, user: User = Depends(require_roles(UserRole.VOLUNTEER)), db: AsyncSession = Depends(get_db)):
    volunteer = await db.scalar(select(Volunteer).where(Volunteer.user_id == user.id))
    if volunteer is None or volunteer.approval_status.value != "approved":
        raise HTTPException(403, "Approved volunteers only")
    return await service(db).submit(payload.model_dump(), user.id)


@router.get("/mine")
async def list_mine(user: User = Depends(require_roles(UserRole.VOLUNTEER)), db: AsyncSession = Depends(get_db), limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    items, total = await DogCreationRepository(db).list(user_id=user.id, status=None, pincode=None, area=None, limit=limit, offset=offset)
    return {"items": [DogCreationOut.model_validate(x) for x in items], "total": total, "limit": limit, "offset": offset}


@router.post("/{request_id}/images", response_model=DogCreationOut)
async def upload_image(request_id: int, image_type: str = Query("dog_photo", pattern="^(dog_photo|collar_evidence)$"), file: UploadFile = File(...), user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    row = await DogCreationRepository(db).get(request_id)
    if row is None: raise HTTPException(404, "Dog creation request not found")
    if user.role != UserRole.ADMIN and row.submitted_by != user.id: raise HTTPException(403, "You cannot upload to this request")
    if row.status.value != "pending": raise HTTPException(409, "Images cannot be changed after review")
    ext = Path(file.filename or "").suffix.lower()
    if ext not in EXTENSIONS or file.content_type not in MIME_TYPES: raise HTTPException(400, "Upload a JPG, PNG, or WebP image")
    content = await file.read(MAX_BYTES + 1)
    if not content or len(content) > MAX_BYTES: raise HTTPException(400, "Images must be between 1 byte and 5 MB")
    signatures = {".jpg": content.startswith(b"\xff\xd8\xff"), ".jpeg": content.startswith(b"\xff\xd8\xff"), ".png": content.startswith(b"\x89PNG\r\n\x1a\n"), ".webp": len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP"}
    if not signatures.get(ext, False): raise HTTPException(400, "Image content does not match its file type")
    folder = UPLOAD_ROOT / ("collar_evidence" if image_type == "collar_evidence" else "")
    folder.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{ext}"
    path = folder / filename
    key = f"dog_creation/{'collar_evidence/' if image_type == 'collar_evidence' else ''}{filename}"
    try:
        path.write_bytes(content)
        db.add(DogCreationRequestImage(request_id=request_id, storage_key=key, image_url=f"/uploads/{key}", image_type=DogCreationImageType(image_type), uploaded_by=user.id))
        await db.commit()
    except Exception:
        await db.rollback()
        path.unlink(missing_ok=True)
        raise
    return await DogCreationRepository(db).get(request_id)


@router.delete("/{request_id}/images/{image_id}", status_code=204)
async def delete_image(request_id: int, image_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    row = await DogCreationRepository(db).get(request_id)
    if row is None: raise HTTPException(404, "Dog creation request not found")
    if user.role != UserRole.ADMIN and row.submitted_by != user.id: raise HTTPException(403, "You cannot edit this request")
    if row.status.value != "pending": raise HTTPException(409, "Reviewed request images are retained for audit")
    image = next((item for item in row.images if item.id == image_id), None)
    if image is None: raise HTTPException(404, "Image not found")
    key = image.storage_key
    from sqlalchemy import delete
    await db.execute(delete(DogCreationRequestImage).where(DogCreationRequestImage.id == image_id))
    await db.commit()
    from app.models import DogImage
    provisional_refs = await db.scalar(select(func.count()).select_from(DogCreationRequestImage).where(DogCreationRequestImage.storage_key == key))
    registered_refs = await db.scalar(select(func.count()).select_from(DogImage).where(DogImage.storage_key == key))
    if not provisional_refs and not registered_refs:
        path = (Path(__file__).resolve().parents[4] / "uploads" / key).resolve()
        root = (Path(__file__).resolve().parents[4] / "uploads").resolve()
        if root in path.parents: path.unlink(missing_ok=True)


@router.patch("/{request_id}/collar", response_model=DogCreationOut)
async def update_collar(request_id: int, payload: DogCreationCollarUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    admin = user.role == UserRole.ADMIN
    if not admin and user.role != UserRole.VOLUNTEER: raise HTTPException(403, "Volunteer or admin access required")
    return await service(db).set_collar(request_id, user.id, payload.status, payload.failure_reason, admin)


admin_router = APIRouter(prefix="/admin/dog-creation-requests", tags=["Admin Dog Creation"])


@admin_router.get("/statistics", dependencies=[Depends(require_roles(UserRole.ADMIN))])
async def statistics(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(func.count().label("total"), func.count().filter(DogCreationRequest.status == "pending").label("pending_review"),
        func.count().filter((DogCreationRequest.status == "pending") & (DogCreationRequest.dog_code.is_(None))).label("awaiting_code"),
        func.count().filter(DogCreationRequest.collar_status == "printed").label("tags_printed"),
        func.count().filter((DogCreationRequest.dog_code.is_not(None)) & (DogCreationRequest.collar_status == "pending")).label("awaiting_collar"),
        func.count().filter(DogCreationRequest.status == "approved").label("approved"),
        func.count().filter(DogCreationRequest.status == "rejected").label("rejected")).select_from(DogCreationRequest))
    summary = dict(result.mappings().one())
    summary["awaiting_veterinary_attention"] = await db.scalar(select(func.count(func.distinct(MedicalAssistanceRequest.dog_creation_request_id))).where(MedicalAssistanceRequest.status.in_(["pending", "approved"]), MedicalAssistanceRequest.dog_creation_request_id.is_not(None))) or 0
    return summary


@admin_router.get("", dependencies=[Depends(require_roles(UserRole.ADMIN))])
async def admin_list(db: AsyncSession = Depends(get_db), limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), status: str | None = None, pincode: str | None = None, area: str | None = None, search: str | None = Query(None, max_length=100), collar_status: str | None = None, source: str | None = Query(None, pattern="^(independent|assignment)$"), date_from: datetime | None = None, date_to: datetime | None = None):
    items, total = await DogCreationRepository(db).list(user_id=None, status=status, pincode=pincode, area=area, limit=limit, offset=offset, search=search, collar_status=collar_status, source=source, date_from=date_from, date_to=date_to)
    return {"items": [DogCreationOut.model_validate(x) for x in items], "total": total, "limit": limit, "offset": offset}


@admin_router.post("/{request_id}/reserve-code", response_model=DogCreationOut)
async def reserve_code(request_id: int, db: AsyncSession = Depends(get_db)):
    return await service(db).reserve_code(request_id)


@admin_router.patch("/{request_id}/review", response_model=DogCreationOut)
async def review(request_id: int, payload: DogCreationReview, action: str = Query(..., pattern="^(approve|reject|link)$"), dog_id: int | None = None, admin: User = Depends(require_roles(UserRole.ADMIN)), db: AsyncSession = Depends(get_db)):
    return await service(db).review(request_id, admin.id, action, payload.reason, dog_id)


@admin_router.patch("/{request_id}/collar", response_model=DogCreationOut)
async def admin_collar(request_id: int, payload: DogCreationCollarUpdate, admin: User = Depends(require_roles(UserRole.ADMIN)), db: AsyncSession = Depends(get_db)):
    return await service(db).set_collar(request_id, admin.id, payload.status, payload.failure_reason, True)


for route in admin_router.routes:
    route.dependencies = [*route.dependencies, Depends(require_roles(UserRole.ADMIN))]
