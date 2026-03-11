import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.clinical_record import ClinicalRecord
from app.schemas.clinical_record import ClinicalRecordCreate, ClinicalRecordResponse
from app.services.clinical_ai_service import summarize_clinical_note, extract_icd10_codes
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/clinical", tags=["Clinical Records"])


@router.post("/records", response_model=ClinicalRecordResponse, status_code=201)
async def create_clinical_record(
    record_data: ClinicalRecordCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    # Run AI summarization
    ai_result = summarize_clinical_note(record_data.raw_text, record_data.record_type)
    icd10_codes = [c["code"] for c in ai_result.get("icd10_codes", [])]

    record = ClinicalRecord(
        id=str(uuid.uuid4()),
        patient_id=record_data.patient_id,
        record_type=record_data.record_type,
        raw_text=record_data.raw_text,
        ai_summary=ai_result.get("summary", ""),
        icd10_codes=icd10_codes,
        recorded_by=record_data.recorded_by,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


@router.get("/records/{patient_id}", response_model=List[ClinicalRecordResponse])
async def get_patient_records(
    patient_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(ClinicalRecord)
        .where(ClinicalRecord.patient_id == patient_id)
        .order_by(ClinicalRecord.recorded_at.desc())
    )
    return result.scalars().all()
