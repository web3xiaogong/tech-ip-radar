from pydantic import BaseModel
from typing import Dict, List, Optional


class StageResponse(BaseModel):
    current_stage: str
    stage_name: str
    goal: str
    content_mix: Dict[str, float]
    platform_priority: List[str]


class StageUpdateRequest(BaseModel):
    stage: str  # STAGE_0 / STAGE_1 / STAGE_2 / STAGE_3


class StageTransitionCheck(BaseModel):
    current_stage: str
    metrics: Dict[str, float]


class StageTransitionResponse(BaseModel):
    should_transition: bool
    next_stage: Optional[str] = None
    current_stage: str
