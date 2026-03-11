import pytest
from app.services.medication_service import check_interactions, get_contraindications


def test_warfarin_aspirin_interaction_detected():
    interactions = check_interactions(["Warfarin 5mg", "Aspirin 81mg"])
    assert len(interactions) > 0
    assert any(i["severity"] == "HIGH" for i in interactions)


def test_no_interaction_for_safe_combination():
    interactions = check_interactions(["Lisinopril 10mg", "Atorvastatin 20mg"])
    assert len(interactions) == 0


def test_contraindication_metformin_ckd():
    warnings = get_contraindications("Metformin 500mg", ["chronic kidney disease", "hypertension"])
    assert len(warnings) > 0
    assert any("kidney" in w["contraindicated_condition"] for w in warnings)


def test_no_contraindication_for_unrelated():
    warnings = get_contraindications("Metformin 500mg", ["anxiety", "insomnia"])
    assert len(warnings) == 0


def test_interaction_returns_recommendation():
    interactions = check_interactions(["warfarin", "ibuprofen"])
    assert len(interactions) > 0
    assert "recommendation" in interactions[0]
