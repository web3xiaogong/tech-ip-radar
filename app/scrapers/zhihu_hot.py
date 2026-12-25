"""Zhihu hot questions scraper for tech topics."""
import logging
from typing import List, Dict

import httpx

logger = logging.getLogger(__name__)

# Zhihu hot list API (public)
ZHIHU_HOT_API = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total"

# Tech-related keywords to filter
TECH_KEYWORDS = [
    "AI", "人工智能", "自动化", "编程", "开发", "技术", "算法",
    "机器学习", "深度学习", "Agent", "LLM", "大模型", "GPT",
    "开源", "架构", "效率", "工具", "数据", "Python", "系统",
    "创业", "产品", "SaaS", "量化", "区块链", "Web3",
]


async def fetch_zhihu_hot(limit: int = 20) -> List[Dict]:
    """Fetch tech-related hot questions from Zhihu.
    Returns list of dicts matching RawContentCreate schema.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=30, headers=headers) as client:
            resp = await client.get(ZHIHU_HOT_API, params={"limit": 50})
            resp.raise_for_status()
            data = resp.json()

        results = []
        for item in data.get("data", []):
            target = item.get("target", {})
            title = target.get("title", "")

            # Filter for tech-related content
            if not any(kw.lower() in title.lower() for kw in TECH_KEYWORDS):
                continue

            results.append({
                "source": "zhihu",
                "external_id": f"zh_{target.get('id', '')}",
                "title": title,
                "body_text": target.get("excerpt", ""),
                "author": target.get("author", {}).get("name", ""),
                "url": f"https://www.zhihu.com/question/{target.get('id', '')}",
                "content_type": "article",
                "tags": _extract_tags(title),
                "metrics": {
                    "followers": target.get("follower_count", 0),
                    "answers": target.get("answer_count", 0),
                    "heat": item.get("detail_text", "0").replace("万热度", "0000").replace("热度", ""),
                },
            })

            if len(results) >= limit:
                break

        logger.info(f"Fetched {len(results)} tech hot questions from Zhihu")
        return results

    except Exception as e:
        logger.error(f"Zhihu hot fetch failed: {e}")
        return []


def _extract_tags(title: str) -> List[str]:
    """Extract tech tags from title."""
    tags = []
    for kw in TECH_KEYWORDS:
        if kw.lower() in title.lower():
            tags.append(kw)
    return tags[:5]
