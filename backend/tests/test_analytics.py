from fastapi.testclient import TestClient

from app.main import create_app

record = {
    "type": "Restricted zone entry",
    "severity": "High",
    "zone_id": "gate",
    "zone_name": "Gate",
    "source": "Trial",
    "camera_id": "default",
    "confidence": 0.85,
    "description": "review",
}


def test_summary(tmp_path):
    c = TestClient(create_app(tmp_path))
    assert c.get("/api/analytics?days=0").status_code == 422
    assert c.get("/api/analytics?end=2999-01-01").status_code == 422
    assert c.get("/api/analytics").json()["total"] == 0
    for status in ("Open", "Reviewed", "Dismissed"):
        r = c.post("/api/incidents", json=record).json()
        c.patch("/api/incidents/" + r["id"], json={"status": status})
    stats = c.get("/api/analytics?days=14").json()
    assert len(stats["daily"]) == 14 and stats["daily"][-1]["zones"] == 2
    assert stats["weekly"][-1]["total"] == 2
    assert stats["total"] == 2 and stats["dismissed"] == 1 and stats["reviewed"] == 1
    assert stats["cameras"] == {"Browser webcam": 2}
    assert c.get("/api/analytics?zone_id=other").json()["total"] == 0


def test_reports(tmp_path):
    c = TestClient(create_app(tmp_path))
    incident = c.post("/api/incidents", json=record | {"source": "=1+1"}).json()
    url = "/api/reports/export?kind="
    assert c.get(url + "zone&format=csv").status_code == 422
    for kind in (
        "daily",
        "weekly",
        "incident",
        "camera&camera_id=default",
        "zone&zone_id=gate",
    ):
        response = c.get(url + kind + "&format=csv")
        assert incident["id"] in response.text and "'=1+1" in response.text
        assert c.get(url + kind + "&format=pdf").content.startswith(b"%PDF-")
    assert len(c.get("/api/reports").json()) == 10


def test_history_window_matches_export(tmp_path):
    c = TestClient(create_app(tmp_path))
    c.post("/api/incidents", json=record).raise_for_status()
    data = c.get("/api/dashboard/stats?end=2000-02-29&days=7").json()
    assert data["distribution"] == {} and data["compliance"] is None
    assert data["trend"][-1]["day"] == "2000-02-29"
    assert c.get("/api/dashboard/stats?end=2999-01-01").status_code == 422
