from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.database.base import Base


class DogCreationVaccinationArchive(Base):
    __tablename__ = "dog_creation_vaccination_archive"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    veterinary_record_id: Mapped[int] = mapped_column(ForeignKey("veterinary_records.id", ondelete="CASCADE"), nullable=False, unique=True)
    dog_creation_request_id: Mapped[int | None] = mapped_column(ForeignKey("dog_creation_requests.id", ondelete="SET NULL"), nullable=True, index=True)
    veterinarian_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    vaccination_id: Mapped[int | None] = mapped_column(ForeignKey("dog_vaccinations.id", ondelete="SET NULL"), nullable=True)
    was_administered: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    vaccine_name: Mapped[str] = mapped_column(String(150), nullable=False)
    administered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    next_due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
