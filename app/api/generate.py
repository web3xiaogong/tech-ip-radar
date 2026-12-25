"""Full-text content generation API endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from app.db.session import get_db
from app.db import crud
from app.core.content_generator import generate_full_content_from_idea
from app.core.compliance_scanner import ComplianceScanner

router = APIRouter()

_scanner = ComplianceScanner()


class GenerateRequest(BaseModel):
    content_idea_id: int
    platform: str = "zhihu"


class GeneratedContentResponse(BaseModel):
    id: int
    content_idea_id: int
    platform: str
    title: str
    full_text: str
    word_count: int
    format_type: Optional[str] = None
    compliance_result: Optional[dict] = None
    status: str = "draft"

    model_config = {"from_attributes": True}


class StatusUpdateRequest(BaseModel):
    status: str  # draft / reviewed / published


@router.post("", response_model=GeneratedContentResponse)
def generate_full_text(req: GenerateRequest, db: Session = Depends(get_db)):
    """Generate full publishable content for a content idea on a specific platform."""
    idea = crud.get_content_idea(db, req.content_idea_id)
    if not idea:
        raise HTTPException(status_code=404, detail="Content idea not found")

    result = generate_full_content_from_idea(idea, req.platform, scanner=_scanner)

    gc = crud.create_generated_content(
        db,
        content_idea_id=req.content_idea_id,
        platform=req.platform,
        title=result["title"],
        full_text=result["full_text"],
        word_count=result["word_count"],
        format_type=result["format_type"],
        compliance_result=result.get("compliance") or {},
    )
    return gc


@router.get("/{idea_id}", response_model=List[GeneratedContentResponse])
def list_generated_for_idea(idea_id: int, db: Session = Depends(get_db)):
    """List all generated content for a content idea."""
    return crud.get_generated_contents_by_idea(db, idea_id)


@router.put("/{gc_id}/status", response_model=GeneratedContentResponse)
def update_status(gc_id: int, req: StatusUpdateRequest, db: Session = Depends(get_db)):
    """Update generated content status (draft/reviewed/published)."""
    gc = crud.update_generated_content_status(db, gc_id, req.status)
    if not gc:
        raise HTTPException(status_code=404, detail="Generated content not found")
    return gc
