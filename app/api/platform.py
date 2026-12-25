from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import crud
from app.core.platform_adapter import adapt_for_platform
from app.core.compliance_scanner import ComplianceScanner
from app.schemas.content_idea import PlatformPlanResponse
from app.schemas.compliance import ComplianceScanResultResponse

router = APIRouter()

_scanner = ComplianceScanner()


@router.post("/adapt/{content_idea_id}", response_model=PlatformPlanResponse)
def adapt_content(content_idea_id: int, platform: str = "zhihu", db: Session = Depends(get_db)):
    idea = crud.get_content_idea(db, content_idea_id)
    if not idea:
        raise HTTPException(status_code=404, detail="Content idea not found")

    text = f"{' '.join(idea.title_candidates or [])} {idea.narrative_hook or ''} {idea.target_problem or ''}"
    title = idea.title_candidates[0] if idea.title_candidates else idea.topic_name

    adapted = adapt_for_platform(title, text, platform, scanner=_scanner)

    plan = crud.create_platform_plan(
        db,
        content_idea_id=content_idea_id,
        platform=platform,
        format_type=adapted.format_type,
        hook_style=adapted.hook_style,
        structure_outline=adapted.structure_outline,
        success_metric=adapted.success_metric,
    )

    # Save compliance scan result
    scan_result = _scanner.scan(text, platform)
    crud.create_compliance_scan_result(
        db,
        content_idea_id=content_idea_id,
        platform=platform,
        risk_level=scan_result.risk_level,
        total_score=scan_result.total_score,
        flagged_terms=[{"term": f.get("term", ""), "risk": f.get("risk", ""), "weight": f.get("weight", "")} for f in scan_result.flagged_terms],
        suggestions=scan_result.suggestions,
    )

    return plan
