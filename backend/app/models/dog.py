from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
    inspect,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core import DogVaccinationStatus
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.dog_image import DogImage
    from app.models.dog_vaccination import DogVaccination
    from app.models.medical_assignment import MedicalAssignment
    from app.models.work_assignments import WorkAssignment


class Dog(Base):
    __tablename__ = "dogs"

    __table_args__ = (
        UniqueConstraint(
            "pincode",
            "dog_number",
            name="uq_dogs_pin_code_dog_number",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    dog_code: Mapped[str] = mapped_column(
        String(20), nullable=False, index=True, unique=True
    )

    dog_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)

    estimated_age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    color: Mapped[str | None] = mapped_column(String(50), nullable=True)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)

    is_sterilized: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active")

    state: Mapped[str] = mapped_column(String(50), nullable=False)
    district: Mapped[str] = mapped_column(String(50), nullable=False)
    area_name: Mapped[str] = mapped_column(String(100), nullable=False)
    pincode: Mapped[str] = mapped_column(String(6), nullable=False, index=True)

    latitude: Mapped[Decimal] = mapped_column(Numeric(10, 7), nullable=False)
    longitude: Mapped[Decimal] = mapped_column(Numeric(10, 7), nullable=False)

    vaccination_status: Mapped[DogVaccinationStatus] = mapped_column(
        Enum(
            DogVaccinationStatus,
            name="dog_vaccination_status_enum",
            values_callable=lambda values: [item.value for item in values],
        ),
        nullable=False,
    )

    vaccination_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    next_booster_due_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    work_assignments: Mapped[list["WorkAssignment"]] = relationship(
        back_populates="dog"
    )

    medical_assignments: Mapped[list["MedicalAssignment"]] = relationship(
        back_populates="dog"
    )

    images: Mapped[list["DogImage"]] = relationship(
        back_populates="dog",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    vaccinations: Mapped[list["DogVaccination"]] = relationship(
        back_populates="dog", cascade="all, delete-orphan", passive_deletes=True
    )

    @property
    def image_url(self) -> str | None:
        if "images" in inspect(self).unloaded:
            return None
        primary = next((image for image in self.images if image.is_primary), None)
        selected = primary or (self.images[0] if self.images else None)
        return selected.image_url if selected else None
