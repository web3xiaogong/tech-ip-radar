"""GitHub trending repos scraper using public web page."""
import logging
import re
from typing import List, Dict

import httpx

logger = logging.getLogger(__name__)

GITHUB_TRENDING_URL = "https://github.com/trending"
GITHUB_API_URL = "https://api.github.com"


async def fetch_trending_repos(language: str = "", since: str = "daily", limit: int = 20) -> List[Dict]:
    """Fetch trending repos from GitHub API search (stars gained recently).
    Returns list of dicts with: name, description, url, stars, language, topics.
    """
    # Use GitHub search API to find recently created/starred repos
    query_parts = ["stars:>50", "pushed:>2026-03-01"]
    if language:
        query_parts.append(f"language:{language}")

    query = " ".join(query_parts)
    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": limit,
    }

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(f"{GITHUB_API_URL}/search/repositories", params=params)
            resp.raise_for_status()
            data = resp.json()

        repos = []
        for item in data.get("items", [])[:limit]:
            repos.append({
                "source": "github",
                "external_id": f"gh_{item['full_name'].replace('/', '_')}",
                "title": f"{item['full_name']} - {item.get('description', 'No description')}"[:500],
                "body_text": item.get("description", "") or "",
                "author": item.get("owner", {}).get("login", ""),
                "url": item.get("html_url", ""),
                "content_type": "repo",
                "tags": item.get("topics", []) + ([item["language"]] if item.get("language") else []),
                "metrics": {
                    "stars": item.get("stargazers_count", 0),
                    "forks": item.get("forks_count", 0),
                    "watchers": item.get("watchers_count", 0),
                },
            })
        logger.info(f"Fetched {len(repos)} trending repos from GitHub")
        return repos

    except Exception as e:
        logger.error(f"GitHub trending fetch failed: {e}")
        return []
