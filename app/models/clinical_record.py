import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, JSON, Text, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class ClinicalRecord(Base):
    __tablename__ = "clinical_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patients.id"), nullable=False)
    record_type: Mapped[str] = mapped_column(String(50), nullable=False)  # ADMISSION/DISCHARGE/PROGRESS_NOTE/LAB_RESULT/IMAGING
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    ai_summary: Mapped[str] = mapped_column(Text, nullable=True)
    icd10_codes: Mapped[dict] = mapped_column(JSON, default=list)
    risk_score: Mapped[float] = mapped_column(Float, nullable=True)
    risk_level: Mapped[str] = mapped_column(String(20), nullable=True)  # LOW/MEDIUM/HIGH/CRITICAL
    recorded_by: Mapped[str] = mapped_column(String(100), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
