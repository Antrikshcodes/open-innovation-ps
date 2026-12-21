import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.storage.cloud import Gate, Settings, Supabase, auth_routes


def test_supabase_auth_and_storage():
    cloud = Supabase(
        Settings("https://example.supabase.co", "test", "unused", "account")
    )

    def handler(request):
        if request.url.path.startswith("/auth/"):
            return httpx.Response(
                200,
                json={
                    "user": {"id": "account"},
                    "expires_in": 3600,
                    "access_token": "private",
                },
            )
        assert request.headers["Authorization"] == "Bearer private"
        assert request.url.path.endswith("/siteguard-evidence/account/sample.jpg")
        return httpx.Response(200, content=b"jpeg")

    cloud.client = httpx.Client(
        base_url=cloud.config.url, transport=httpx.MockTransport(handler)
    )
    app = FastAPI()
    app.add_middleware(Gate, cloud=cloud)
    app.include_router(auth_routes(cloud))

    @app.get("/protected")
    def protected():
        return {"data": cloud.evidence("sample", "GET").decode()}

    c = TestClient(app)
    assert c.get("/protected").status_code == 401
    with pytest.raises(WebSocketDisconnect), c.websocket_connect("/ws/events"):
        pass
    response = c.post(
        "/api/auth/login", json={"email": "user@example.com", "password": "test"}
    )
    assert response.status_code == 200 and "private" not in response.text
    assert "HttpOnly" in response.headers["set-cookie"]
    assert c.get("/protected").json() == {"data": "jpeg"}
    assert (
        c.get("/protected", headers={"origin": "https://unknown.example"}).status_code
        == 403
    )
    c.post("/api/auth/logout")
    assert c.get("/protected").status_code == 401


def test_revoked_socket_blocks_pending_output_and_next_request():
    from time import monotonic
    from fastapi import WebSocket
    from app.config import ORIGINS
    from app.storage.cloud import COOKIE

    cloud = Supabase(Settings("https://example.supabase.co", "test", "unused", "account"))
    cloud.sessions["fixture"] = ("dummy", monotonic() + 30)
    app = FastAPI()
    app.add_middleware(Gate, cloud=cloud)
    app.include_router(auth_routes(cloud))

    @app.websocket("/pending")
    async def pending(socket: WebSocket):
        await socket.accept()
        await socket.receive_text()
        cloud.sessions.clear()
        try:
            await socket.send_json({"private": True})
        except WebSocketDisconnect:
            return

    c = TestClient(app)
    c.cookies.set(COOKIE, "fixture")
    with c.websocket_connect("/pending", headers={"Origin": ORIGINS[0]}) as socket:
        socket.send_text("start")
        with pytest.raises(WebSocketDisconnect) as closed:
            socket.receive_json()
        assert closed.value.code == 1008
    assert c.get("/api/auth/status").json()["authenticated"] is False
    assert c.get("/protected").status_code == 401
    cloud.sessions["fixture"] = ("dummy", monotonic() - 1)
    assert c.get("/protected").status_code == 401
    assert "fixture" not in cloud.sessions
    cloud.client.close()


def test_missing_and_partial_config(monkeypatch):
    for name in (
        "SUPABASE_URL",
        "SUPABASE_DB_URL",
        "SUPABASE_PUBLISHABLE_KEY",
        "SITEGUARD_OPERATOR_ID",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("SITEGUARD_STORAGE", "supabase")
    with pytest.raises(RuntimeError, match="Incomplete"):
        Settings.load()
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    with pytest.raises(RuntimeError):
        Settings.load()


@pytest.mark.parametrize("mode", ["", "prefer", "disable", "require", "verify-full"])
def test_remote_database_requires_explicit_tls(mode, monkeypatch):
    monkeypatch.setenv("SITEGUARD_STORAGE", "supabase")
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_example")
    monkeypatch.setenv("SITEGUARD_OPERATOR_ID", "00000000-0000-4000-8000-000000000000")
    dsn = "postgresql://operator:example@db.example/project"
    monkeypatch.setenv("SUPABASE_DB_URL", dsn + ("?sslmode=" + mode if mode else ""))
    if mode in ("require", "verify-full"):
        assert Settings.load().dsn.endswith(mode)
    else:
        with pytest.raises(RuntimeError, match="TLS") as err:
            Settings.load()
        assert "example" not in str(err.value)


def test_public_mode_and_query_adapter(tmp_path):
    from app.main import create_app
    from app.storage.postgres import Adapter, Row

    assert TestClient(create_app(tmp_path)).get("/api/auth/status").json() == {
        "storage": "local",
        "authenticated": True,
    }
    row = Row(["id", "name", "owner_id", "rowid"], [1, "Gate", "private", 2])
    assert dict(row) == {"id": 1, "name": "Gate"} and tuple(row) == (1, "Gate")

    class Recording:
        def execute(self, sql, params):
            assert sql == "SELECT strpos(name,%s)"
            assert params == ("?",)

    Adapter(Recording()).execute("SELECT instr(name,?)", ("?",))
