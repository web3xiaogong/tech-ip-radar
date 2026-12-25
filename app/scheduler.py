"""APScheduler integration for automated daily jobs."""
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


def setup_scheduler():
    """Configure and start the scheduler with daily jobs."""
    from app.jobs.daily_ingest import run_daily_ingest
    from app.jobs.daily_score import run_daily_score
    from app.jobs.daily_report import run_daily_report

    # Daily data ingestion at 6:00 AM
    scheduler.add_job(
        run_daily_ingest,
        CronTrigger(hour=6, minute=0),
        id="daily_ingest",
        name="Daily Data Ingestion",
        replace_existing=True,
    )

    # Daily score recalculation at 7:00 AM (after ingest)
    scheduler.add_job(
        run_daily_score,
        CronTrigger(hour=7, minute=0),
        id="daily_score",
        name="Daily Score Recalculation",
        replace_existing=True,
    )

    # Daily report at 8:00 AM (after scoring)
    scheduler.add_job(
        run_daily_report,
        CronTrigger(hour=8, minute=0),
        id="daily_report",
        name="Daily Report Generation",
        replace_existing=True,
    )

    scheduler.start()
    logger.info("Scheduler started with 3 daily jobs (06:00 ingest, 07:00 score, 08:00 report)")


def shutdown_scheduler():
    """Gracefully shutdown the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler shut down")


def get_scheduler_status() -> dict:
    """Get current scheduler status and next run times."""
    jobs_info = []
    for job in scheduler.get_jobs():
        jobs_info.append({
            "id": job.id,
            "name": job.name,
            "next_run": str(job.next_run_time) if job.next_run_time else None,
            "trigger": str(job.trigger),
        })
    return {
        "running": scheduler.running,
        "jobs": jobs_info,
    }
