import base64
from hashlib import sha256

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.config import DIGEST, LIMIT, WEIGHTS
from app.detection.model import Detection, Detector
from app.detection.tracking import Tracker
from app.main import create_app
from app.services.media import decode_frame, sample_video

person = Detection("person", 0.9, (10, 10, 125, 210))
helmet = Detection("helmet", 0.83, (40, 10, 80, 40))
vest = Detection("vest", 0.87, (20, 55, 110, 135))
missing = Detection("no_helmet", 0.81, helmet.box)
bare = Detection("no_vest", 0.83, vest.box)
incident = {
    "type": "Helmet not detected",
    "source": "Gate B",
    "confidence": 0.8,
    "severity": "High",
    "description": "Review needed",
}
camera = {"name": "West gate", "location": "Entry", "device_id": "device-a"}
frame = np.zeros((240, 320, 3), np.uint8)


class FixtureModel:
    def status(self):
        return {"state": "ready", "device": "cpu", "error": None}

    def load(self):
        pass

    def predict(self, image):
        assert image.shape == frame.shape
        return [person, missing, vest]


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path, FixtureModel())) as test:
        yield test


def test_health_and_empty_stats(client):
    assert client.get("/health").json()["status"] == "online"
    data = client.get("/api/dashboard/stats?days=30").json()
    assert data["compliance"] is None and data["workers"] == data["total"] == 0
    assert len(data["trend"]) == 30
    assert client.get("/api/dashboard/stats?days=91").status_code == 422
    assert client.post("/api/model/load").status_code == 200
    assert (
        client.get("/health", headers={"origin": "https://invalid.example"}).status_code
        == 403
    )


@pytest.mark.parametrize(
    "change",
    [
        {"type": "person"},
        {"confidence": 1.1},
        {"confidence": -1},
        {"source": " "},
        {"bbox": [3, 4, 2, 1]},
        {"evidence": "../../private"},
    ],
)
def test_validation(client, change):
    assert client.post("/api/incidents", json=incident | change).status_code == 422


def test_review_and_filter(client, tmp_path):
    record = client.post("/api/incidents", json=incident).json()
    url = "/api/incidents/" + record["id"]
    assert client.get(url).json() == record
    assert client.get(url + "/evidence").status_code == 404
    assert client.patch(url, json={"status": "Other"}).status_code == 422
    assert client.patch(url, json={"status": "Reviewed"}).json()["status"] == "Reviewed"
    assert (
        client.get(
            "/api/incidents?q=GATE&status=Reviewed&severity=High&type=Helmet%20not%20detected"
        ).json()["total"]
        == 1
    )
    assert client.get("/api/incidents?status=Open").json()["total"] == 0
    assert client.get("/api/incidents/unknown").status_code == 404
    assert TestClient(create_app(tmp_path)).get(url).json()["status"] == "Reviewed"
    client.patch(url, json={"status": "Dismissed"})
    assert client.get("/api/dashboard/stats").json()["distribution"] == {}


def test_cameras_and_socket(client):
    saved = client.post("/api/cameras", json=camera).json()
    assert client.post("/api/cameras", json=camera).status_code == 409
    url = "/api/cameras/" + saved["id"]
    with client.websocket_connect("/ws/monitor?camera=" + saved["id"]) as ws:
        assert ws.receive_json()["ready"]
        assert client.get("/api/cameras").json()[0]["status"] == "Live"
        assert client.delete(url).status_code == 409
        for _ in range(5):
            ws.send_bytes(cv2.imencode(".jpg", frame)[1].tobytes())
            response = ws.receive_json()
            if response["incidents"]:
                assert all(
                    r["timestamp"] == response["timestamp"]
                    for r in response["incidents"]
                )
        assert response["count"] == 1
        assert response["workers"][0]["state"] == "violation"
        assert client.get("/api/dashboard/stats").json()["workers"] == 1
        ws.send_bytes(b"garbage")
        assert "error" in ws.receive_json()
    assert client.get("/api/dashboard/stats").json()["sessions"] == 0
    assert client.delete(url).status_code == 204
    assert client.delete(url).status_code == 404


@pytest.mark.parametrize(
    "hits",
    [
        [person],
        [person, missing, helmet],
        [person, Detection("no_helmet", 0.64, helmet.box)],
        [person, Detection("person", 0.8, (12, 12, 123, 211)), missing],
        [person, Detection("no_helmet", 0.94, (10, 125, 45, 161))],
    ],
)
def test_ambiguous_is_unknown(hits):
    tracker = Tracker()
    for _ in range(6):
        for row in tracker.update(hits):
            assert row["state"] == "uncertain"
            assert not row["alerts"]


def test_continuous_episode_and_recovery():
    tracker = Tracker()

    def feed(*hits):
        return tracker.update([person, *hits])[0]

    for i in range(12):
        assert feed(missing, bare)["alerts"] == (["helmet", "vest"] if i == 2 else [])
    tracker.update([])
    for _ in range(5):
        assert not feed(missing, bare)["alerts"]
    for _ in range(3):
        recovered = feed(helmet, vest)
    assert recovered["state"] == "compliant"
    assert sum(len(feed(missing, vest)["alerts"]) for _ in range(6)) == 1


def test_upload(client, tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.media.FPS", 2)
    path = tmp_path / "clip.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (320, 240))
    assert writer.isOpened()
    for _ in range(20):
        writer.write(frame)
    writer.release()
    assert [t for _, t, _ in sample_video(path)] == [0, 0.5, 1, 1.5]
    response = client.post(
        "/api/video/analyze",
        files={"file": ("gate.avi", path.read_bytes(), "video/x-msvideo")},
    )
    assert response.status_code == 202
    report = client.get("/api/video/" + response.json()["id"]).json()
    assert (
        client.get("/api/video/" + response.json()["id"] + "?after=4").json()["latest"]
        is None
    )
    assert (
        report["state"] == "complete"
        and report["progress"] == 100
        and report["samples"] == 4
    )
    assert report["summary"] == {
        "workers": 4,
        "helmets": 0,
        "vests": 4,
        "compliant": 0,
        "violation": 2,
        "uncertain": 2,
    }
    assert decode_frame(base64.b64decode(report["latest"]["preview"])).any()
    summary = client.get("/api/dashboard/stats").json()
    assert summary["compliance"] == 0 and summary["uncertain"] == 2
    assert summary["total"] == summary["pending"] == 1
    row = summary["recent"][0]
    assert row["worker_id"] == 1 and row["confidence"] == missing.score
    assert "no-hardhat on track W1" in row["description"]
    assert "81.0%, 81.0%, 81.0%" in row["description"]
    assert row["bbox"] == list(person.box) and row["offset"] == 1
    assert decode_frame(client.get(row["evidence"]).content).any()
    assert not list(tmp_path.glob("upload-*"))


def test_bad_video_cleanup(client, tmp_path):
    url = "/api/video/analyze"
    assert (
        client.post(url, headers={"content-length": str(LIMIT + 100000)}).status_code
        == 413
    )
    assert (
        client.post(url, files={"file": ("a.txt", b"123", "text/plain")}).status_code
        == 415
    )
    assert (
        client.post(url, files={"file": ("a.mp4", b"", "video/mp4")}).status_code == 413
    )
    job = client.post(
        url, files={"file": ("a.mp4", b"0000ftypbroken", "video/mp4")}
    ).json()
    assert client.get("/api/video/" + job["id"]).json()["state"] == "failed"
    assert not list(tmp_path.glob("upload-*"))
    with pytest.raises(ValueError):
        decode_frame(b"0" * 2000001)


def test_missing_model(tmp_path, monkeypatch):
    monkeypatch.setattr("app.detection.model.WEIGHTS", tmp_path / "none.pt")
    client = TestClient(create_app(tmp_path))
    assert client.post("/api/model/load").status_code == 503
    with client.websocket_connect("/ws/monitor") as ws:
        assert "missing" in ws.receive_json()["error"]


@pytest.mark.skipif(
    not WEIGHTS.exists(), reason="Run python download_model.py for real inference"
)
def test_checkpoint():
    assert sha256(WEIGHTS.read_bytes()).hexdigest() == DIGEST
    model = Detector()
    assert isinstance(model.predict(frame), list)
    loaded = model.net
    model.load()
    assert model.net is loaded


@pytest.mark.parametrize(
    "name,content",
    [
        ("fake.mp4", b"#EXTM3U"),
        ("fake.avi", b"RIFF0000WAVE"),
        ("fake.webm", b"not a video"),
    ],
)
def test_header_mismatch(client, name, content):
    response = client.post(
        "/api/video/analyze", files={"file": (name, content, "video/mp4")}
    )
    assert response.status_code == 415


def test_job_limits_and_cancellation(tmp_path):
    from app.services.media import Sessions
    from app.storage.repository import Repository

    sessions = Sessions(Repository(tmp_path), FixtureModel())
    job = sessions.reserve("one")
    with pytest.raises(ValueError, match="Another video"):
        sessions.reserve("two")
    path = tmp_path / "upload-cancel.avi"
    path.touch()
    sessions.jobs[job]["cancel"] = True
    sessions.video(job, path)
    assert not path.exists()
    assert sessions.jobs[job]["state"] == "cancelled"
    assert not sessions.snapshot()
    for i in range(10):
        key = sessions.reserve(str(i))
        sessions.jobs[key]["state"] = "complete"
    assert len(sessions.jobs) == 8 and job not in sessions.jobs


def test_known_samples_exclude_uncertainty(tmp_path):
    from app.storage.repository import Repository

    repo = Repository(tmp_path)
    repo.observe(3, 1, 11)
    repo.observe(1, 0, 2)
    stats = repo.stats(7)
    assert stats["compliance"] == 80 and stats["uncertain"] == 13
    assert stats["trend"][-2]["compliance"] is None
    assert stats["trend"][-1]["compliance"] == 80


def test_failed_record_does_not_leave_evidence(tmp_path, monkeypatch):
    from app.schemas import Incident
    from app.storage.repository import Repository

    repo = Repository(tmp_path)

    def fail():
        raise OSError("Database unavailable")

    monkeypatch.setattr(repo, "connection", fail)
    with pytest.raises(OSError):
        repo.add(Incident(**incident), b"test evidence")
    assert not list(tmp_path.glob("*.jpg"))


def test_review_history_and_track_filters(client):
    entry = client.post(
        "/api/incidents",
        json=incident
        | {
            "camera_id": "default",
            "session_id": "sample",
            "worker_id": 7,
            "zone_id": "west",
        },
    ).json()
    path = "/api/incidents/" + entry["id"]
    assert (
        client.get(
            "/api/incidents?zone_id=west&session_id=sample&worker_id=7&camera_id=default"
        ).json()["total"]
        == 1
    )
    assert client.get("/api/incidents?zone_id=east").json()["total"] == 0
    assert (
        client.patch(
            path, json={"status": "Acknowledged", "notes": "Supervisor notified"}
        ).status_code
        == 200
    )
    assert client.patch(path, json={"status": "Resolved"}).status_code == 422
    result = client.patch(
        path, json={"status": "Resolved", "resolution": "Checked footage"}
    ).json()
    assert (
        result["resolved_at"] and result["reviews"][1]["notes"] == "Supervisor notified"
    )
    assert client.patch(path, json={"status": "Open"}).json()["resolved_at"] is None


def test_upgrade_old_database(tmp_path):
    import sqlite3

    from app.storage.repository import Repository

    with sqlite3.connect(tmp_path / "siteguard.sqlite") as db:
        db.execute(
            "CREATE TABLE incidents(id TEXT PRIMARY KEY,timestamp TEXT,source TEXT,type TEXT,confidence REAL,severity TEXT,description TEXT,bbox TEXT,offset REAL,status TEXT,evidence TEXT)"
        )
        db.execute("INSERT INTO incidents(id,status,bbox) VALUES('old','Open','null')")
    assert Repository(tmp_path).get("old")["zone_id"] is None
    assert Repository(tmp_path).get("old")["status"] == "Open"


def test_live_context(tmp_path):
    class Equipment(FixtureModel):
        def predict(self, image):
            return [
                person,
                helmet,
                vest,
                Detection("Excavator", 0.91, (126, 50, 300, 200)),
            ]

    api = TestClient(create_app(tmp_path, Equipment()))
    zone = api.post(
        "/api/zones",
        json={
            "camera_id": "default",
            "name": "Gate",
            "points": [[0, 0], [1, 0], [1, 1], [0, 1]],
        },
    ).json()
    with api.websocket_connect("/ws/monitor?threshold=0.02") as ws:
        key = ws.receive_json()["session"]
        for _ in range(5):
            ws.send_bytes(cv2.imencode(".jpg", frame)[1].tobytes())
            result = ws.receive_json()
        assert result["count"] == 2
        assert result["machinery"][0]["label"] == "Excavator"
        assert result["workers"][0]["zones"] == [zone["id"]]
        assert api.get("/api/sessions").json()["active"][0]["count"] == 2
        ws.send_bytes(b"end")
        ws.receive_json()
    record = api.get("/api/sessions").json()["history"][0]
    assert record["ended"] and record["id"] == key and record["incidents"] == 2
    rows = api.get("/api/incidents?session_id=" + key).json()["items"]
    assert {r["type"] for r in rows} == {
        "Restricted zone entry",
        "Potential proximity risk",
    }
    assert all(r["evidence"] and r["worker_id"] == 1 for r in rows)


def test_event_socket(client):
    with client.websocket_connect("/ws/events") as events:
        assert events.receive_json()["changes"] == []
        record = client.post("/api/incidents", json=incident).json()
        client.patch("/api/incidents/" + record["id"], json={"status": "Acknowledged"})
        changes = events.receive_json()["changes"]
        assert [e["kind"] for e in changes] == ["created", "updated"]
        assert changes[-1]["incident"]["status"] == "Acknowledged"
    with client.websocket_connect("/ws/events") as events:
        assert events.receive_json()["changes"] == []


def test_confidence_policy(monkeypatch):
    from app.config import confidence

    monkeypatch.setenv("SITEGUARD_NEGATIVE_CONF", "nan")
    with pytest.raises(RuntimeError):
        confidence("NEGATIVE_CONF", 0.65, 0.65)
    monkeypatch.setattr("app.detection.tracking.NEGATIVE_CONF", 0.9)
    t = Tracker()
    for _ in range(4):
        assert not t.update([person, missing])[0]["alerts"]
    monkeypatch.setattr("app.detection.tracking.PERSON_CONF", 0.95)
    assert not t.update([person])


def test_two_streams_disconnect_restart_and_protocol(client):
    saved = client.post("/api/cameras", json=camera).json()
    with client.websocket_connect("/ws/monitor") as first:
        first_id = first.receive_json()["session"]
        with client.websocket_connect("/ws/monitor") as duplicate:
            assert "already in use" in duplicate.receive_json()["error"]
        with client.websocket_connect("/ws/monitor?camera=" + saved["id"]) as second:
            assert second.receive_json()["ready"]
            assert len(client.get("/api/sessions").json()["active"]) == 2
            second.send_text("hello")
            assert "binary" in second.receive_json()["error"]
    assert not client.get("/api/sessions").json()["active"]
    with client.websocket_connect("/ws/monitor") as fresh:
        assert fresh.receive_json()["session"] != first_id
    assert all(s["ended"] for s in client.get("/api/sessions").json()["history"])


def test_job_resume_cancel_and_cleanup(tmp_path):
    from app.services.media import Sessions
    from app.storage.repository import Repository

    sessions = Sessions(Repository(tmp_path), FixtureModel())
    key = sessions.reserve("file.avi")
    assert sessions.current_job()["id"] == key
    assert "latest" not in sessions.current_job()
    with pytest.raises(ValueError):
        sessions.reserve("other.avi")
    path = tmp_path / "upload-data.avi"
    path.touch()
    sessions.jobs[key]["cancel"] = True
    sessions.video(key, path)
    assert not path.exists() and sessions.current_job() is None
    assert not sessions.snapshot()


@pytest.mark.parametrize("shape", [(1920, 1080), (720, 1280), (3840, 2160)])
def test_normalized_video_resolution(shape, tmp_path):
    from app.detection.pipeline import Pipeline
    from app.storage.repository import Repository

    class Empty:
        def predict(self, frame):
            return []

    w, h = shape
    data = Pipeline(Empty(), Repository(tmp_path), "test").process(
        np.zeros((h, w, 3), np.uint8)
    )
    assert max(data["width"], data["height"]) == 1280
    assert data["width"] / data["height"] == pytest.approx(w / h, rel=0.002)
    assert not data["incidents"]


def test_person_only_fallback_avoids_double_counting(monkeypatch):
    detector = Detector()
    detector.engine = "torch"
    detector.net = object()
    detector.labels = {4: "helmet"}
    detector.people = object()
    calls = []
    primary = [helmet]

    def infer(net, labels, image, classes=None):
        calls.append(net)
        if net is detector.net:
            return primary
        assert classes == [0] and labels == {0: "person"}
        return [person]

    monkeypatch.setattr(detector, "_predict", infer)
    assert detector.predict(frame) == [helmet, person]
    primary.append(person)
    assert detector.predict(frame) == [helmet, person]
    assert calls == [detector.net, detector.people, detector.net]


def test_native_runtime_failure_isolated(tmp_path, monkeypatch):
    from app.detection import model

    path = tmp_path / "unit.pt"
    path.write_bytes(b"unused")
    monkeypatch.setattr(model, "ENGINE", "torch")
    monkeypatch.setattr(model, "WEIGHTS", path)
    monkeypatch.setattr(model, "DIGEST", sha256(path.read_bytes()).hexdigest())
    monkeypatch.setattr(model, "runtime_available", lambda: False)
    client = TestClient(create_app(tmp_path))
    assert client.post("/api/model/load").status_code == 503
    status = client.get("/health").json()["model"]
    assert status["state"] == "error" and "PyTorch failed" in status["error"]
