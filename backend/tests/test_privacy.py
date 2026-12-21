from fastapi.testclient import TestClient

from app.main import create_app


def test_validation_does_not_echo_password(tmp_path):
    value = "invalid" * 100
    r = TestClient(create_app(tmp_path)).post(
        "/api/auth/login", json={"email": "user", "password": value}
    )
    assert r.status_code == 422
    assert value not in r.text and "input" not in r.json()["detail"][0]
