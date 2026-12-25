from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import List

from app.db.session import get_db
from app.db import crud
from app.schemas.topic import TopicDailyScoreResponse
from app.schemas.stage import StageResponse, StageUpdateRequest
from app.core.stage_controller import IpStage, get_stage_config

router = APIRouter()


@router.get("/daily-topics", response_model=List[TopicDailyScoreResponse])
def get_daily_topics(score_date: date = None, db: Session = Depends(get_db)):
    if score_date is None:
        score_date = date.today()
    scores = crud.get_daily_topic_scores(db, score_date)
    return [
        TopicDailyScoreResponse(
            topic_name=s.topic_name,
            opportunity_score=s.opportunity_score,
            demand_score=s.demand_score,
            longevity_score=s.longevity_score,
            personal_fit_score=s.personal_fit_score,
            moat_score=s.moat_score,
            platform_fit_score=s.platform_fit_score,
            novelty_score=s.novelty_score,
            builder_bonus=s.builder_bonus,
            empty_field_bonus=s.empty_field_bonus,
        )
        for s in scores
    ]


@router.get("/stage", response_model=StageResponse)
def get_current_stage(db: Session = Depends(get_db)):
    stage_record = crud.get_current_stage(db)
    stage_str = stage_record.current_stage if stage_record else "STAGE_1"
    try:
        stage = IpStage(stage_str)
    except ValueError:
        stage = IpStage.STAGE_1
    config = get_stage_config(stage)
    return StageResponse(
        current_stage=config.stage.value,
        stage_name=config.name,
        goal=config.goal,
        content_mix=config.content_mix,
        platform_priority=config.platform_priority,
    )


@router.put("/stage", response_model=StageResponse)
def update_stage(req: StageUpdateRequest, db: Session = Depends(get_db)):
    try:
        stage = IpStage(req.stage)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid stage: {req.stage}")
    crud.set_current_stage(db, stage.value)
    config = get_stage_config(stage)
    return StageResponse(
        current_stage=config.stage.value,
        stage_name=config.name,
        goal=config.goal,
        content_mix=config.content_mix,
        platform_priority=config.platform_priority,
    )
