"""Single-worker demo selector. A reset switches apps without deleting anything."""

from tempfile import mkdtemp

from fastapi import HTTPException

from app.config import ROOT


class Rehearsal:
    def __init__(self, factory, model, base=None):
        self.factory = factory
        self.model = model
        self.base = base or ROOT / "backend/data/demos"
        self.base.mkdir(parents=True, exist_ok=True)
        self.writers = 0
        self.current = self.fresh()

    def fresh(self):
        from pathlib import Path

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

    def attach(self, app, repo, sessions):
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
