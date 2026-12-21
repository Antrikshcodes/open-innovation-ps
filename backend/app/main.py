from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.reports import report_routes
from app.api.routes import router
from app.api.zones import zone_routes
from app.config import DATA, LIMIT, ORIGINS
from app.detection.model import Detector
from app.services.media import Sessions
from app.storage.cloud import Gate, Settings, Supabase, auth_routes
from app.storage.postgres import PostgresRepository
from app.storage.repository import Repository


def create_app(root=DATA, model=None):
    app = FastAPI(title="SiteGuard AI", version="0.1.0")
    config = Settings.load() if root == DATA else None
    cloud = Supabase(config) if config else None
    repo = PostgresRepository(root, cloud) if cloud else Repository(root)
    app.include_router(auth_routes(cloud))
    sessions = Sessions(repo, model or Detector())
    app.include_router(router(repo, sessions))
    app.include_router(zone_routes(repo))
    app.include_router(report_routes(repo))

    @app.middleware("http")
    async def guard(request: Request, call_next):
        if request.headers.get("origin") and request.headers["origin"] not in ORIGINS:
            return JSONResponse({"detail": "Untrusted origin."}, 403)
        if (
            request.method == "POST"
            and request.url.path.rstrip("/") == "/api/video/analyze"
        ):
            length = request.headers.get("content-length", "")
            if not length.isdecimal() or "transfer-encoding" in request.headers:
                return JSONResponse({"detail": "Content-Length required."}, 411)
            if int(length) > LIMIT + 65536:
                return JSONResponse({"detail": "Video exceeds upload limit."}, 413)
        return await call_next(request)

    if cloud:
        app.add_middleware(Gate, cloud=cloud)
    app.add_middleware(
        CORSMiddleware,
        allow_credentials=True,
        allow_origins=ORIGINS,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
        allow_headers=["Content-Type"],
    )
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
    )
    return app


app = create_app()
