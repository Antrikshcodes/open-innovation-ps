import numpy as np
import pytest

from app.detection.onnx import decode


def test_per_class_suppression_and_unpadding():
    # 1280x720 frame letterboxed to 640. Overlapping opposite labels must survive.
    data = np.zeros((1, 18, 8400), np.float32)
    for i, (label, score) in enumerate(
        [(1, 0.8), (1, 0.75), (2, 0.7), (6, 0.9), (0, 0.15)]
    ):
        data[0, :4, i] = [60, 160, 80, 60]
        data[0, 4 + label, i] = score
    hits = decode(data, 1280, 720, 0.5, 0, 140)
    assert [h.label for h in hits] == ["helmet", "no_helmet"]
    assert hits[0].box == (40, 0, 200, 100)
    with pytest.raises(ValueError):
        decode(data[:, :16], 1280, 720, 0.5, 0, 140)


def test_real_equipment_and_zone_evidence(tmp_path, monkeypatch):
    from pathlib import Path

    import cv2
    from fastapi.testclient import TestClient

    from app.detection import model
    from app.main import create_app
    from app.services.media import sample_video

    clip = Path(__file__).resolve().parents[1] / "data/samples/synthetic-ppe-test.avi"
    if not clip.is_file() or not model.ONNX_WEIGHTS.is_file():
        pytest.skip("Run download_model.py and sample_clip.py for integration fixtures")
    monkeypatch.setattr(model, "ENGINE", "opencv")
    c = TestClient(create_app(tmp_path))
    zone = c.post(
        "/api/zones",
        json={
            "camera_id": "default",
            "name": "Test perimeter",
            "points": [[0, 0], [1, 0], [1, 1], [0, 1]],
        },
    )
    zone.raise_for_status()
    labels = set()
    with c.websocket_connect("/ws/monitor") as ws:
        assert ws.receive_json()["ready"]
        for frame, offset, _ in sample_video(clip):
            ws.send_bytes(cv2.imencode(".jpg", frame)[1].tobytes())
            data = ws.receive_json()
            for worker in data["workers"]:
                labels.update(worker[item]["label"] for item in ("helmet", "vest"))
            if {"Helmet detected", "Vest detected"} <= labels:
                break
    assert {"Helmet detected", "Vest detected"} <= labels
    incident = c.get("/api/incidents", params={"zone_id": zone.json()["id"]}).json()[
        "items"
    ][0]
    assert c.get(incident["evidence"]).content.startswith(bytes.fromhex("ffd8"))
    assert c.get("/api/dashboard/stats").json()["sessions"] == 0
