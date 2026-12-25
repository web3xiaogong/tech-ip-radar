"""Seed 10 topics with static baseline scores."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from app.db.session import SessionLocal, engine, Base
from app.db.crud import upsert_topic_daily_score
from app.core.scoring import calc_opportunity_score

TOPICS = [
    {"topic_name": "AI_AGENT", "demand": 8.5, "longevity": 8.0, "personal_fit": 9.0, "moat": 7.5, "platform_fit": 8.0, "novelty": 7.0, "builder_bonus": 1.5, "empty_field_bonus": 0.5},
    {"topic_name": "AI_AUTOMATION", "demand": 8.0, "longevity": 8.5, "personal_fit": 9.0, "moat": 7.0, "platform_fit": 8.0, "novelty": 6.5, "builder_bonus": 1.5, "empty_field_bonus": 0.3},
    {"topic_name": "AI_RESEARCH_SYSTEM", "demand": 6.0, "longevity": 9.0, "personal_fit": 9.5, "moat": 9.0, "platform_fit": 7.0, "novelty": 8.5, "builder_bonus": 2.0, "empty_field_bonus": 1.0},
    {"topic_name": "BUILD_IN_PUBLIC", "demand": 7.0, "longevity": 7.5, "personal_fit": 8.5, "moat": 6.0, "platform_fit": 9.0, "novelty": 5.0, "builder_bonus": 2.0, "empty_field_bonus": 0.0},
    {"topic_name": "DATA_MONITORING", "demand": 6.5, "longevity": 8.0, "personal_fit": 8.0, "moat": 7.5, "platform_fit": 6.0, "novelty": 6.0, "builder_bonus": 1.0, "empty_field_bonus": 0.5},
    {"topic_name": "DEV_PRODUCTIVITY", "demand": 7.5, "longevity": 7.0, "personal_fit": 7.0, "moat": 5.0, "platform_fit": 8.5, "novelty": 4.0, "builder_bonus": 0.5, "empty_field_bonus": 0.0},
    {"topic_name": "AI_TOOL_REVIEW", "demand": 8.0, "longevity": 5.0, "personal_fit": 7.5, "moat": 4.0, "platform_fit": 9.0, "novelty": 5.5, "builder_bonus": 0.0, "empty_field_bonus": 0.0},
    {"topic_name": "SYSTEM_ARCHITECTURE", "demand": 5.5, "longevity": 9.0, "personal_fit": 8.0, "moat": 8.5, "platform_fit": 6.5, "novelty": 5.0, "builder_bonus": 1.0, "empty_field_bonus": 0.5},
    {"topic_name": "METHODOLOGY", "demand": 5.0, "longevity": 8.5, "personal_fit": 7.0, "moat": 6.5, "platform_fit": 7.0, "novelty": 4.5, "builder_bonus": 0.5, "empty_field_bonus": 0.3},
    {"topic_name": "TECH_CASE_ANALYSIS", "demand": 6.0, "longevity": 6.5, "personal_fit": 7.5, "moat": 5.5, "platform_fit": 7.5, "novelty": 6.0, "builder_bonus": 0.5, "empty_field_bonus": 0.0},
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    today = date.today()
    try:
        for t in TOPICS:
            opp = calc_opportunity_score(
                demand=t["demand"], longevity=t["longevity"],
                personal_fit=t["personal_fit"], moat=t["moat"],
                platform_fit=t["platform_fit"], novelty=t["novelty"],
                builder_bonus=t["builder_bonus"], empty_field_bonus=t["empty_field_bonus"],
            )
            upsert_topic_daily_score(
                db, topic_name=t["topic_name"], score_date=today,
                demand_score=t["demand"], longevity_score=t["longevity"],
                personal_fit_score=t["personal_fit"], moat_score=t["moat"],
                platform_fit_score=t["platform_fit"], novelty_score=t["novelty"],
                builder_bonus=t["builder_bonus"], empty_field_bonus=t["empty_field_bonus"],
                opportunity_score=opp,
            )
        print(f"Seeded {len(TOPICS)} topic scores for {today}.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
