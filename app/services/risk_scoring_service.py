from datetime import date
from typing import List, Dict, Any


RISK_WEIGHTS = {
    "age_above_65": 20,
    "age_above_80": 35,
    "chronic_condition_count": 10,  # per condition, max 30
    "multiple_allergies": 10,
    "current_admission": 15,
    "high_risk_conditions": 25,
}

HIGH_RISK_CONDITIONS = {
    "heart failure", "copd", "chronic kidney disease", "diabetes", "hypertension",
    "cancer", "stroke", "dementia", "liver cirrhosis", "sepsis", "pneumonia",
    "coronary artery disease", "atrial fibrillation", "pulmonary hypertension"
}


def calculate_patient_risk(patient_data: dict) -> dict:
    score = 0.0
    factors = []

    # Age scoring
    dob = patient_data.get("date_of_birth")
    if dob:
        if isinstance(dob, str):
            from datetime import datetime
            dob = datetime.strptime(dob, "%Y-%m-%d").date()
        age = (date.today() - dob).days // 365
        if age >= 80:
            score += RISK_WEIGHTS["age_above_80"]
            factors.append({"factor": "Age >= 80", "weight": RISK_WEIGHTS["age_above_80"], "value": age, "contribution": RISK_WEIGHTS["age_above_80"]})
        elif age >= 65:
            score += RISK_WEIGHTS["age_above_65"]
            factors.append({"factor": "Age >= 65", "weight": RISK_WEIGHTS["age_above_65"], "value": age, "contribution": RISK_WEIGHTS["age_above_65"]})

    # Chronic conditions
    conditions = [c.lower() for c in patient_data.get("chronic_conditions", [])]
    condition_count = len(conditions)
    condition_contribution = min(condition_count * RISK_WEIGHTS["chronic_condition_count"], 30)
    if condition_count > 0:
        score += condition_contribution
        factors.append({"factor": "Chronic conditions", "weight": 10, "value": condition_count, "contribution": condition_contribution})

    # High-risk specific conditions
    matched_high_risk = [c for c in conditions if c in HIGH_RISK_CONDITIONS]
    if matched_high_risk:
        score += RISK_WEIGHTS["high_risk_conditions"]
        factors.append({"factor": "High-risk diagnoses", "weight": RISK_WEIGHTS["high_risk_conditions"], "value": matched_high_risk, "contribution": RISK_WEIGHTS["high_risk_conditions"]})

    # Multiple allergies
    allergies = patient_data.get("allergies", [])
    if len(allergies) >= 3:
        score += RISK_WEIGHTS["multiple_allergies"]
        factors.append({"factor": "Multiple allergies (>=3)", "weight": RISK_WEIGHTS["multiple_allergies"], "value": len(allergies), "contribution": RISK_WEIGHTS["multiple_allergies"]})

    # Current admission
    if patient_data.get("admission_date") and not patient_data.get("discharge_date"):
        score += RISK_WEIGHTS["current_admission"]
        factors.append({"factor": "Currently admitted", "weight": RISK_WEIGHTS["current_admission"], "value": True, "contribution": RISK_WEIGHTS["current_admission"]})

    # Cap at 100
    score = min(score, 100.0)

    if score >= 80:
        risk_level = "CRITICAL"
        recommendations = ["Immediate clinical review required", "Consider ICU escalation", "Activate rapid response team"]
    elif score >= 60:
        risk_level = "HIGH"
        recommendations = ["Physician review within 2 hours", "Increase monitoring frequency", "Review medication regimen"]
    elif score >= 35:
        risk_level = "MEDIUM"
        recommendations = ["Standard monitoring protocol", "Schedule follow-up within 24 hours", "Review care plan"]
    else:
        risk_level = "LOW"
        recommendations = ["Routine monitoring", "Standard discharge planning if applicable"]

    return {
        "patient_id": patient_data.get("id", ""),
        "risk_score": round(score, 2),
        "risk_level": risk_level,
        "contributing_factors": factors,
        "recommendations": recommendations,
    }


def batch_risk_stratification(patients_data: List[dict]) -> List[dict]:
    results = []
    for patient in patients_data:
        result = calculate_patient_risk(patient)
        results.append(result)
    return sorted(results, key=lambda x: x["risk_score"], reverse=True)
