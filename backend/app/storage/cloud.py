"""A private Supabase project for a single local operator, selected explicitly."""

import os
from contextvars import ContextVar
from dataclasses import dataclass
from secrets import token_urlsafe
from threading import Lock
from time import monotonic
from urllib.parse import urlparse
from uuid import UUID

import httpx
from fastapi import APIRouter, HTTPException, Request, Response, WebSocketDisconnect
from pydantic import Field, SecretStr
from starlette.datastructures import Headers
from starlette.requests import HTTPConnection
from starlette.responses import JSONResponse

from app.config import ORIGINS
from app.schemas import Input

COOKIE = "sg_operator"
token = ContextVar("supabase_access_token", default=None)


class Credentials(Input):
    email: str = Field(min_length=3, max_length=254)
    password: SecretStr = Field(min_length=1, max_length=512)


@dataclass(frozen=True, repr=False)
class Settings:
    url: str
    publishable: str
    dsn: str
    owner: str

    @classmethod
    def load(cls):
        if os.getenv("SITEGUARD_STORAGE", "local") == "local":
            return None
        if os.getenv("SITEGUARD_STORAGE") != "supabase":
            raise RuntimeError("Unknown SITEGUARD_STORAGE setting")
        url, key, dsn, owner = (
            os.getenv(k, "").strip()
            for k in (
                "SUPABASE_URL",
                "SUPABASE_PUBLISHABLE_KEY",
                "SUPABASE_DB_URL",
                "SITEGUARD_OPERATOR_ID",
            )
        )
        if (
            not all((url, key, dsn, owner))
            or urlparse(url).scheme != "https"
            or not key.startswith("sb_publishable_")
        ):
            raise RuntimeError(
                "Incomplete Supabase configuration. Check .env.example or set SITEGUARD_STORAGE=local."
            )
        from psycopg import ProgrammingError
        from psycopg.conninfo import conninfo_to_dict

        parsed = urlparse(url)
        if not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise RuntimeError("Use the HTTPS project URL without credentials or query parameters.")
        try:
            options = conninfo_to_dict(dsn)
            operator = str(UUID(owner))
        except (ProgrammingError, ValueError):
            raise RuntimeError("Invalid database URL or operator ID.") from None
        if not options.get("host") or options["host"].startswith("/") or options.get("sslmode") not in (
            "require", "verify-ca", "verify-full"
        ):
            raise RuntimeError("Supabase requires a database host and explicit TLS. Set sslmode=verify-full with the project CA or sslmode=require.")
        return cls(url.rstrip("/"), key, dsn, operator)


class Supabase:
    def __init__(self, config):
        self.config = config
        self.sessions = {}
        self.client = httpx.Client(
            base_url=config.url, headers={"apikey": config.publishable}, timeout=12
        )
        self.failures = []
        self.lock = Lock()

    def login(self, body):
        with self.lock:
            now = monotonic()
            self.failures = [t for t in self.failures if now - t < 60]
            if len(self.failures) >= 8:
                raise HTTPException(429, "Too many sign-in attempts. Wait one minute.")
            self.failures.append(now)
        try:
            r = self.client.post(
                "/auth/v1/token?grant_type=password",
                json={
                    "email": body.email,
                    "password": body.password.get_secret_value(),
                },
            )
            if r.status_code in (400, 401, 403):
                raise HTTPException(401, "Check your credentials and operator access.")
            r.raise_for_status()
            data = r.json()
            if data["user"]["id"] != self.config.owner:
                raise HTTPException(403, "This account cannot access this workstation.")
            lifetime = min(3600, int(data["expires_in"]))
            sid = token_urlsafe(32)
            if lifetime <= 0 or not data["access_token"]:
                raise ValueError("Invalid session")
            with self.lock:
                self.sessions = {
                    k: v for k, v in self.sessions.items() if v[1] > monotonic()
                }
                self.sessions[sid] = (data["access_token"], monotonic() + lifetime)
            return sid, lifetime
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
            raise HTTPException(
                503, "Supabase Auth unavailable. Check server configuration."
            ) from exc

    def session(self, sid):
        with self.lock:
            item = self.sessions.get(sid)
            if item and item[1] > monotonic():
                return item
            self.sessions.pop(sid, None)
            return None

    def evidence(self, key, method, body=None):
        jwt = token.get()
        if not jwt:
            raise HTTPException(401, "Sign in again.")
        prefix = "/storage/v1/object/" + ("authenticated/" if method == "GET" else "")
        path = prefix + "siteguard-evidence/" + self.config.owner + "/" + key + ".jpg"
        try:
            r = self.client.request(
                method,
                path,
                content=body,
                headers={
                    "Authorization": "Bearer " + jwt,
                    "Content-Type": "image/jpeg",
                },
            )
            r.raise_for_status()
            return r.content
        except httpx.HTTPError as exc:
            raise HTTPException(502, "Private evidence storage unavailable.") from exc


class Gate:
    def __init__(self, app, cloud):
        self.app = app
        self.cloud = cloud

    async def __call__(self, scope, receive, send):
        if scope["type"] not in ("http", "websocket"):
            return await self.app(scope, receive, send)
        origin = Headers(scope=scope).get("origin")
        socket = scope["type"] == "websocket"
        if origin and origin not in ORIGINS or socket and not origin:
            if socket:
                return await send({"type": "websocket.close", "code": 1008})
            return await JSONResponse({"detail": "Untrusted origin."}, 403)(
                scope, receive, send
            )
        if scope["path"] in ("/api/auth/status", "/api/auth/login", "/api/auth/logout"):
            return await self.app(scope, receive, send)
        sid = HTTPConnection(scope).cookies.get(COOKIE)
        session = self.cloud.session(sid)
        if not session:
            if socket:
                return await send({"type": "websocket.close", "code": 1008})
            return await JSONResponse({"detail": "Sign in to access SiteGuard."}, 401)(
                scope, receive, send
            )
        mark = token.set(session[0])
        try:
            if not socket:
                return await self.app(scope, receive, send)

            closed = False

            async def expire():
                nonlocal closed
                if not closed:
                    closed = True
                    await send({"type": "websocket.close", "code": 1008})

            async def checked():
                message = await receive()
                if message["type"] != "websocket.disconnect" and not self.cloud.session(sid):
                    await expire()
                    return {"type": "websocket.disconnect", "code": 1008}
                return message

            async def guarded_send(message):
                if closed:
                    return
                if message["type"] in ("websocket.send", "websocket.accept") and not self.cloud.session(sid):
                    await expire()
                    raise WebSocketDisconnect(code=1008)
                await send(message)

            await self.app(scope, checked, guarded_send)
        finally:
            token.reset(mark)


def auth_routes(cloud):
    api = APIRouter(prefix="/api/auth")

    @api.get("/status")
    def status(request: Request):
        return {
            "storage": "supabase" if cloud else "local",
            "authenticated": not cloud
            or bool(cloud.session(request.cookies.get(COOKIE))),
        }

    @api.post("/login")
    def login(body: Credentials, request: Request, response: Response):
        if not cloud:
            raise HTTPException(409, "Supabase mode is disabled.")
        key, ttl = cloud.login(body)
        response.set_cookie(
            COOKIE,
            key,
            max_age=ttl,
            httponly=True,
            samesite="strict",
            secure=request.url.scheme == "https",
        )
        return {"authenticated": True}

    @api.post("/logout")
    def logout(request: Request, response: Response):
        if cloud:
            with cloud.lock:
                cloud.sessions.pop(request.cookies.get(COOKIE), None)
        response.delete_cookie(COOKIE)
        return {"authenticated": False}

    return api
