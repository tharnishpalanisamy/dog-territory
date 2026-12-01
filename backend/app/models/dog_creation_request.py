from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String, Text, func, inspect
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core import CollarStatus, DogCreationStatus, DogMedicalCondition
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.dog import Dog
    from app.models.dog_creation_request_image import DogCreationRequestImage
    from app.models.medical_assistance_request import MedicalAssistanceRequest
    from app.models.user import User
    from app.models.work_assignments import WorkAssignment


class DogCreationRequest(Base):
    __tablename__ = "dog_creation_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    dog_code: Mapped[str | None] = mapped_column(String(20), unique=True, index=True)
    dog_number: Mapped[int | None] = mapped_column(Integer)
    estimated_age: Mapped[int | None] = mapped_column(Integer)
    color: Mapped[str | None] = mapped_column(String(50))
    description: Mapped[str | None] = mapped_column(String(255))
    state: Mapped[str] = mapped_column(String(50), nullable=False)
    district: Mapped[str] = mapped_column(String(50), nullable=False)
    area_name: Mapped[str] = mapped_column(String(100), nullable=False)
    pincode: Mapped[str] = mapped_column(String(6), nullable=False, index=True)
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7))
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7))
    medical_condition: Mapped[DogMedicalCondition] = mapped_column(
        Enum(DogMedicalCondition, name="dog_medical_condition_enum", values_callable=lambda e: [x.value for x in e]),
        nullable=False, default=DogMedicalCondition.UNKNOWN,
    )
    medical_notes: Mapped[str | None] = mapped_column(Text)
    collar_status: Mapped[CollarStatus] = mapped_column(
        Enum(CollarStatus, name="collar_status_enum", values_callable=lambda e: [x.value for x in e]),
        nullable=False, default=CollarStatus.PENDING,
    )
    collar_attached_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    collar_failure_reason: Mapped[str | None] = mapped_column(Text)
    status: Mapped[DogCreationStatus] = mapped_column(
        Enum(DogCreationStatus, name="dog_creation_status_enum", values_callable=lambda e: [x.value for x in e]),
        nullable=False, default=DogCreationStatus.PENDING, index=True,
    )
    submitted_by: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    reviewed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    dog_id: Mapped[int | None] = mapped_column(ForeignKey("dogs.id", ondelete="SET NULL"), index=True)
    work_assignment_id: Mapped[int | None] = mapped_column(ForeignKey("work_assignments.id", ondelete="SET NULL"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    images: Mapped[list["DogCreationRequestImage"]] = relationship(back_populates="request", cascade="all, delete-orphan")
    medical_assistance_requests: Mapped[list["MedicalAssistanceRequest"]] = relationship(back_populates="dog_creation_request")
    submitter: Mapped["User"] = relationship(foreign_keys=[submitted_by])
    reviewer: Mapped["User | None"] = relationship(foreign_keys=[reviewed_by])
    dog: Mapped["Dog | None"] = relationship()
    work_assignment: Mapped["WorkAssignment | None"] = relationship()

    @property
    def medical_assistance_status(self) -> str | None:
        if not self.medical_assistance_requests:
            return None
        statuses = {request.status.value for request in self.medical_assistance_requests}
        if "pending" in statuses:
            return "awaiting veterinary attention"
        return ", ".join(sorted(statuses))

    @property
    def submitter_name(self) -> str | None:
        if "submitter" in inspect(self).unloaded:
            return None
        return self.submitter.username if self.submitter else None
