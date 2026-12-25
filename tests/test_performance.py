"""Tests for performance tracking and stage auto-transition."""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db.session import Base, engine


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield


client = TestClient(app)


def test_record_performance():
    # First create a content idea
    r = client.post("/content-ideas/generate", json={
        "topic_name": "AI_AGENT",
        "audience_id": "AI_AUTOMATION_BUILDER",
    })
    assert r.status_code == 200
    idea_id = r.json()[0]["id"]

    # Record performance
    r = client.post("/performance", json={
        "content_idea_id": idea_id,
        "platform": "zhihu",
        "views": 1500,
        "likes": 45,
        "comments": 12,
        "shares": 5,
        "follow_conversion_rate": 0.02,
    })
    assert r.status_code == 200
    assert r.json()["views"] == 1500


def test_performance_summary():
    r = client.get("/performance/summary")
    assert r.status_code == 200
    data = r.json()
    assert "total_views" in data
    assert "platform_breakdown" in data


def test_stage_transition_check():
    r = client.post("/performance/check-stage-transition")
    assert r.status_code == 200
    data = r.json()
    assert "current_stage" in data
    assert "should_transition" in data
    assert "metrics" in data
