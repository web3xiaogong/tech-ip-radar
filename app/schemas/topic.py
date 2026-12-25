from pydantic import BaseModel
from typing import List, Optional


class TopicAssignmentResponse(BaseModel):
    content_id: int
    primary_topic: str
    secondary_topics: List[str] = []
    confidence: float
    extracted_keywords: List[str] = []

    model_config = {"from_attributes": True}


class TopicDailyScoreResponse(BaseModel):
    topic_name: str
    opportunity_score: float
    demand_score: float
    longevity_score: float
    personal_fit_score: float
    moat_score: float
    platform_fit_score: float
    novelty_score: float
    builder_bonus: float = 0.0
    empty_field_bonus: float = 0.0

    model_config = {"from_attributes": True}
