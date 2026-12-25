"""Daily ingestion job - collect data from configured sources."""
import logging
from datetime import datetime

from app.db.session import SessionLocal
from app.db.models import RawContentItem
from app.scrapers.github_trending import fetch_trending_repos
from app.scrapers.zhihu_hot import fetch_zhihu_hot
from app.scrapers.x_tech import fetch_x_tech_posts

logger = logging.getLogger(__name__)


async def run_daily_ingest():
    """Collect data from all configured sources and save to DB."""
    logger.info(f"Daily ingest job started at {datetime.now()}")

    all_items = []

    # GitHub trending
    github_repos = await fetch_trending_repos(limit=20)
    all_items.extend(github_repos)

    # Zhihu hot tech questions
    zhihu_items = await fetch_zhihu_hot(limit=20)
    all_items.extend(zhihu_items)

    # X/Twitter (placeholder)
    x_posts = await fetch_x_tech_posts(limit=20)
    all_items.extend(x_posts)

    # Save to DB (skip duplicates)
    db = SessionLocal()
    saved_count = 0
    try:
        for item_data in all_items:
            existing = db.query(RawContentItem).filter(
                RawContentItem.external_id == item_data["external_id"]
            ).first()
            if existing:
                continue
            db_item = RawContentItem(
                source=item_data["source"],
                external_id=item_data["external_id"],
                title=item_data["title"],
                body_text=item_data.get("body_text", ""),
                author=item_data.get("author"),
                url=item_data.get("url"),
                content_type=item_data.get("content_type", "article"),
                tags=item_data.get("tags", []),
                metrics=item_data.get("metrics", {}),
            )
            db.add(db_item)
            saved_count += 1
        db.commit()
        logger.info(f"Daily ingest completed: {saved_count} new items saved from {len(all_items)} total fetched")
    except Exception as e:
        db.rollback()
        logger.error(f"Daily ingest DB save failed: {e}")
    finally:
        db.close()
