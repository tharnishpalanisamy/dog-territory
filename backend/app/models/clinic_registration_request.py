from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy import (
    Enum as SQLEnum,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import ClinicRequestStatus
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.clinic import Clinic
    from app.models.user import User


class ClinicRegistrationRequest(Base):
    __tablename__ = "clinic_registration_requests"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    # Clinic information - matches existing Clinic model
    clinic_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    address: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    state: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    pincode: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        index=True,
    )

    phone: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # Contact person
    contact_person_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    contact_person_designation: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    contact_person_phone: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # Additional information
    registration_number: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Requester
    submitted_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    submitted_role: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    # Admin review
    status: Mapped[ClinicRequestStatus] = mapped_column(
        SQLEnum(
            ClinicRequestStatus,
            name="clinic_request_status",
            values_callable=lambda cls: [item.value for item in cls],
        ),
        nullable=False,
        default=ClinicRequestStatus.PENDING,
        index=True,
    )

    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    rejection_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Official clinic created after approval
    clinic_id: Mapped[int | None] = mapped_column(
        ForeignKey("clinics.id", ondelete="RESTRICT"),
        nullable=True,
        unique=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relationships
    requester: Mapped["User | None"] = relationship(
        foreign_keys=[submitted_by],
    )

    reviewer: Mapped["User | None"] = relationship(
        foreign_keys=[reviewed_by],
    )

    clinic: Mapped["Clinic | None"] = relationship()
