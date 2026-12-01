from collections.abc import Sequence
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy import text

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import DogVaccinationStatus
from app.exceptions import DogNotFoundException
from app.models import Dog, DogCreationRequest, DogImage, User
from app.repositories.protocols import DogRepositoryProtocol
from app.schemas import DogCreate, DogFilterParams, DogUpdate

DOG_PHOTO_UPLOAD_DIR = Path("uploads/dog_photos")


class DogService:
    def __init__(self, db: AsyncSession, repository: DogRepositoryProtocol) -> None:
        self.db = db
        self.repository = repository

    async def create_dog(
        self,
        dog_data: DogCreate,
        current_user: User,
        images: list[UploadFile] | None = None,
    ) -> Dog:
        if hasattr(self.db, "execute"):
            await self.db.execute(
                text("SELECT pg_advisory_xact_lock(hashtext(:pin))"),
                {"pin": dog_data.pin_code},
            )
        # 1. Get the highest assigned dog number for this pin code
        max_number = await self.repository.get_max_count(dog_data.pin_code)
        if hasattr(self.db, "scalar"):
            reserved_number = await self.db.scalar(
                select(func.max(DogCreationRequest.dog_number)).where(
                    DogCreationRequest.pincode == dog_data.pin_code
                )
            )
            max_number = max(max_number or 0, reserved_number or 0)

        # 2. Generate the next dog number
        dog_number = (max_number or 0) + 1

        # 3. Generate the dog code
        dog_code = f"{dog_data.pin_code}-{dog_number}"

        # 4. Create the SQLAlchemy model instance
        dog = Dog(
            dog_code=dog_code,
            dog_number=dog_number,
            state=dog_data.state,
            district=dog_data.district,
            area_name=dog_data.area_name,
            pincode=dog_data.pin_code,
            estimated_age=dog_data.estimated_age,
            color=dog_data.color,
            description=dog_data.description,
            is_sterilized=dog_data.is_sterilized,
            latitude=dog_data.latitude,
            longitude=dog_data.longitude,
            vaccination_status=dog_data.vaccination_status,
            vaccination_date=dog_data.vaccination_date,
            next_booster_due_date=dog_data.booster_dose_date,
            created_by=current_user.id,
            images=[],
        )

        # 5. Persist and commit
        saved_paths: list[Path] = []
        photo_dir = DOG_PHOTO_UPLOAD_DIR
        try:
            if len(images or []) > 10:
                raise HTTPException(400, "A maximum of 10 dog photos is allowed")
            result = await self.repository.create(dog)
            for index, image in enumerate(images or []):
                extension = Path(image.filename or "").suffix.lower()
                mime = image.content_type
                if extension not in {".jpg", ".jpeg", ".png", ".webp"} or mime not in {
                    "image/jpeg", "image/png", "image/webp"
                }:
                    raise HTTPException(400, "Upload JPG, PNG, or WebP dog photos")
                content = await image.read(5 * 1024 * 1024 + 1)
                if not content or len(content) > 5 * 1024 * 1024:
                    raise HTTPException(400, "Each dog photo must be 5 MB or smaller")
                signatures = {
                    ".jpg": content.startswith(b"\xff\xd8\xff"),
                    ".jpeg": content.startswith(b"\xff\xd8\xff"),
                    ".png": content.startswith(b"\x89PNG\r\n\x1a\n"),
                    ".webp": len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP",
                }
                if not signatures.get(extension, False):
                    raise HTTPException(400, "Image content does not match its file type")
                photo_dir.mkdir(parents=True, exist_ok=True)
                filename = f"{uuid4().hex}{extension}"
                path = photo_dir / filename
                path.write_bytes(content)
                saved_paths.append(path)
                self.db.add(
                    DogImage(
                        dog_id=result.id,
                        storage_key=f"dog_photos/{filename}",
                        image_url=f"/uploads/dog_photos/{filename}",
                        is_primary=index == 0,
                        uploaded_by=current_user.id,
                    )
                )
            await self.db.commit()
            if images:
                return await self.repository.get_by_id(result.id)
            return result
        except Exception:
            await self.db.rollback()
            for path in saved_paths:
                path.unlink(missing_ok=True)
            raise

    async def get_all_dogs(
        self, filters: DogFilterParams, limit: int, offset: int
    ) -> Sequence[Dog]:
        result = await self.repository.get_all(filters, limit, offset)
        return result

    async def get_dog_by_id(self, id) -> Dog:

        dog = await self.repository.get_by_id(id)

        if dog is None:
            raise DogNotFoundException(f"Dog with ID {id} not found")
        return dog

    async def get_dog_by_dog_code(self, dog_code: str):
        dog = await self.repository.get_by_dog_code(dog_code)

        if dog is None:
            raise DogNotFoundException(f"Dog with code {dog_code} not found")
        return dog

    async def update_dog_by_id(self, dog_id: int, dog_data: DogUpdate) -> Dog:
        dog = await self.repository.get_by_id(dog_id)
        if dog is None:
            raise DogNotFoundException(f"Dog with ID {dog_id} not found")

        fields = dog_data.model_dump(exclude_unset=True)
        if fields.get("vaccination_status") in {
            DogVaccinationStatus.UNKNOWN,
            DogVaccinationStatus.NOT_VACCINATED,
        }:
            fields.setdefault("vaccination_date", None)
            fields.setdefault("next_booster_due_date", None)
        updated_dog = await self.repository.update_by_id(dog, fields)
        await self.db.commit()
        return updated_dog

    async def update_dog_by_dog_code(self, dog_code: str, dog_data: DogUpdate) -> Dog:
        dog = await self.repository.get_by_dog_code(dog_code)
        if dog is None:
            raise DogNotFoundException(f"Dog with code {dog_code} not found")

        fields = dog_data.model_dump(exclude_unset=True)
        if fields.get("vaccination_status") in {
            DogVaccinationStatus.UNKNOWN,
            DogVaccinationStatus.NOT_VACCINATED,
        }:
            fields.setdefault("vaccination_date", None)
            fields.setdefault("next_booster_due_date", None)
        updated_dog = await self.repository.update_by_dog_code(dog, fields)
        await self.db.commit()
        return updated_dog

    async def delete_dog_by_dog_code(self, dog_code: str) -> None:
        return await self.repository.delete_dog_code(dog_code)

    async def delete_dog_by_id(self, dog_id: int) -> None:
        return await self.repository.delete_by_id(dog_id)
