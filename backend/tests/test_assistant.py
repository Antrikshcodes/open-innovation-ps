import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def test_compliance_needs_no_incident_rows(tmp_path, monkeypatch):
    from app.services.assistant import facts, Intent
    from app.storage.repository import Repository

    repo = Repository(tmp_path)
    for method in ("stats", "records"):
        monkeypatch.setattr(repo, method, lambda *args: pytest.fail("unexpected incident query"))
    query = Intent(topic="compliance", days=1)
    repo.observe(0, 0, 5)
    assert "unknown" in facts(repo, query)["answer"]
    repo.observe(3, 1, 2)
    result = facts(repo, query)
    assert result["answer"].startswith("75.0% of 4 assessed")
    assert not result["references"] and result["start"] == result["end"]


class Reply:
    def __init__(self, topic):
        self.topic = topic

    def raise_for_status(self):
        pass

    def json(self):
        return {
            "status": "completed",
            "output": [
                {
                    "type": "message",
                    "content": [
                        {
                            "type": "output_text",
                            "text": json.dumps({"topic": self.topic, "days": 1}),
                        }
                    ],
                }
            ],
        }


@pytest.mark.parametrize(
    "topic",
    [
        "summary",
        "camera",
        "categories",
        "zone",
        "helmet",
        "latest",
        "compliance",
        "unsupported",
        "unexpected",
    ],
)
def test_assistant(tmp_path, monkeypatch, topic):
    api = TestClient(create_app(tmp_path))
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    path = "/api/assistant"
    body = {"question": "How many reports today?"}
    assert api.post(path, json=body).status_code == 503
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")

    def respond(url, **kwargs):
        assert "private gate" not in str(kwargs["json"])
        assert not kwargs["json"]["store"]
        return Reply(topic)

    monkeypatch.setattr(httpx, "post", respond)
    item = api.post(
        "/api/incidents",
        json={
            "type": "Helmet not detected",
            "confidence": 0.75,
            "severity": "High",
            "source": "private gate",
            "description": "test",
        },
    ).json()
    result = api.post(path, json=body)
    if topic == "unexpected":
        assert result.status_code == 502
    elif topic in ("compliance", "unsupported", "zone"):
        assert result.json()["references"] == []
    else:
        assert result.json()["references"][0]["id"] == item["id"]
    assert "test-only" not in result.text


def test_local_questions_without_provider(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    api = TestClient(create_app(tmp_path))
    path = "/api/assistant/facts"
    assert api.post(path, json={"topic": "arbitrary", "days": 7}).status_code == 422
    assert api.post(path, json={"topic": "summary", "days": 10}).status_code == 422
    assert (
        "No non-dismissed"
        in api.post(path, json={"topic": "summary", "days": 1}).json()["answer"]
    )
