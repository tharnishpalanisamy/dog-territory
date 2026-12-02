from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.dog import Dog
    from app.models.user import User


class DogVaccination(Base):
    __tablename__ = "dog_vaccinations"
    __table_args__ = (Index("ix_dog_vaccinations_origin_assignment", "origin_assignment_id"),)

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    dog_id: Mapped[int] = mapped_column(
        ForeignKey("dogs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    veterinarian_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    legacy_veterinary_record_id: Mapped[int | None] = mapped_column(
        ForeignKey("veterinary_records.id", ondelete="SET NULL"), nullable=True, unique=True
    )

    origin_assignment_id: Mapped[int | None] = mapped_column(
        ForeignKey("medical_assignments.id", ondelete="SET NULL"), nullable=True
    )

    vaccine_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    dosage: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    administered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    next_due_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    dog: Mapped["Dog"] = relationship(back_populates="vaccinations")

    veterinarian: Mapped["User"] = relationship()
