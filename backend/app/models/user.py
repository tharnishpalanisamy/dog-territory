from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core import UserRole
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.medical_assignment import MedicalAssignment
    from app.models.password_reset import PasswordReset
    from app.models.veterinarian import Veterinarian
    from app.models.volunteer import Volunteer


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)

    username: Mapped[str] = mapped_column(String(100), nullable=False)

    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    phone_number: Mapped[str | None] = mapped_column(String(20), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")

    role: Mapped[UserRole] = mapped_column(
        SQLAlchemyEnum(
            UserRole,
            name="userrole",
            values_callable=lambda enum_cls: [role.value for role in enum_cls],
        ),
        nullable=False,
        default=UserRole.USER,
    )

    # Location information (collected after registration)

    state: Mapped[str | None] = mapped_column(String(100), nullable=True)

    district: Mapped[str | None] = mapped_column(String(100), nullable=True)

    area_name: Mapped[str | None] = mapped_column(String(150), nullable=True)

    pincode: Mapped[str | None] = mapped_column(String(6), nullable=True, index=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relationships

    veterinarian_profile: Mapped["Veterinarian | None"] = relationship(
        back_populates="user",
        foreign_keys="Veterinarian.user_id",
        uselist=False,
    )

    volunteer_profile: Mapped["Volunteer | None"] = relationship(
        back_populates="user",
        foreign_keys="Volunteer.user_id",
        uselist=False,
    )

    volunteer_medical_assignments: Mapped[list["MedicalAssignment"]] = relationship(
        back_populates="volunteer",
        foreign_keys="MedicalAssignment.volunteer_id",
    )

    created_medical_assignments: Mapped[list["MedicalAssignment"]] = relationship(
        back_populates="creator",
        foreign_keys="MedicalAssignment.created_by",
    )

    password_resets: Mapped[list["PasswordReset"]] = relationship(back_populates="user")
