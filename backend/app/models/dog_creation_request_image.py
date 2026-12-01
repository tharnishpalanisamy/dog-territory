from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy import (
    Enum as SQLEnum,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.dog_creation_request import DogCreationRequest


class DogCreationImageType(str, Enum):
    DOG_PHOTO = "dog_photo"
    COLLAR_EVIDENCE = "collar_evidence"


class DogCreationRequestImage(Base):
    __tablename__ = "dog_creation_request_images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    request_id: Mapped[int] = mapped_column(
        ForeignKey("dog_creation_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    storage_key: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        unique=True,
    )

    image_url: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    image_type: Mapped[DogCreationImageType] = mapped_column(
        SQLEnum(
            DogCreationImageType,
            name="dog_creation_image_type",
            values_callable=lambda cls: [item.value for item in cls],
        ),
        nullable=False,
        default=DogCreationImageType.DOG_PHOTO,
    )

    uploaded_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    request: Mapped["DogCreationRequest"] = relationship(
        back_populates="images",
    )
