from fastapi.testclient import TestClient

from app.main import create_app
from app.services.demo import Rehearsal


class Model:
    def status(self):
        return {"state": "ready"}

    def load(self):
        pass


def test_demo_rotates_independent_stores_only_when_idle(tmp_path, monkeypatch):
    normal = TestClient(create_app(tmp_path / "normal", Model()))
    camera = dict(name="Normal", location="Site", device_id="dev")
    normal.post("/api/cameras", json=camera).raise_for_status()
    assert normal.post("/api/demo/reset").status_code == 404
    monkeypatch.setenv("OPENAI_API_KEY", "unused")
    monkeypatch.setenv("SITEGUARD_STORAGE", "supabase")
    with TestClient(Rehearsal(create_app, Model(), tmp_path / "demos")) as c:
        health = c.get("/health").json()
        assert health["demo"] and not health["assistant"]
        assert c.post("/api/assistant", json={"question": "test"}).status_code == 403
        assert not c.get("/api/cameras").json()
        c.post("/api/cameras", json=camera).raise_for_status()
        with c.websocket_connect("/ws/monitor") as ws:
            assert ws.receive_json()["ready"]
            assert c.post("/api/demo/reset").status_code == 409
        assert (
            c.post(
                "/api/demo/reset", headers={"origin": "https://invalid.example"}
            ).status_code
            == 403
        )
        c.post("/api/demo/reset").raise_for_status()
        assert not c.get("/api/cameras").json()
    assert len(list((tmp_path / "demos").glob("*/siteguard.sqlite"))) == 2
    assert normal.get("/api/cameras").json()[0]["name"] == "Normal"


def test_reel_exclusive_and_verified(tmp_path):
    normal = TestClient(create_app(tmp_path / "normal", Model()))
    assert normal.post("/api/demo/analyze").status_code == 404
    demo = Rehearsal(create_app, Model(), tmp_path / "demos")
    demo.sample = tmp_path / "sample.avi"
    c = TestClient(demo)
    assert c.post("/api/demo/analyze").status_code == 409
    demo.sample.write_bytes(b"unexpected")
    demo.sample.with_suffix(".sha256").write_text("mismatch")
    assert c.post("/api/demo/analyze").status_code == 409
    assert c.get("/api/video/current").json() is None
    assert not c.get("/api/zones").json()


def test_scene_cut_keeps_unique_track_ids(tmp_path):
    import numpy as np

    from app.detection.model import Detection
    from app.detection.pipeline import Pipeline
    from app.storage.repository import Repository

    class Fixed(Model):
        def predict(self, frame):
            return [
                Detection("person", 0.9, (5, 5, 65, 90)),
                Detection("no_helmet", 0.8, (20, 7, 40, 22)),
            ]

    pipeline = Pipeline(Fixed(), Repository(tmp_path), "reel")

    def process():
        return pipeline.process(np.zeros((100, 100, 3), np.uint8))

    assert process()["workers"][0]["track"] == 1
    assert process()["workers"][0]["helmet"]["samples"] == 2
    pipeline.cut()
    after = process()
    assert not after["incidents"] and after["workers"][0]["track"] == 2
    assert after["workers"][0]["helmet"]["samples"] == 1
    process()
    assert process()["incidents"][0]["worker_id"] == 2


def test_reset_retires_all_subscribers_and_keeps_detector(tmp_path):
    import pytest
    from starlette.websockets import WebSocketDisconnect

    model = Model()
    demo = Rehearsal(create_app, model, tmp_path)
    with TestClient(demo) as c:
        with (
            c.websocket_connect("/ws/events") as first,
            c.websocket_connect("/ws/events") as second,
        ):
            for ws in (first, second):
                data = ws.receive_json()
                assert data["type"] == "snapshot"
                assert data["workspace"]
            c.post("/api/demo/reset").raise_for_status()
            for ws in (first, second):
                with pytest.raises(WebSocketDisconnect) as closed:
                    for _ in range(4):
                        ws.receive_json()
                assert closed.value.code == 4001
        with c.websocket_connect("/ws/events") as fresh:
            snapshot = fresh.receive_json()
            assert snapshot["workspace"] != data["workspace"]
            assert snapshot["sequence"] == 0 and not snapshot["active"]
        assert demo.model is model
