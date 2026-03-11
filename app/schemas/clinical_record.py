from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class ClinicalRecordCreate(BaseModel):
    patient_id: str
    record_type: str
    raw_text: str
    recorded_by: str


class ClinicalRecordResponse(BaseModel):
    id: str
    patient_id: str
    record_type: str
    raw_text: str
    ai_summary: Optional[str]
    icd10_codes: List[str]
    risk_score: Optional[float]
    risk_level: Optional[str]
    recorded_by: str
    recorded_at: datetime

    model_config = {"from_attributes": True}
