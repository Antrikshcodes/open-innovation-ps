import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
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


def create_app(root=DATA, model=None, *, demo=None):
    @asynccontextmanager
    async def lifespan(app):
        try:
            yield
        finally:
            if cloud:
                repo.pool.close()
                cloud.client.close()

    app = FastAPI(title="SiteGuard AI", version="0.4.0", lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        # FastAPI includes invalid input by default, even on sign-in failures.
        return JSONResponse(
            {"detail": [{"msg": e["msg"], "loc": e["loc"]} for e in exc.errors()]}, 422
        )

    config = Settings.load() if root == DATA and demo is None else None
    cloud = Supabase(config) if config else None
    repo = PostgresRepository(root, cloud) if cloud else Repository(root)
    app.include_router(auth_routes(cloud))
    sessions = Sessions(repo, model or Detector())
    app.include_router(router(repo, sessions, demo=demo))
    if demo is not None:
        demo.attach(app, repo, sessions)
    app.include_router(zone_routes(repo))
    app.include_router(report_routes(repo))

    @app.middleware("http")
    async def guard(request: Request, call_next):
        if request.headers.get("origin") and request.headers["origin"] not in ORIGINS:
            return JSONResponse({"detail": "Untrusted origin."}, 403)
        if request.method in ("POST", "PATCH", "PUT"):
            video = request.url.path.rstrip("/") == "/api/video/analyze"
            length = request.headers.get("content-length", "")
            if (
                len(length) > 12
                or not length.isascii()
                or not length.isdecimal()
                or "transfer-encoding" in request.headers
            ):
                return JSONResponse({"detail": "Content-Length required."}, 411)
            if int(length) > (LIMIT + 65536 if video else 65536):
                return JSONResponse({"detail": "Request exceeds size limit."}, 413)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cross-Origin-Resource-Policy"] = "same-site"
        return response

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


if os.getenv("SITEGUARD_DEMO") == "1":
    from app.services.demo import Rehearsal

    app = Rehearsal(create_app, Detector())
else:
    app = create_app()
