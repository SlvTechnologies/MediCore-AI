import json
import re
from typing import List, Optional
import anthropic
from app.core.config import settings

# Common ICD-10 code mappings for demo purposes
ICD10_PATTERNS = {
    r"heart failure|cardiac failure": ("I50.9", "Heart failure, unspecified"),
    r"hypertension|high blood pressure": ("I10", "Essential hypertension"),
    r"diabetes type 2|t2dm|type 2 diabetes": ("E11.9", "Type 2 diabetes mellitus without complications"),
    r"diabetes type 1|t1dm|type 1 diabetes": ("E10.9", "Type 1 diabetes mellitus without complications"),
    r"pneumonia": ("J18.9", "Pneumonia, unspecified organism"),
    r"copd|chronic obstructive": ("J44.1", "COPD with acute exacerbation"),
    r"atrial fibrillation|afib|a-fib": ("I48.91", "Unspecified atrial fibrillation"),
    r"acute myocardial infarction|heart attack|ami": ("I21.9", "Acute myocardial infarction, unspecified"),
    r"stroke|cerebrovascular accident|cva": ("I63.9", "Cerebral infarction, unspecified"),
    r"sepsis": ("A41.9", "Sepsis, unspecified organism"),
    r"urinary tract infection|uti": ("N39.0", "Urinary tract infection, site not specified"),
    r"chronic kidney disease|ckd": ("N18.9", "Chronic kidney disease, unspecified"),
    r"depression|major depressive": ("F32.9", "Major depressive disorder, single episode, unspecified"),
    r"anxiety|generalized anxiety": ("F41.1", "Generalized anxiety disorder"),
    r"asthma": ("J45.909", "Unspecified asthma, uncomplicated"),
}


def extract_icd10_codes(clinical_text: str) -> List[dict]:
    text_lower = clinical_text.lower()
    found_codes = []
    seen_codes = set()

    for pattern, (code, description) in ICD10_PATTERNS.items():
        if re.search(pattern, text_lower) and code not in seen_codes:
            found_codes.append({"code": code, "description": description})
            seen_codes.add(code)

    return found_codes


def summarize_clinical_note(raw_text: str, record_type: str) -> dict:
    if not settings.ANTHROPIC_API_KEY:
        # Fallback without AI
        icd10_codes = extract_icd10_codes(raw_text)
        return {
            "summary": f"Clinical {record_type.lower().replace('_', ' ')} documented. Manual review required.",
            "key_findings": ["AI summarization not configured — API key required"],
            "action_items": ["Review raw clinical note"],
            "icd10_codes": icd10_codes,
        }

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    icd10_codes = extract_icd10_codes(raw_text)

    prompt = f"""You are a clinical documentation specialist. Analyze the following {record_type} clinical note and provide a structured summary.

Clinical Note:
{raw_text}

Provide your response as JSON with these fields:
- summary: A concise 2-3 sentence clinical summary
- key_findings: List of 3-5 key clinical findings
- action_items: List of recommended clinical actions
- risk_flags: Any immediate concerns requiring urgent attention

Respond ONLY with valid JSON."""

    try:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        result = json.loads(response.content[0].text)
        result["icd10_codes"] = icd10_codes
        return result
    except Exception:
        return {
            "summary": raw_text[:500] + "..." if len(raw_text) > 500 else raw_text,
            "key_findings": [],
            "action_items": [],
            "icd10_codes": icd10_codes,
        }


def generate_risk_narrative(patient_data: dict, risk_assessment: dict) -> str:
    if not settings.ANTHROPIC_API_KEY:
        return f"Patient risk score: {risk_assessment.get('risk_score', 0):.1f}/100 ({risk_assessment.get('risk_level', 'UNKNOWN')}). Manual clinical review recommended."

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    prompt = f"""You are a clinical risk assessment specialist. Generate a concise physician-readable risk narrative based on this patient data.

Patient: {patient_data.get('first_name', '')} {patient_data.get('last_name', '')}, Age: calculated from DOB
Chronic Conditions: {', '.join(patient_data.get('chronic_conditions', []))}
Allergies: {', '.join(patient_data.get('allergies', []))}
Risk Score: {risk_assessment.get('risk_score', 0):.1f}/100
Risk Level: {risk_assessment.get('risk_level', 'UNKNOWN')}
Contributing Factors: {[f['factor'] for f in risk_assessment.get('contributing_factors', [])]}

Write a 3-4 sentence clinical narrative suitable for a physician handoff note. Be specific, clinical, and actionable."""

    try:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text.strip()
    except Exception:
        return f"Patient presents with a risk score of {risk_assessment.get('risk_score', 0):.1f}/100 classified as {risk_assessment.get('risk_level', 'UNKNOWN')} risk. Clinical review recommended per institutional protocol."
