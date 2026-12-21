import pytest

from app.detection.geometry import anchor, contains, gap, validate

square = [(0.2, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8)]


def test_polygon_geometry():
    assert validate(square) == square
    for shape in [
        square + [square[0]],
        [(0, 0), (1, 1), (0, 1), (0.7, 0)],
        [(0.1, 0.1), (0.2, 0.2), (0.3, 0.3)],
    ]:
        with pytest.raises(ValueError):
            validate(shape)
    assert contains(square, (0.8, 0.8)) and contains(square, (0.2, 0.3))
    assert contains(square[::-1], (0.3, 0.4))
    assert not contains(square, (0.9, 0.5))
    assert not contains([(0, 0), (1, 0), (1, 1), (0.5, 0.4), (0, 1)], (0.5, 0.7))


def test_anchor_not_box_overlap():
    assert not contains(square, anchor((10, 10, 70, 90), 100, 100, "feet"))
    assert contains(square, anchor((20, 20, 140, 180), 200, 200, "center"))
    assert gap((0, 0, 5, 5), (1, 1, 9, 9), 30, 40) == 0
    assert gap((0, 0, 5, 5), (8, 9, 10, 11), 30, 40) == 0.1


def test_zone_api(tmp_path):
    from fastapi.testclient import TestClient

    from app.main import create_app

    api = TestClient(create_app(tmp_path))
    zone = {"camera_id": "upload", "name": "Pit", "points": square}
    path = "/api/zones"
    assert (
        api.post(path, json=zone | {"points": [[0, 0], [0, 2], [1, 0]]}).status_code
        == 422
    )
    assert api.post(path, json=zone | {"camera_id": "unknown"}).status_code == 404
    first = api.post(path, json=zone).json()
    api.post(path, json=zone | {"name": "Gate"})
    assert (
        len(TestClient(create_app(tmp_path)).get(path + "?camera_id=upload").json())
        == 2
    )
    assert not api.get(path + "?camera_id=default").json()
    key = path + "/" + first["id"]
    updated = api.put(key, json=zone | {"name": "Trench", "enabled": False}).json()
    assert not updated["enabled"] and updated["name"] == "Trench"
    assert api.delete(key).status_code == 204
    assert api.delete(key).status_code == 404


def test_zone_browser_preflight(tmp_path):
    from fastapi.testclient import TestClient

    from app.config import ORIGINS
    from app.main import create_app

    client = TestClient(create_app(tmp_path))
    path = "/api/zones/test"
    headers = {
        "Origin": ORIGINS[0],
        "Access-Control-Request-Method": "PUT",
        "Access-Control-Request-Headers": "content-type",
    }
    result = client.options(path, headers=headers)
    assert result.status_code == 200
    assert "PUT" in result.headers["access-control-allow-methods"]
    headers["Origin"] = "https://untrusted.example"
    assert client.options(path, headers=headers).status_code == 400
