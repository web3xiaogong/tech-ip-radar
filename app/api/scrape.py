"""API endpoint to manually trigger data scraping."""
from fastapi import APIRouter

from app.jobs.daily_ingest import run_daily_ingest

router = APIRouter()


@router.post("/run")
async def trigger_scrape():
    """Manually trigger data ingestion from all sources."""
    await run_daily_ingest()
    return {"status": "ok", "message": "Scraping completed"}
