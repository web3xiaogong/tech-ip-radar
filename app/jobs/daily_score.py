"""Daily scoring job - recalculate opportunity scores for all topics."""
import logging
from datetime import date, datetime

from app.db.session import SessionLocal
from app.db.crud import get_daily_topic_scores, upsert_topic_daily_score
from app.core.scoring import calc_opportunity_score

logger = logging.getLogger(__name__)


async def run_daily_score():
    """Recalculate opportunity scores for all tracked topics."""
    logger.info(f"Daily score job started at {datetime.now()}")
    db = SessionLocal()
    try:
        today = date.today()
        scores = get_daily_topic_scores(db, today)
        for s in scores:
            opp = calc_opportunity_score(
                demand=s.demand_score,
                longevity=s.longevity_score,
                personal_fit=s.personal_fit_score,
                moat=s.moat_score,
                platform_fit=s.platform_fit_score,
                novelty=s.novelty_score,
                builder_bonus=s.builder_bonus,
                empty_field_bonus=s.empty_field_bonus,
            )
            s.opportunity_score = opp
        db.commit()
        logger.info(f"Recalculated scores for {len(scores)} topics.")
    finally:
        db.close()
