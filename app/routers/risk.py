from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.patient import Patient
from app.services.risk_scoring_service import calculate_patient_risk, batch_risk_stratification
from app.services.clinical_ai_service import generate_risk_narrative
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/risk", tags=["Risk Assessment"])


@router.post("/assess/{patient_id}")
async def assess_patient_risk(
    patient_id: str,
    include_narrative: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    patient_dict = {
        "id": patient.id,
        "date_of_birth": patient.date_of_birth,
        "chronic_conditions": patient.chronic_conditions or [],
        "allergies": patient.allergies or [],
        "admission_date": patient.admission_date,
        "discharge_date": patient.discharge_date,
        "first_name": patient.first_name,
        "last_name": patient.last_name,
    }

    risk_result = calculate_patient_risk(patient_dict)

    if include_narrative:
        risk_result["narrative"] = generate_risk_narrative(patient_dict, risk_result)

    return risk_result


@router.get("/stratify")
async def stratify_all_patients(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(select(Patient).where(Patient.is_active == True))
    patients = result.scalars().all()

    patients_data = [
        {
            "id": p.id,
            "date_of_birth": p.date_of_birth,
            "chronic_conditions": p.chronic_conditions or [],
            "allergies": p.allergies or [],
            "admission_date": p.admission_date,
            "discharge_date": p.discharge_date,
            "first_name": p.first_name,
            "last_name": p.last_name,
        }
        for p in patients
    ]

    stratified = batch_risk_stratification(patients_data)
    return {
        "total_patients": len(stratified),
        "critical": len([p for p in stratified if p["risk_level"] == "CRITICAL"]),
        "high": len([p for p in stratified if p["risk_level"] == "HIGH"]),
        "medium": len([p for p in stratified if p["risk_level"] == "MEDIUM"]),
        "low": len([p for p in stratified if p["risk_level"] == "LOW"]),
        "patients": stratified,
    }
