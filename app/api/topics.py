from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import crud
from app.core.topic_normalizer import normalize_by_keywords, normalize_topic as do_normalize_topic
from app.schemas.topic import TopicAssignmentResponse

router = APIRouter()


@router.post("/normalize/{content_id}", response_model=TopicAssignmentResponse)
def normalize_topic(content_id: int, db: Session = Depends(get_db)):
    content = crud.get_raw_content(db, content_id)
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    existing = crud.get_topic_assignment_by_content(db, content_id)
    if existing:
        return TopicAssignmentResponse(
            content_id=content_id,
            primary_topic=existing.primary_topic,
            secondary_topics=existing.secondary_topics,
            confidence=existing.confidence,
            extracted_keywords=existing.extracted_keywords,
        )

    primary, secondary, confidence, keywords = do_normalize_topic(
        content.title, content.body_text or "", content.tags or [], content.source
    )

    assignment = crud.create_topic_assignment(db, content_id, primary, secondary, confidence, keywords)
    return TopicAssignmentResponse(
        content_id=content_id,
        primary_topic=assignment.primary_topic,
        secondary_topics=assignment.secondary_topics,
        confidence=assignment.confidence,
        extracted_keywords=assignment.extracted_keywords,
    )


@router.get("/assignments/{content_id}", response_model=TopicAssignmentResponse)
def get_topic_assignment(content_id: int, db: Session = Depends(get_db)):
    assignment = crud.get_topic_assignment_by_content(db, content_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Topic assignment not found")
    return TopicAssignmentResponse(
        content_id=content_id,
        primary_topic=assignment.primary_topic,
        secondary_topics=assignment.secondary_topics,
        confidence=assignment.confidence,
        extracted_keywords=assignment.extracted_keywords,
    )
