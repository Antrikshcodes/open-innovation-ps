from fastapi.testclient import TestClient

from app.main import create_app


def test_validation_does_not_echo_password(tmp_path):
    value = "invalid" * 100
    r = TestClient(create_app(tmp_path)).post(
        "/api/auth/login", json={"email": "user", "password": value}
    )
    assert r.status_code == 422
    assert value not in r.text and "input" not in r.json()["detail"][0]


def test_request_limits_and_cache_policy(tmp_path):
    c = TestClient(create_app(tmp_path))
    assert c.get("/api/incidents").headers["cache-control"] == "no-store"
    assert c.post("/api/incidents", content=b"x" * 65537).status_code == 413
    assert c.get("/api/incidents?offset=99999999999999999999").status_code == 422
    assert c.get("/api/analytics?end=0001-01-01").status_code == 422
    assert (
        c.patch("/api/incidents/id", headers={"content-length": "1" * 5000}).status_code
        == 411
    )
