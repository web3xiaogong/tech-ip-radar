from pydantic import BaseModel
from typing import List, Optional


class ContentIdeaRequest(BaseModel):
    topic_name: str
    audience_id: str


class ContentIdeaResponse(BaseModel):
    id: int
    topic_name: str
    audience_id: str
    angle_type: str
    title_candidates: List[str] = []
    narrative_hook: Optional[str] = None
    target_problem: Optional[str] = None
    personal_story: Optional[str] = None
    reusable_framework: Optional[str] = None
    cta: Optional[str] = None
    status: str = "candidate"

    model_config = {"from_attributes": True}


class PlatformPlanResponse(BaseModel):
    id: int
    content_idea_id: int
    platform: str
    format_type: str
    hook_style: Optional[str] = None
    structure_outline: List[str] = []
    success_metric: Optional[str] = None

    model_config = {"from_attributes": True}
