from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class DogVaccinationAudit(Base):
    __tablename__ = "dog_vaccination_audits"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vaccination_id: Mapped[int] = mapped_column(ForeignKey("dog_vaccinations.id", ondelete="RESTRICT"), nullable=False, index=True)
    changed_by: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    previous_values: Mapped[dict] = mapped_column(JSON, nullable=False)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
