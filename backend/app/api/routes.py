import asyncio
import logging
import os
import sqlite3
import unicodedata
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import (
    APIRouter,
    BackgroundTasks,
    HTTPException,
    Query,
    UploadFile,
    WebSocket,
    WebSocketDisconnect,
)
from fastapi.responses import FileResponse, Response
from starlette.concurrency import run_in_threadpool

from app.config import FPS, LIMIT, ORIGINS
from app.detection.pipeline import Pipeline
from app.schemas import Camera, Incident, Kind, ResourceId, Review, Severity, Status
from app.services.analytics import aggregate, period
from app.services.assistant import Intent, Question, answer, facts
from app.services.media import SUFFIXES, decode_frame, video_header


def require(value):
    if value is None:
        raise HTTPException(404, "Record not found.")
    return value


def router(repo, sessions, *, demo=None):
    api = APIRouter()
    model = sessions.model

    @api.get("/health")
    def health():
        return {
            "status": "online",
            "demo": demo is not None,
            "sample_ready": demo is not None and demo.available(),
            "assistant": demo is None and bool(os.getenv("OPENAI_API_KEY")),
            "model": model.status(),
            "upload_mb": LIMIT // 1048576,
            "sample_fps": FPS,
        }

    @api.post("/api/assistant/facts")
    def quick_query(body: Intent):
        return facts(repo, body)

    @api.post("/api/assistant")
    def assistant(body: Question):
        if demo is not None:
            raise HTTPException(403, "Use local suggested questions during a demo.")
        return answer(repo, body)

    @api.post("/api/model/load")
    def load():
        try:
            model.load()
        except ValueError as exc:
            raise HTTPException(503, str(exc)) from exc
        return health()

    @api.get("/api/analytics")
    def analytics(
        days: int = Query(7, ge=1, le=90),
        end: date | None = None,
        camera_id: ResourceId | None = None,
        zone_id: ResourceId | None = None,
    ):
        return aggregate(repo, *period(days, end), camera_id, zone_id)[0]

    @api.get("/api/dashboard/stats")
    def stats(days: int = Query(7, ge=1, le=90), end: date | None = None):
        _, end = period(days, end)
        live = sessions.snapshot()
        return dict(
            **repo.stats(days, end),
            workers=sum(s["workers"] for s in live),
            sessions=len(live),
            active=live,
            cameras=cameras(),
        )

    @api.get("/api/incidents")
    def incidents(
        q: str = Query("", max_length=120),
        type: Kind | None = None,
        status: Status | None = None,
        severity: Severity | None = None,
        zone_id: ResourceId | None = None,
        camera_id: ResourceId | None = None,
        session_id: ResourceId | None = None,
        worker_id: int | None = Query(None, ge=1, le=2147483647),
        limit: int = Query(50, ge=1, le=100),
        offset: int = Query(0, ge=0, le=2147483647),
    ):
        return repo.search(
            q,
            type,
            status,
            severity,
            limit,
            offset,
            zone_id,
            camera_id,
            session_id,
            worker_id,
        )

    @api.post("/api/incidents", status_code=201)
    def add(body: Incident):
        return repo.add(body)

    @api.get("/api/incidents/{key}")
    def incident(key: str):
        return require(repo.get(key))

    @api.patch("/api/incidents/{key}")
    def review(key: str, body: Review):
        if body.status == "Resolved" and not body.resolution.strip():
            raise HTTPException(422, "Enter a resolution before closing the incident.")
        return require(
            repo.review(
                key,
                body.status,
                body.notes.strip(),
                body.resolution.strip() if body.status == "Resolved" else "",
            )
        )

    @api.get("/api/incidents/{key}/evidence")
    def evidence(key: str):
        path = require(repo.evidence(key))
        if isinstance(path, bytes):
            return Response(
                path, media_type="image/jpeg", headers={"Cache-Control": "no-store"}
            )
        if not path.is_file():
            raise HTTPException(404, "Evidence unavailable.")
        return FileResponse(
            path, media_type="image/jpeg", headers={"Cache-Control": "no-store"}
        )

    @api.get("/api/sessions")
    def history():
        return {"active": sessions.snapshot(), "history": repo.sessions()}

    @api.get("/api/sessions/{key}/timeline")
    def timeline(
        key: ResourceId,
        offset: int = Query(0, ge=0, le=2147483647),
        limit: int = Query(60, ge=1, le=100),
        open_only: bool = False,
    ):
        data = require(repo.timeline(key, offset, limit, open_only))
        data["active"] = any(s["id"] == key for s in sessions.snapshot())
        return data

    @api.get("/api/cameras")
    def cameras():
        active = {s["camera"] for s in sessions.snapshot()}
        return [
            dict(**c, status="Live" if c["id"] in active else "Idle")
            for c in repo.cameras()
        ]

    @api.post("/api/cameras", status_code=201)
    def add_camera(body: Camera):
        try:
            return dict(**repo.register(body), status="Idle")
        except sqlite3.IntegrityError as exc:
            raise HTTPException(
                409, "Device or camera name already registered."
            ) from exc

    @api.delete("/api/cameras/{key}", status_code=204)
    def remove(key: str):
        try:
            if not sessions.remove_camera(key):
                raise HTTPException(404, "Camera not found.")
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

    @api.post("/api/video/analyze", status_code=202)
    async def upload(
        file: UploadFile,
        tasks: BackgroundTasks,
        camera: ResourceId = "upload",
        recheck: bool = False,
        threshold: float = Query(0.025, ge=0, le=0.2),
    ):
        if camera == "training" or not await run_in_threadpool(
            repo.valid_camera, camera
        ):
            raise HTTPException(404, "Unknown camera profile.")
        # Keep only a display name. Never persist a client path or directional controls.
        source = Path((file.filename or "").replace("\\", "/")).name.strip()
        suffix = Path(source).suffix.lower()
        if (
            suffix not in SUFFIXES
            or any(unicodedata.category(ch) in {"Cc", "Cf", "Cs"} for ch in source)
            or len(source) > 120
            or not (
                file.content_type in (None, "application/octet-stream")
                or file.content_type.startswith("video/")
            )
        ):
            raise HTTPException(
                415, "Choose an MP4, MOV, WebM, MKV or AVI video with a short filename."
            )
        if not file.size or file.size > LIMIT:
            raise HTTPException(413, "Empty video or file exceeds upload limit.")
        if not video_header(suffix, await file.read(12)):
            raise HTTPException(415, "Video header does not match its extension.")
        await file.seek(0)
        if model.status()["state"] == "missing":
            raise HTTPException(503, "Install the PPE model first. See Settings.")
        try:
            key = sessions.reserve(source, camera, threshold, recheck=recheck)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

        def stage():
            path = None
            try:
                with NamedTemporaryFile(
                    dir=repo.root, prefix="upload-", suffix=suffix, delete=False
                ) as temp:
                    path = Path(temp.name)
                    while chunk := file.file.read(1024 * 1024):
                        temp.write(chunk)
                return path
            except BaseException:
                if path:
                    path.unlink(missing_ok=True)
                raise

        try:
            path = await run_in_threadpool(stage)
        except BaseException as exc:
            sessions.discard_reservation(key)
            if isinstance(exc, OSError):
                raise HTTPException(507, "Cannot save upload. Check available disk space.") from exc
            raise
        tasks.add_task(sessions.video, key, path)
        return {"id": key}

    @api.get("/api/video/current")
    def current():
        return sessions.current_job()

    @api.get("/api/video/{key}")
    async def job(key: str, after: int | None = Query(None, ge=0)):
        data = require(sessions.job(key))
        if after is not None and data["samples"] == after:
            data["latest"] = None
        return data

    @api.delete("/api/video/{key}")
    async def cancel(key: str):
        require(sessions.job(key, cancel=True))
        return {"id": key}

    @api.websocket("/ws/events")
    async def updates(ws: WebSocket):
        await repo.events.listen(ws, sessions)

    @api.websocket("/ws/monitor")
    async def monitor(
        ws: WebSocket,
        camera: ResourceId | None = None,
        threshold: float = Query(0.025, ge=0, le=0.2),
    ):
        if ws.headers.get("origin") and ws.headers["origin"] not in ORIGINS:
            await ws.close(code=1008)
            return
        await ws.accept()
        key = None
        try:
            await run_in_threadpool(model.load)
            source = "Browser webcam"
            if camera:
                registered = await run_in_threadpool(repo.cameras)
                saved = next((c for c in registered if c["id"] == camera), None)
                if not saved:
                    raise ValueError("Camera no longer registered.")
                source = saved["name"]
            key = await run_in_threadpool(
                sessions.start, source, camera or "default", threshold
            )
            pipeline = Pipeline(
                model, repo, source, key, camera or "default", threshold
            )
            await ws.send_json({"ready": True, "session": key})
            while True:
                message = await asyncio.wait_for(ws.receive(), timeout=30)
                if message["type"] == "websocket.disconnect":
                    return
                raw = message.get("bytes")
                if not raw:
                    raise ValueError("Send a binary JPEG frame.")
                frame = await run_in_threadpool(decode_frame, raw)
                result = await run_in_threadpool(pipeline.process, frame)
                sessions.update(key, result)
                await ws.send_json(result)
        except WebSocketDisconnect:
            return
        except Exception as exc:
            if isinstance(exc, ValueError):
                message = str(exc)
            elif isinstance(exc, TimeoutError):
                message = "No frame received for 30 seconds."
            else:
                logging.getLogger(__name__).exception("Monitor failure")
                message = "Monitoring interrupted. Check the server logs."
            try:
                await ws.send_json({"error": message})
                await ws.close(code=1011)
            except (WebSocketDisconnect, RuntimeError):
                pass
        finally:
            if key:
                from anyio import CancelScope

                with CancelScope(shield=True):
                    await run_in_threadpool(sessions.stop, key)

    return api
