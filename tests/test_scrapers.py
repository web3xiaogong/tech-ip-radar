"""Tests for data scrapers."""
import pytest
from unittest.mock import patch, AsyncMock, MagicMock


@pytest.mark.asyncio
async def test_github_trending_returns_list():
    """GitHub scraper should return list of dicts."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "items": [
            {
                "full_name": "test/repo",
                "description": "A test repo",
                "owner": {"login": "test"},
                "html_url": "https://github.com/test/repo",
                "topics": ["ai", "agent"],
                "language": "Python",
                "stargazers_count": 100,
                "forks_count": 10,
                "watchers_count": 50,
            }
        ]
    }
    mock_response.raise_for_status = MagicMock()

    with patch("app.scrapers.github_trending.httpx.AsyncClient") as mock_client:
        mock_instance = AsyncMock()
        mock_instance.get.return_value = mock_response
        mock_instance.__aenter__ = AsyncMock(return_value=mock_instance)
        mock_instance.__aexit__ = AsyncMock(return_value=False)
        mock_client.return_value = mock_instance

        from app.scrapers.github_trending import fetch_trending_repos
        repos = await fetch_trending_repos(limit=5)
        assert isinstance(repos, list)
        if repos:
            assert repos[0]["source"] == "github"
            assert "title" in repos[0]


@pytest.mark.asyncio
async def test_github_trending_handles_error():
    """Should return empty list on error."""
    with patch("app.scrapers.github_trending.httpx.AsyncClient") as mock_client:
        mock_instance = AsyncMock()
        mock_instance.get.side_effect = Exception("Network error")
        mock_instance.__aenter__ = AsyncMock(return_value=mock_instance)
        mock_instance.__aexit__ = AsyncMock(return_value=False)
        mock_client.return_value = mock_instance

        from app.scrapers.github_trending import fetch_trending_repos
        repos = await fetch_trending_repos()
        assert repos == []


@pytest.mark.asyncio
async def test_x_tech_returns_empty():
    """X scraper should return empty list (placeholder)."""
    from app.scrapers.x_tech import fetch_x_tech_posts
    posts = await fetch_x_tech_posts()
    assert posts == []
