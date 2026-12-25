from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.session import get_db
from app.db import crud
from app.schemas.content_idea import ContentIdeaRequest, ContentIdeaResponse
from app.core.content_strategy import generate_basic_ideas, generate_ideas_with_llm
from app.core.stage_controller import IpStage
from app.core.audience_matcher import match_audiences

router = APIRouter()


@router.post("/generate", response_model=List[ContentIdeaResponse])
def generate_content_ideas(req: ContentIdeaRequest, db: Session = Depends(get_db)):
    stage_record = crud.get_current_stage(db)
    stage_str = stage_record.current_stage if stage_record else "STAGE_1"
    try:
        stage = IpStage(stage_str)
    except ValueError:
        stage = IpStage.STAGE_1

    audience = crud.get_audience(db, req.audience_id)
    audience_pains = audience.pains if audience else []
    ideas_data = generate_ideas_with_llm(
        req.topic_name, req.audience_id,
        audience_pains=audience_pains,
        stage=stage,
    )

    results = []
    for idea_data in ideas_data:
        idea = crud.create_content_idea(
            db,
            topic_name=req.topic_name,
            audience_id=req.audience_id,
            angle_type=idea_data["angle_type"],
            title_candidates=idea_data["title_candidates"],
            narrative_hook=idea_data["narrative_hook"],
            target_problem=idea_data["target_problem"],
            personal_story=idea_data["personal_story"],
            reusable_framework=idea_data["reusable_framework"],
            cta=idea_data["cta"],
        )
        results.append(idea)
    return results


@router.get("", response_model=List[ContentIdeaResponse])
def list_ideas(status: Optional[str] = None, limit: int = 50, db: Session = Depends(get_db)):
    return crud.list_content_ideas(db, status=status, limit=limit)


@router.get("/{idea_id}", response_model=ContentIdeaResponse)
def get_idea(idea_id: int, db: Session = Depends(get_db)):
    idea = crud.get_content_idea(db, idea_id)
    if not idea:
        raise HTTPException(status_code=404, detail="Content idea not found")
    return idea
