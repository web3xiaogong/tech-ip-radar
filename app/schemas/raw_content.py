from pydantic import BaseModel
from typing import Optional, List, Dict


class RawContentCreate(BaseModel):
    source: str  # zhihu / bilibili / github / internal_log
    external_id: str
    title: str
    body_text: str = ""
    author: Optional[str] = None
    published_at: Optional[str] = None
    url: Optional[str] = None
    tags: List[str] = []
    content_type: str  # article / video / repo / log
    metrics: Dict[str, float] = {}
    metadata: Dict[str, str] = {}


class RawContentResponse(BaseModel):
    id: int
    source: str
    external_id: str
    title: str
    content_type: str
    tags: List[str] = []
    metrics: Dict[str, float] = {}

    model_config = {"from_attributes": True}
