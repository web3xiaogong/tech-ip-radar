"""End-to-end API tests."""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db.session import Base, engine


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield


client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ingest_and_get():
    data = {
        "source": "internal_log",
        "external_id": "test_001",
        "title": "Test Project",
        "body_text": "A test project for automated research",
        "content_type": "log",
        "tags": ["test", "automation"],
    }
    r = client.post("/ingest/raw-content", json=data)
    assert r.status_code == 200
    item_id = r.json()["id"]

    r = client.get(f"/ingest/raw-content/{item_id}")
    assert r.status_code == 200
    assert r.json()["title"] == "Test Project"


def test_topic_normalize():
    data = {
        "source": "internal_log",
        "external_id": "test_topic_001",
        "title": "AI Agent 自动化工作流设计",
        "body_text": "多智能体架构的工作流自动化",
        "content_type": "log",
        "tags": ["agent", "automation"],
    }
    r = client.post("/ingest/raw-content", json=data)
    content_id = r.json()["id"]

    r = client.post(f"/topics/normalize/{content_id}")
    assert r.status_code == 200
    assert r.json()["primary_topic"] in ["AI_AGENT", "AI_AUTOMATION"]


def test_stage_get_and_update():
    r = client.get("/radar/stage")
    assert r.status_code == 200

    r = client.put("/radar/stage", json={"stage": "STAGE_2"})
    assert r.status_code == 200
    assert r.json()["current_stage"] == "STAGE_2"

    # Reset
    client.put("/radar/stage", json={"stage": "STAGE_1"})


def test_generate_content_ideas():
    r = client.post("/content-ideas/generate", json={
        "topic_name": "AI_AGENT",
        "audience_id": "AI_AUTOMATION_BUILDER",
    })
    assert r.status_code == 200
    ideas = r.json()
    assert len(ideas) >= 2  # STAGE_1: L1 + L2 (no L3)
    angle_types = {i["angle_type"] for i in ideas}
    assert "search" in angle_types


def test_invalid_stage():
    r = client.put("/radar/stage", json={"stage": "INVALID"})
    assert r.status_code == 400
