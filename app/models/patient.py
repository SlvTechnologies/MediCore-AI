import uuid
from datetime import date, datetime
from sqlalchemy import String, Boolean, Date, DateTime, JSON, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    mrn: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    gender: Mapped[str] = mapped_column(String(20), nullable=False)
    blood_type: Mapped[str] = mapped_column(String(5), nullable=True)
    allergies: Mapped[dict] = mapped_column(JSON, default=list)
    chronic_conditions: Mapped[dict] = mapped_column(JSON, default=list)
    insurance_provider: Mapped[str] = mapped_column(String(200), nullable=True)
    admission_date: Mapped[date] = mapped_column(Date, nullable=True)
    discharge_date: Mapped[date] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
