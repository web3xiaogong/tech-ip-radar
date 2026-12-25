from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import date
from typing import List, Optional

from app.db import models
from app.schemas.raw_content import RawContentCreate


def create_raw_content(db: Session, item: RawContentCreate) -> models.RawContentItem:
    db_item = models.RawContentItem(
        source=item.source,
        external_id=item.external_id,
        title=item.title,
        body_text=item.body_text,
        author=item.author,
        published_at=item.published_at,
        url=item.url,
        content_type=item.content_type,
        tags=item.tags,
        metrics=item.metrics,
        metadata_=item.metadata,
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def get_raw_content(db: Session, content_id: int) -> Optional[models.RawContentItem]:
    return db.query(models.RawContentItem).filter(models.RawContentItem.id == content_id).first()


def list_raw_content(db: Session, source: Optional[str] = None, limit: int = 100) -> List[models.RawContentItem]:
    q = db.query(models.RawContentItem)
    if source:
        q = q.filter(models.RawContentItem.source == source)
    return q.order_by(desc(models.RawContentItem.created_at)).limit(limit).all()


def create_topic_assignment(db: Session, content_item_id: int, primary_topic: str,
                            secondary_topics: list, confidence: float, keywords: list) -> models.TopicAssignment:
    assignment = models.TopicAssignment(
        content_item_id=content_item_id,
        primary_topic=primary_topic,
        secondary_topics=secondary_topics,
        confidence=confidence,
        extracted_keywords=keywords,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def get_topic_assignment_by_content(db: Session, content_id: int) -> Optional[models.TopicAssignment]:
    return db.query(models.TopicAssignment).filter(
        models.TopicAssignment.content_item_id == content_id
    ).first()


def upsert_topic_daily_score(db: Session, topic_name: str, score_date: date, **scores) -> models.TopicDailyScore:
    existing = db.query(models.TopicDailyScore).filter(
        models.TopicDailyScore.topic_name == topic_name,
        models.TopicDailyScore.score_date == score_date,
    ).first()
    if existing:
        for k, v in scores.items():
            setattr(existing, k, v)
        db.commit()
        db.refresh(existing)
        return existing
    record = models.TopicDailyScore(topic_name=topic_name, score_date=score_date, **scores)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_daily_topic_scores(db: Session, score_date: date) -> List[models.TopicDailyScore]:
    return db.query(models.TopicDailyScore).filter(
        models.TopicDailyScore.score_date == score_date
    ).order_by(desc(models.TopicDailyScore.opportunity_score)).all()


def get_audience(db: Session, audience_id: str) -> Optional[models.AudienceProfile]:
    return db.query(models.AudienceProfile).filter(
        models.AudienceProfile.audience_id == audience_id
    ).first()


def list_audiences(db: Session) -> List[models.AudienceProfile]:
    return db.query(models.AudienceProfile).all()


def create_content_idea(db: Session, **kwargs) -> models.ContentIdea:
    idea = models.ContentIdea(**kwargs)
    db.add(idea)
    db.commit()
    db.refresh(idea)
    return idea


def get_content_idea(db: Session, idea_id: int) -> Optional[models.ContentIdea]:
    return db.query(models.ContentIdea).filter(models.ContentIdea.id == idea_id).first()


def list_content_ideas(db: Session, status: Optional[str] = None, limit: int = 50) -> List[models.ContentIdea]:
    q = db.query(models.ContentIdea)
    if status:
        q = q.filter(models.ContentIdea.status == status)
    return q.order_by(desc(models.ContentIdea.created_at)).limit(limit).all()


def create_platform_plan(db: Session, **kwargs) -> models.PlatformPlan:
    plan = models.PlatformPlan(**kwargs)
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


def create_failure_diagnosis(db: Session, **kwargs) -> models.FailureDiagnosis:
    diag = models.FailureDiagnosis(**kwargs)
    db.add(diag)
    db.commit()
    db.refresh(diag)
    return diag


def get_diagnoses_by_idea(db: Session, idea_id: int) -> List[models.FailureDiagnosis]:
    return db.query(models.FailureDiagnosis).filter(
        models.FailureDiagnosis.content_idea_id == idea_id
    ).all()


# --- IP Stage ---

def get_current_stage(db: Session) -> Optional[models.IpStageConfig]:
    return db.query(models.IpStageConfig).order_by(desc(models.IpStageConfig.updated_at)).first()


def set_current_stage(db: Session, stage: str) -> models.IpStageConfig:
    existing = get_current_stage(db)
    if existing:
        existing.current_stage = stage
        db.commit()
        db.refresh(existing)
        return existing
    config = models.IpStageConfig(current_stage=stage)
    db.add(config)
    db.commit()
    db.refresh(config)
    return config


# --- Compliance Scan Results ---

def create_compliance_scan_result(db: Session, content_idea_id: int, platform: str,
                                   risk_level: str, total_score: int,
                                   flagged_terms: list, suggestions: list) -> models.ComplianceScanResult:
    result = models.ComplianceScanResult(
        content_idea_id=content_idea_id,
        platform=platform,
        risk_level=risk_level,
        total_score=total_score,
        flagged_terms=flagged_terms,
        suggestions=suggestions,
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    return result


def get_compliance_results_by_idea(db: Session, idea_id: int) -> List[models.ComplianceScanResult]:
    return db.query(models.ComplianceScanResult).filter(
        models.ComplianceScanResult.content_idea_id == idea_id
    ).all()


# --- Generated Content ---

def create_generated_content(db: Session, content_idea_id: int, platform: str,
                              title: str, full_text: str, word_count: int,
                              format_type: str, compliance_result: dict) -> models.GeneratedContent:
    gc = models.GeneratedContent(
        content_idea_id=content_idea_id,
        platform=platform,
        title=title,
        full_text=full_text,
        word_count=word_count,
        format_type=format_type,
        compliance_result=compliance_result,
    )
    db.add(gc)
    db.commit()
    db.refresh(gc)
    return gc


def get_generated_contents_by_idea(db: Session, idea_id: int) -> List[models.GeneratedContent]:
    return db.query(models.GeneratedContent).filter(
        models.GeneratedContent.content_idea_id == idea_id
    ).order_by(desc(models.GeneratedContent.created_at)).all()


def get_generated_content(db: Session, gc_id: int) -> Optional[models.GeneratedContent]:
    return db.query(models.GeneratedContent).filter(models.GeneratedContent.id == gc_id).first()


def update_generated_content_status(db: Session, gc_id: int, status: str) -> Optional[models.GeneratedContent]:
    gc = get_generated_content(db, gc_id)
    if gc:
        gc.status = status
        db.commit()
        db.refresh(gc)
    return gc
