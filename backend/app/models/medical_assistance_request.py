from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, Index, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core import MedicalIssueType, MedicalRequestStatus, MedicalSeverity
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.dog import Dog
    from app.models.dog_creation_request import DogCreationRequest
    from app.models.medical_assignment import MedicalAssignment
    from app.models.user import User
    from app.models.work_assignments import WorkAssignment


class MedicalAssistanceRequest(Base):
    __tablename__ = "medical_assistance_requests"
    __table_args__ = (
        Index(
            "uq_medical_request_pending_assignment",
            "work_assignment_id",
            unique=True,
            postgresql_where="status = 'pending'",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    dog_id: Mapped[int | None] = mapped_column(
        ForeignKey("dogs.id", ondelete="SET NULL"), index=True
    )
    work_assignment_id: Mapped[int | None] = mapped_column(
        ForeignKey("work_assignments.id", ondelete="CASCADE"), index=True
    )
    dog_creation_request_id: Mapped[int | None] = mapped_column(
        ForeignKey("dog_creation_requests.id", ondelete="SET NULL"), nullable=True, index=True
    )
    requested_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    issue_type: Mapped[MedicalIssueType] = mapped_column(
        Enum(
            MedicalIssueType,
            name="medical_issue_type_enum",
            values_callable=lambda e: [x.value for x in e],
        ),
        nullable=False,
    )
    severity: Mapped[MedicalSeverity] = mapped_column(
        Enum(
            MedicalSeverity,
            name="medical_severity_enum",
            values_callable=lambda e: [x.value for x in e],
        ),
        nullable=False,
        index=True,
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    image_references: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    additional_notes: Mapped[str | None] = mapped_column(Text)
    status: Mapped[MedicalRequestStatus] = mapped_column(
        Enum(
            MedicalRequestStatus,
            name="medical_request_status_enum",
            values_callable=lambda e: [x.value for x in e],
        ),
        nullable=False,
        default=MedicalRequestStatus.PENDING,
        index=True,
    )
    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    review_notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    dog: Mapped["Dog | None"] = relationship()
    dog_creation_request: Mapped["DogCreationRequest | None"] = relationship(back_populates="medical_assistance_requests")
    work_assignment: Mapped["WorkAssignment | None"] = relationship(
        back_populates="medical_requests"
    )
    requester: Mapped["User"] = relationship(foreign_keys=[requested_by])
    reviewer: Mapped["User | None"] = relationship(foreign_keys=[reviewed_by])
    medical_assignment: Mapped["MedicalAssignment | None"] = relationship(
        back_populates="request", uselist=False
    )
