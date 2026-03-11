import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.database import get_db
from app.models.medication import Medication
from app.models.patient import Patient
from app.services.medication_service import check_interactions, get_contraindications
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/medications", tags=["Medications"])


class InteractionCheckRequest(BaseModel):
    medications: List[str]
    patient_id: str = None


@router.post("/check-interactions")
async def check_drug_interactions(
    request: InteractionCheckRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    interactions = check_interactions(request.medications)
    contraindications = []

    if request.patient_id:
        result = await db.execute(select(Patient).where(Patient.id == request.patient_id))
        patient = result.scalar_one_or_none()
        if patient:
            conditions = patient.chronic_conditions or []
            for med in request.medications:
                contraindications.extend(get_contraindications(med, conditions))

    return {
        "medications_checked": request.medications,
        "interactions_found": len(interactions),
        "interactions": interactions,
        "contraindications_found": len(contraindications),
        "contraindications": contraindications,
        "safe": len(interactions) == 0 and len(contraindications) == 0,
    }


@router.get("/patient/{patient_id}", response_model=List[dict])
async def get_patient_medications(
    patient_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(
        select(Medication)
        .where(Medication.patient_id == patient_id, Medication.is_active == True)
    )
    meds = result.scalars().all()
    return [
        {
            "id": m.id,
            "drug_name": m.drug_name,
            "dosage": m.dosage,
            "frequency": m.frequency,
            "start_date": str(m.start_date),
            "prescribing_physician": m.prescribing_physician,
        }
        for m in meds
    ]
