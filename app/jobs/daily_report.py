"""Daily report job - generate and push daily opportunity report."""
import logging
from datetime import date, datetime
from typing import Optional

import httpx

from app.config import settings
from app.db.session import SessionLocal
from app.db.crud import get_daily_topic_scores, get_current_stage
from app.db.models import ContentPerformance, ContentIdea
from app.core.stage_controller import IpStage, get_stage_config, check_stage_transition

logger = logging.getLogger(__name__)


async def run_daily_report():
    """Generate daily opportunity report and send via Telegram."""
    logger.info(f"Daily report job started at {datetime.now()}")
    db = SessionLocal()
    try:
        today = date.today()
        scores = get_daily_topic_scores(db, today)

        stage_record = get_current_stage(db)
        stage_str = stage_record.current_stage if stage_record else "STAGE_1"
        try:
            stage = IpStage(stage_str)
        except ValueError:
            stage = IpStage.STAGE_1
        config = get_stage_config(stage)

        # Performance stats
        perfs = db.query(ContentPerformance).all()
        total_content = db.query(ContentIdea).count()
        total_views = sum(p.views for p in perfs) if perfs else 0
        total_likes = sum(p.likes for p in perfs) if perfs else 0

        report = _build_report(scores, config, today, total_content, total_views, total_likes)
        logger.info(f"Report:\n{report}")

        if settings.telegram_bot_token and settings.telegram_chat_id:
            await _send_telegram(report)
    finally:
        db.close()


def _build_report(scores, stage_config, today, total_content, total_views, total_likes) -> str:
    lines = [
        f"Tech IP Radar Daily Report - {today}",
        f"Current Stage: {stage_config.name} ({stage_config.stage.value})",
        f"Content Mix: L1={stage_config.content_mix['L1']:.0%} L2={stage_config.content_mix['L2']:.0%} L3={stage_config.content_mix['L3']:.0%}",
        "",
        f"Stats: {total_content} ideas | {total_views} views | {total_likes} likes",
        "",
        "Top Opportunities:",
    ]
    for i, s in enumerate(scores[:5], 1):
        lines.append(f"  {i}. {s.topic_name}: {s.opportunity_score:.1f}")

    return "\n".join(lines)


async def _send_telegram(text: str):
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    try:
        async with httpx.AsyncClient() as client:
            await client.post(url, json={
                "chat_id": settings.telegram_chat_id,
                "text": text,
            })
    except Exception as e:
        logger.error(f"Telegram send failed: {e}")
