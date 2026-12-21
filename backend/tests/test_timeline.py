from fastapi.testclient import TestClient

from app.main import create_app
from app.schemas import Incident
from app.storage.repository import Repository, now


def test_chronological_evidence_and_review_counts(tmp_path):
    repo = Repository(tmp_path)
    c = TestClient(create_app(tmp_path))
    for key in ("clip", "other"):
        repo.start_session(
            {"id": key, "camera": "upload", "source": "test.avi", "started": now()}
        )
    base = Incident(
        type="Restricted zone entry",
        severity="High",
        source="test.avi",
        session_id="clip",
        worker_id=2,
        confidence=0.8,
        description="Check gate",
        zone_name="Gate",
    )

    def add(key, t):
        return repo.add(
            base.model_copy(update={"session_id": key, "offset": t}), b"jpeg"
        )

    last = add("clip", 42)
    add("other", 2)
    first = add("clip", 0)
    second = add("clip", 0)
    c.post("/api/incidents", json=base.model_dump()).raise_for_status()
    url = "/api/sessions/clip/timeline"
    data = c.get(url + "?limit=2").json()
    assert [r["id"] for r in data["items"]] == [first["id"], second["id"]]
    assert data["summary"] == {"total": 3, "pending": 3, "high_open": 3, "tracks": 1}
    assert c.get(url + "?offset=2").json()["items"][0]["id"] == last["id"]
    c.patch(
        "/api/incidents/" + first["id"], json={"status": "Dismissed"}
    ).raise_for_status()
    data = c.get(url + "?open_only=true").json()
    assert (
        data["summary"]["pending"]
        == data["summary"]["high_open"]
        == len(data["items"])
        == 2
    )
    assert len(c.get(url).json()["items"]) == 3
    assert c.get(url + "?limit=101").status_code == 422
    assert c.get("/api/sessions/absent/timeline").status_code == 404
    assert c.get("/api/sessions/invalid!/timeline").status_code == 422
