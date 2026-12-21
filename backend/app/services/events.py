"""Bounded single-process event stream. Clients refetch authoritative data on reconnect."""

import asyncio
from collections import deque
from threading import Lock
from uuid import uuid4

from fastapi import WebSocket, WebSocketDisconnect

from app.config import ORIGINS


class Events:
    def __init__(self):
        self.lock = Lock()
        self.messages = deque(maxlen=100)
        self.workspace = uuid4().hex
        self.sequence = 0
        self.retired = False

    def emit(self, kind, record):
        with self.lock:
            self.sequence += 1
            self.messages.append(
                {
                    "sequence": self.sequence,
                    "kind": kind,
                    "incident": {
                        k: record[k]
                        for k in (
                            "id",
                            "type",
                            "timestamp",
                            "severity",
                            "source",
                            "status",
                        )
                    },
                }
            )

    async def listen(self, ws: WebSocket, sessions):
        if ws.headers.get("origin") and ws.headers["origin"] not in ORIGINS:
            await ws.close(1008)
            return
        await ws.accept()
        cursor = self.sequence
        try:
            while True:
                if self.retired:
                    await ws.close(4001)
                    return
                with self.lock:
                    changes = [m for m in self.messages if m["sequence"] > cursor]
                    cursor = self.sequence
                await ws.send_json(
                    {
                        "type": "snapshot",
                        "workspace": self.workspace,
                        "active": sessions.snapshot(),
                        "changes": changes,
                        "sequence": cursor,
                    }
                )
                try:
                    msg = await asyncio.wait_for(ws.receive(), timeout=0.9)
                    if msg["type"] == "websocket.disconnect":
                        return
                    await ws.close(1008)
                    return
                except TimeoutError:
                    pass
        except (WebSocketDisconnect, RuntimeError):
            return
