from typing import List, Dict

# Known drug interaction pairs (drug_a, drug_b): severity and description
DRUG_INTERACTIONS = {
    ("warfarin", "aspirin"): {"severity": "HIGH", "description": "Increased bleeding risk — combined anticoagulation and antiplatelet effect"},
    ("warfarin", "ibuprofen"): {"severity": "HIGH", "description": "NSAIDs increase anticoagulant effect of warfarin, risk of serious bleeding"},
    ("metformin", "alcohol"): {"severity": "MEDIUM", "description": "Increased risk of lactic acidosis"},
    ("ssri", "maoi"): {"severity": "CRITICAL", "description": "Risk of serotonin syndrome — potentially fatal combination"},
    ("lisinopril", "potassium"): {"severity": "MEDIUM", "description": "ACE inhibitors can cause hyperkalemia; avoid potassium supplements"},
    ("simvastatin", "amiodarone"): {"severity": "HIGH", "description": "Risk of myopathy and rhabdomyolysis — dose adjustment required"},
    ("clopidogrel", "omeprazole"): {"severity": "MEDIUM", "description": "Omeprazole reduces clopidogrel efficacy — consider pantoprazole"},
    ("digoxin", "amiodarone"): {"severity": "HIGH", "description": "Amiodarone increases digoxin levels — monitor closely"},
    ("methotrexate", "nsaid"): {"severity": "HIGH", "description": "NSAIDs reduce methotrexate clearance — risk of toxicity"},
    ("sildenafil", "nitrate"): {"severity": "CRITICAL", "description": "Severe hypotension — contraindicated combination"},
}

CONTRAINDICATIONS = {
    "metformin": ["chronic kidney disease", "liver failure", "heart failure"],
    "nsaid": ["chronic kidney disease", "peptic ulcer disease", "heart failure"],
    "warfarin": ["active bleeding", "thrombocytopenia"],
    "ace inhibitor": ["hyperkalemia", "bilateral renal artery stenosis", "pregnancy"],
    "beta blocker": ["asthma", "copd", "second degree heart block"],
    "statin": ["liver failure", "myopathy", "pregnancy"],
    "methotrexate": ["liver cirrhosis", "immunodeficiency", "pregnancy"],
}


def check_interactions(medications: List[str]) -> List[dict]:
    interactions_found = []
    meds_lower = [m.lower() for m in medications]

    for (drug_a, drug_b), interaction in DRUG_INTERACTIONS.items():
        a_present = any(drug_a in med for med in meds_lower)
        b_present = any(drug_b in med for med in meds_lower)
        if a_present and b_present:
            interactions_found.append({
                "drug_a": drug_a,
                "drug_b": drug_b,
                "severity": interaction["severity"],
                "description": interaction["description"],
                "recommendation": "Consult prescribing physician before administering"
            })

    return interactions_found


def get_contraindications(drug_name: str, conditions: List[str]) -> List[dict]:
    drug_lower = drug_name.lower()
    conditions_lower = [c.lower() for c in conditions]
    warnings = []

    for drug_key, contraindicated_conditions in CONTRAINDICATIONS.items():
        if drug_key in drug_lower:
            for contraindication in contraindicated_conditions:
                if any(contraindication in cond for cond in conditions_lower):
                    warnings.append({
                        "drug": drug_name,
                        "contraindicated_condition": contraindication,
                        "severity": "HIGH",
                        "recommendation": f"Use of {drug_name} is contraindicated in patients with {contraindication}. Consult physician."
                    })

    return warnings
