"""Content export API endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.db.session import get_db
from app.db import crud, models
from app.core.content_exporter import export_content

router = APIRouter()


class ExportRequest(BaseModel):
    generated_content_id: int
    format: str = "markdown"  # markdown / zhihu / x_thread / xiaohongshu / plain


class ExportResponse(BaseModel):
    exported_text: str
    format: str
    char_count: int
    metadata: dict


@router.post("", response_model=ExportResponse)
def do_export(req: ExportRequest, db: Session = Depends(get_db)):
    """Export generated content in a specific format."""
    gc = crud.get_generated_content(db, req.generated_content_id)
    if not gc:
        raise HTTPException(status_code=404, detail="Generated content not found")

    idea = crud.get_content_idea(db, gc.content_idea_id)

    result = export_content(
        title=gc.title,
        full_text=gc.full_text,
        format=req.format,
        platform=gc.platform,
        topic=idea.topic_name if idea else "",
        audience=idea.audience_id if idea else "",
    )
    return result


@router.get("/download/{gc_id}")
def download_export(gc_id: int, format: str = "markdown", db: Session = Depends(get_db)):
    """Download exported content as a text file."""
    gc = crud.get_generated_content(db, gc_id)
    if not gc:
        raise HTTPException(status_code=404, detail="Generated content not found")

    idea = crud.get_content_idea(db, gc.content_idea_id)

    result = export_content(
        title=gc.title,
        full_text=gc.full_text,
        format=format,
        platform=gc.platform,
        topic=idea.topic_name if idea else "",
        audience=idea.audience_id if idea else "",
    )

    ext_map = {"markdown": "md", "zhihu": "html", "x_thread": "txt", "xiaohongshu": "txt", "plain": "txt"}
    ext = ext_map.get(format, "txt")
    filename = f"export_{gc.id}_{gc.platform}.{ext}"

    return Response(
        content=result["exported_text"].encode("utf-8"),
        media_type="text/plain; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
