"""Single-worker demo selector. A reset switches apps without deleting anything."""

from hashlib import file_digest
from pathlib import Path
from tempfile import mkdtemp

from fastapi import BackgroundTasks, HTTPException

from app.config import ROOT
from app.schemas import Zone


class Rehearsal:
    def __init__(self, factory, model, base=None):
        self.factory = factory
        self.model = model
        self.base = base or ROOT / "backend/data/demos"
        self.base.mkdir(parents=True, exist_ok=True)
        self.writers = 0
        self.current = self.fresh()

    def fresh(self):
        return self.factory(
            Path(mkdtemp(prefix="session.", dir=self.base)), self.model, demo=self
        )

    async def __call__(self, scope, receive, send):
        # Count full ASGI lifetimes, including background tasks and camera startup.
        mutating = (
            scope["type"] == "websocket" and scope["path"] == "/ws/monitor"
        ) or (
            scope["type"] == "http"
            and scope["path"] != "/api/demo/reset"
            and (
                scope["method"] in {"POST", "PUT", "DELETE", "PATCH"}
                or scope["path"] == "/api/reports/export"
            )
        )
        self.writers += int(mutating)
        try:
            await self.current(scope, receive, send)
        finally:
            self.writers -= int(mutating)

    sample = ROOT / "backend/data/samples/synthetic-ppe-test.avi"

    def available(self):
        return self.sample.is_file() and self.sample.with_suffix(".sha256").is_file()

    def attach(self, app, repo, sessions):
        repo.rehearsal = True

        @app.post("/api/demo/analyze", status_code=202)
        def analyze(tasks: BackgroundTasks):
            if not self.available():
                raise HTTPException(
                    409, "Run bash scripts/rehearse.sh --synthetic first."
                )
            with self.sample.open("rb") as f:
                if (
                    file_digest(f, "sha256").hexdigest()
                    != self.sample.with_suffix(".sha256").read_text().strip()
                ):
                    raise HTTPException(
                        409, "The sample changed. Rebuild the synthetic reel."
                    )
            if sessions.model.status()["state"] == "missing":
                raise HTTPException(503, "Install the PPE detector before rehearsing.")
            try:
                key = sessions.reserve(self.sample.name, "training")
            except ValueError as exc:
                raise HTTPException(409, str(exc)) from exc
            try:
                if not repo.zones("training"):
                    repo.save_zone(
                        Zone(
                            camera_id="training",
                            name="Training area",
                            points=[(0.2, 0.3), (0.85, 0.3), (0.85, 0.95), (0.2, 0.95)],
                        )
                    )
            except Exception:
                sessions.discard_reservation(key)
                raise
            tasks.add_task(sessions.video, key, self.sample, synthetic=True)
            return {"id": key}

        @app.post("/api/demo/reset")
        async def reset():
            if (
                self.current is not app
                or self.writers
                or sessions.snapshot()
                or sessions.current_job()
            ):
                raise HTTPException(
                    409,
                    "Stop monitoring and let pending changes finish before resetting.",
                )
            self.current = self.fresh()
            repo.events.retired = True
            return {"reset": True}
