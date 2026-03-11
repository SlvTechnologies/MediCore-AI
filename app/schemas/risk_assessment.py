from typing import List, Dict, Any
from pydantic import BaseModel


class RiskFactor(BaseModel):
    factor: str
    weight: float
    value: Any
    contribution: float


class RiskAssessmentResponse(BaseModel):
    patient_id: str
    risk_score: float
    risk_level: str
    contributing_factors: List[RiskFactor]
    narrative: Optional[str] = None
    recommendations: List[str]

    model_config = {"from_attributes": True}

from typing import Optional
