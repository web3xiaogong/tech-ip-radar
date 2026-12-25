from pydantic import BaseModel
from typing import List, Dict, Optional


class ComplianceScanRequest(BaseModel):
    text: str
    platform: str


class ComplianceFlaggedTerm(BaseModel):
    term: str
    risk: str
    weight: str


class ComplianceScanResponse(BaseModel):
    risk_level: str
    total_score: int
    flagged_terms: List[ComplianceFlaggedTerm]
    suggestions: List[str]
    platform: str


class ComplianceScanResultResponse(BaseModel):
    id: int
    content_idea_id: int
    platform: str
    risk_level: str
    total_score: int
    flagged_terms: List[Dict]
    suggestions: List[str]

    model_config = {"from_attributes": True}
