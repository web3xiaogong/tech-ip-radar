from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.db import crud
from app.core.failure_engine import FailureEngine
from app.schemas.diagnosis import DiagnosisResponse

router = APIRouter()

_engine = FailureEngine()


@router.post("/{content_idea_id}", response_model=List[DiagnosisResponse])
def run_diagnosis(content_idea_id: int, platform: str = None, db: Session = Depends(get_db)):
    idea = crud.get_content_idea(db, content_idea_id)
    if not idea:
        raise HTTPException(status_code=404, detail="Content idea not found")

    text = f"{' '.join(idea.title_candidates or [])} {idea.narrative_hook or ''} {idea.target_problem or ''} {idea.personal_story or ''} {idea.reusable_framework or ''}"

    diagnoses = _engine.run_diagnosis(text, platform=platform)

    results = []
    for d in diagnoses:
        saved = crud.create_failure_diagnosis(
            db,
            content_idea_id=content_idea_id,
            risk_code=d.risk_code,
            level=d.level,
            reason=d.reason,
            fix_suggestion=d.fix_suggestion,
        )
        results.append(saved)

    return results


@router.get("/{content_idea_id}", response_model=List[DiagnosisResponse])
def get_diagnoses(content_idea_id: int, db: Session = Depends(get_db)):
    return crud.get_diagnoses_by_idea(db, content_idea_id)
