from hashlib import sha256

import httpx
import pytest
from pitch_check import verify


@pytest.mark.parametrize(
    "case",
    ["ready", "normal", "busy", "old", "changed", "missing", "other engine", "cloud"],
)
def test_pitch_readiness(tmp_path, case):
    path = tmp_path / "clip.avi"
    if case != "missing":
        path.write_bytes(b"altered" if case == "changed" else b"test")
        path.with_suffix(".sha256").write_text(sha256(b"test").hexdigest())
    writes = []

    def handler(request):
        routes = {
            "/health": {
                "demo": case != "normal",
                "sample_ready": True,
                "sample_fps": 2,
            },
            "/api/auth/status": {"storage": "supabase" if case == "cloud" else "local"},
            "/api/sessions": {"active": [], "history": []},
            "/api/video/current": {"id": "active"} if case == "busy" else None,
            "/api/dashboard/stats": {"total": 0},
            "/api/zones": [{}] if case == "old" else [],
            "/api/cameras": [],
            "/api/model/load": {
                "model": {
                    "engine": "torch" if case == "other engine" else "opencv",
                    "device": "cpu",
                    "state": "ready",
                    "checkpoint": "test",
                }
            },
        }
        if request.method != "GET":
            writes.append(request.url.path)
        result = routes[request.url.path]
        return (
            httpx.Response(200, json=result)
            if result is not None
            else httpx.Response(200, content=b"null")
        )

    with httpx.Client(
        transport=httpx.MockTransport(handler), base_url="http://test"
    ) as client:
        if case == "ready":
            assert "loaded" in verify(client, path)
        else:
            with pytest.raises(ValueError):
                verify(client, path)
    assert writes == (["/api/model/load"] if case in {"ready", "other engine"} else [])
