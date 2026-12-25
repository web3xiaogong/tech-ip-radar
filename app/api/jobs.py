"""Manual trigger endpoints for scheduled jobs."""
from fastapi import APIRouter

from app.jobs.daily_score import run_daily_score
from app.jobs.daily_report import run_daily_report
from app.scheduler import get_scheduler_status

router = APIRouter()


@router.post("/daily-score")
async def trigger_daily_score():
    """Manually trigger daily score recalculation."""
    await run_daily_score()
    return {"status": "ok", "message": "Daily score recalculation completed"}


@router.post("/daily-report")
async def trigger_daily_report():
    """Manually trigger daily report generation."""
    await run_daily_report()
    return {"status": "ok", "message": "Daily report generated"}


@router.get("/scheduler-status")
def scheduler_status():
    """Get scheduler status and next run times."""
    return get_scheduler_status()
