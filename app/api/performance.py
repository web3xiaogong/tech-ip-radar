"""Content performance tracking and stage auto-transition API."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from pydantic import BaseModel

from app.db.session import get_db
from app.db import models, crud
from app.core.stage_controller import IpStage, check_stage_transition, get_stage_config

router = APIRouter()


class PerformanceCreate(BaseModel):
    content_idea_id: int
    platform: str
    views: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    completion_rate: Optional[float] = None
    follow_conversion_rate: Optional[float] = None
    inquiry_rate: Optional[float] = None


class PerformanceResponse(BaseModel):
    id: int
    content_idea_id: int
    platform: str
    views: int
    likes: int
    comments: int
    shares: int
    completion_rate: Optional[float] = None
    follow_conversion_rate: Optional[float] = None
    inquiry_rate: Optional[float] = None

    model_config = {"from_attributes": True}


class PerformanceSummary(BaseModel):
    total_content: int
    total_views: int
    total_likes: int
    total_comments: int
    avg_views: float
    platform_breakdown: dict


class StageCheckResponse(BaseModel):
    current_stage: str
    should_transition: bool
    next_stage: Optional[str] = None
    metrics: dict


@router.post("", response_model=PerformanceResponse)
def record_performance(data: PerformanceCreate, db: Session = Depends(get_db)):
    """Record content performance metrics."""
    idea = crud.get_content_idea(db, data.content_idea_id)
    if not idea:
        raise HTTPException(status_code=404, detail="Content idea not found")

    perf = models.ContentPerformance(
        content_idea_id=data.content_idea_id,
        platform=data.platform,
        views=data.views,
        likes=data.likes,
        comments=data.comments,
        shares=data.shares,
        completion_rate=data.completion_rate,
        follow_conversion_rate=data.follow_conversion_rate,
        inquiry_rate=data.inquiry_rate,
    )
    db.add(perf)
    db.commit()
    db.refresh(perf)
    return perf


@router.get("", response_model=List[PerformanceResponse])
def list_performance(content_idea_id: Optional[int] = None, platform: Optional[str] = None,
                     limit: int = 50, db: Session = Depends(get_db)):
    """List performance records with optional filters."""
    q = db.query(models.ContentPerformance)
    if content_idea_id:
        q = q.filter(models.ContentPerformance.content_idea_id == content_idea_id)
    if platform:
        q = q.filter(models.ContentPerformance.platform == platform)
    return q.order_by(models.ContentPerformance.created_at.desc()).limit(limit).all()


@router.get("/summary", response_model=PerformanceSummary)
def get_summary(db: Session = Depends(get_db)):
    """Get aggregated performance summary across all content."""
    perfs = db.query(models.ContentPerformance).all()
    if not perfs:
        return PerformanceSummary(
            total_content=0, total_views=0, total_likes=0,
            total_comments=0, avg_views=0.0, platform_breakdown={},
        )

    total_views = sum(p.views for p in perfs)
    total_likes = sum(p.likes for p in perfs)
    total_comments = sum(p.comments for p in perfs)
    content_ids = set(p.content_idea_id for p in perfs)

    # Platform breakdown
    platform_data = {}
    for p in perfs:
        if p.platform not in platform_data:
            platform_data[p.platform] = {"views": 0, "likes": 0, "count": 0}
        platform_data[p.platform]["views"] += p.views
        platform_data[p.platform]["likes"] += p.likes
        platform_data[p.platform]["count"] += 1

    return PerformanceSummary(
        total_content=len(content_ids),
        total_views=total_views,
        total_likes=total_likes,
        total_comments=total_comments,
        avg_views=total_views / len(perfs) if perfs else 0,
        platform_breakdown=platform_data,
    )


@router.post("/check-stage-transition", response_model=StageCheckResponse)
def check_stage(db: Session = Depends(get_db)):
    """Check if current metrics warrant a stage transition and auto-apply if so."""
    # Get current stage
    stage_record = crud.get_current_stage(db)
    stage_str = stage_record.current_stage if stage_record else "STAGE_1"
    try:
        current = IpStage(stage_str)
    except ValueError:
        current = IpStage.STAGE_1

    # Aggregate metrics from performance data
    perfs = db.query(models.ContentPerformance).all()
    content_count = db.query(models.ContentIdea).count()

    total_views = sum(p.views for p in perfs) if perfs else 0
    avg_views = total_views / len(perfs) if perfs else 0

    # Estimate followers from follow_conversion_rate
    total_followers = sum(
        int(p.views * (p.follow_conversion_rate or 0))
        for p in perfs
    )

    # Count monetization events (inquiry_rate > 0)
    monetization_events = sum(1 for p in perfs if p.inquiry_rate and p.inquiry_rate > 0)

    # Count unique topics explored
    topics_explored = db.query(models.TopicAssignment.primary_topic).distinct().count()

    metrics = {
        "min_content_count": content_count,
        "min_followers": total_followers,
        "min_avg_views": avg_views,
        "min_monetization_events": monetization_events,
        "min_topics_explored": topics_explored,
    }

    next_stage = check_stage_transition(current, metrics)

    # Auto-apply transition
    if next_stage:
        crud.set_current_stage(db, next_stage.value)

    return StageCheckResponse(
        current_stage=current.value,
        should_transition=next_stage is not None,
        next_stage=next_stage.value if next_stage else None,
        metrics=metrics,
    )
