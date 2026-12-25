from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, List

from app.db.session import get_db
from app.db import crud
from app.schemas.raw_content import RawContentCreate, RawContentResponse

router = APIRouter()


@router.post("/raw-content", response_model=RawContentResponse)
def create_raw_content(item: RawContentCreate, db: Session = Depends(get_db)):
    return crud.create_raw_content(db, item)


@router.get("/raw-content", response_model=List[RawContentResponse])
def list_raw_content(source: Optional[str] = None, limit: int = 100, db: Session = Depends(get_db)):
    return crud.list_raw_content(db, source=source, limit=limit)


@router.get("/raw-content/{content_id}", response_model=RawContentResponse)
def get_raw_content(content_id: int, db: Session = Depends(get_db)):
    item = crud.get_raw_content(db, content_id)
    if not item:
        raise HTTPException(status_code=404, detail="Content not found")
    return item
