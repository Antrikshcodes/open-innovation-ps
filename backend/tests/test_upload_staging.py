from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.api import routes
from app.main import create_app


def test_storage_error_releases_slot_and_hides_paths(tmp_path, monkeypatch):
    model = Mock()
    model.status.return_value = {"state": "ready"}
    c = TestClient(create_app(tmp_path, model))
    url = "/api/video/analyze"

    def send(name):
        return c.post(url, files={"file": (name, b"0000ftypbroken", "video/mp4")})

    assert send("north\u202egate.mp4").status_code == 415
    with monkeypatch.context() as m:
        m.setattr(routes, "NamedTemporaryFile", Mock(side_effect=OSError("private path")))
        error = send("north.mp4")
        assert error.status_code == 507 and "private" not in error.text
        assert c.get("/api/video/current").json() is None
    response = send("private/floor/gate.mp4")
    assert response.status_code == 202
    job = c.get("/api/video/" + response.json()["id"]).json()
    assert job["source"] == "gate.mp4" and job["state"] == "failed"
    assert not list(tmp_path.glob("upload-*"))
