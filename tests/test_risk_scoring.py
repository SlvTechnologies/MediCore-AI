from datetime import date, timedelta
import pytest
from app.services.risk_scoring_service import calculate_patient_risk, batch_risk_stratification


def make_patient(age_years=40, conditions=None, allergies=None, admitted=False):
    dob = date.today() - timedelta(days=age_years * 365)
    return {
        "id": "test-123",
        "first_name": "Test",
        "last_name": "Patient",
        "date_of_birth": dob,
        "chronic_conditions": conditions or [],
        "allergies": allergies or [],
        "admission_date": date.today() if admitted else None,
        "discharge_date": None,
    }


def test_young_healthy_patient_is_low_risk():
    patient = make_patient(age_years=30, conditions=[], allergies=[])
    result = calculate_patient_risk(patient)
    assert result["risk_level"] == "LOW"
    assert result["risk_score"] < 35


def test_elderly_patient_with_conditions_is_high_risk():
    patient = make_patient(
        age_years=75,
        conditions=["heart failure", "diabetes", "hypertension"],
        allergies=["penicillin", "aspirin", "sulfa"],
        admitted=True,
    )
    result = calculate_patient_risk(patient)
    assert result["risk_level"] in ("HIGH", "CRITICAL")
    assert result["risk_score"] >= 60


def test_patient_over_80_gets_higher_age_score():
    patient_75 = make_patient(age_years=75)
    patient_82 = make_patient(age_years=82)
    result_75 = calculate_patient_risk(patient_75)
    result_82 = calculate_patient_risk(patient_82)
    assert result_82["risk_score"] > result_75["risk_score"]


def test_multiple_allergies_add_to_score():
    patient_no_allergy = make_patient(age_years=50, allergies=[])
    patient_with_allergies = make_patient(age_years=50, allergies=["penicillin", "aspirin", "sulfa", "latex"])
    r1 = calculate_patient_risk(patient_no_allergy)
    r2 = calculate_patient_risk(patient_with_allergies)
    assert r2["risk_score"] > r1["risk_score"]


def test_score_capped_at_100():
    patient = make_patient(
        age_years=90,
        conditions=["heart failure", "diabetes", "cancer", "copd", "stroke", "sepsis", "dementia"],
        allergies=["penicillin", "aspirin", "sulfa"],
        admitted=True,
    )
    result = calculate_patient_risk(patient)
    assert result["risk_score"] <= 100.0


def test_batch_stratification_sorted_by_score():
    patients = [
        make_patient(age_years=30),
        make_patient(age_years=80, conditions=["heart failure", "cancer"]),
        make_patient(age_years=60, conditions=["diabetes"]),
    ]
    results = batch_risk_stratification(patients)
    scores = [r["risk_score"] for r in results]
    assert scores == sorted(scores, reverse=True)
