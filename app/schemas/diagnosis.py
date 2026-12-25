from pydantic import BaseModel


class DiagnosisResponse(BaseModel):
    id: int
    content_idea_id: int
    risk_code: str
    level: str
    reason: str
    fix_suggestion: str

    model_config = {"from_attributes": True}
