from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr


class PatientCreate(BaseModel):
    mrn: str
    first_name: str
    last_name: str
    date_of_birth: date
    gender: str
    blood_type: Optional[str] = None
    allergies: List[str] = []
    chronic_conditions: List[str] = []
    insurance_provider: Optional[str] = None
    admission_date: Optional[date] = None


class PatientResponse(BaseModel):
    id: str
    mrn: str
    first_name: str
    last_name: str
    date_of_birth: date
    gender: str
    blood_type: Optional[str]
    allergies: List[str]
    chronic_conditions: List[str]
    insurance_provider: Optional[str]
    admission_date: Optional[date]
    discharge_date: Optional[date]
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    allergies: Optional[List[str]] = None
    chronic_conditions: Optional[List[str]] = None
    insurance_provider: Optional[str] = None
    discharge_date: Optional[date] = None
