"""Local repository. SQL and evidence storage stay behind this boundary."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

from app.schemas import Camera, Incident

from .zones import Zones


def now():
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def unpack(row):
    data = dict(row)
    data["bbox"] = json.loads(data["bbox"])
    return data


class Repository(Zones):
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS zones(id TEXT PRIMARY KEY,camera_id TEXT,name TEXT,severity TEXT,enabled INTEGER,reference TEXT,points TEXT);
            CREATE INDEX IF NOT EXISTS zones_camera ON zones(camera_id);
            CREATE TABLE IF NOT EXISTS incidents(
              id TEXT PRIMARY KEY,timestamp TEXT,source TEXT,type TEXT,confidence REAL,
              severity TEXT,description TEXT,bbox TEXT,offset REAL,status TEXT,evidence TEXT);
            CREATE INDEX IF NOT EXISTS by_time ON incidents(timestamp DESC);
            CREATE TABLE IF NOT EXISTS cameras(
              id TEXT PRIMARY KEY,name TEXT UNIQUE COLLATE NOCASE,location TEXT,device_id TEXT UNIQUE);
            CREATE TABLE IF NOT EXISTS samples(
              day TEXT PRIMARY KEY, compliant INTEGER, violation INTEGER, uncertain INTEGER);
            CREATE TABLE IF NOT EXISTS events(timestamp TEXT,message TEXT);
            """)

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.root / "siteguard.sqlite", timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def event(self, message):
        with self.connection() as db:
            db.execute("INSERT INTO events VALUES (?,?)", (now(), message))

    def add(self, item: Incident, image: bytes | None = None):
        key = uuid4().hex
        entry = dict(
            id=key, timestamp=now(), **item.model_dump(), status="Open", evidence=None
        )
        entry["bbox"] = json.dumps(item.bbox)
        path = self.root / f"{key}.jpg"
        try:
            if image:
                path.write_bytes(image)
                entry["evidence"] = f"/api/incidents/{key}/evidence"
            with self.connection() as db:
                db.execute(
                    """INSERT INTO incidents VALUES
                (:id,:timestamp,:source,:type,:confidence,:severity,:description,:bbox,:offset,:status,:evidence)""",
                    entry,
                )
                db.execute(
                    "INSERT INTO events VALUES (?,?)",
                    (entry["timestamp"], f"{item.type} · {item.source}"),
                )
        except Exception:
            if image:
                path.unlink(missing_ok=True)
            raise
        return unpack(entry)

    def get(self, key):
        with self.connection() as db:
            row = db.execute("SELECT * FROM incidents WHERE id=?", (key,)).fetchone()
            return unpack(row) if row else None

    def evidence(self, key):
        item = self.get(key)
        if item and item["evidence"]:
            return self.root / f"{item['id']}.jpg"

    def search(self, q="", kind=None, status=None, severity=None, limit=50, offset=0):
        conditions = []
        params = []
        if q.strip():
            conditions.append(
                "instr(lower(id||' '||source||' '||type||' '||description),lower(?))>0"
            )
            params.append(q.strip())
        for col, value in [("type", kind), ("status", status), ("severity", severity)]:
            if value:
                conditions.append(col + "=?")
                params.append(value)
        where = " FROM incidents" + (
            " WHERE " + " AND ".join(conditions) if conditions else ""
        )
        with self.connection() as db:
            count = db.execute("SELECT count(*)" + where, params).fetchone()[0]
            rows = db.execute(
                "SELECT *"
                + where
                + " ORDER BY timestamp DESC,rowid DESC LIMIT ? OFFSET ?",
                [*params, limit, offset],
            )
            return {"total": count, "items": [unpack(r) for r in rows]}

    def review(self, key, status):
        with self.connection() as db:
            if db.execute(
                "UPDATE incidents SET status=? WHERE id=?", (status, key)
            ).rowcount:
                db.execute(
                    "INSERT INTO events VALUES (?,?)",
                    (now(), f"Incident {key[:8]} · {status}"),
                )
        return self.get(key)

    def cameras(self):
        with self.connection() as db:
            return [dict(r) for r in db.execute("SELECT * FROM cameras ORDER BY name")]

    def register(self, camera: Camera):
        entry = dict(id=uuid4().hex, **camera.model_dump())
        with self.connection() as db:
            db.execute(
                "INSERT INTO cameras VALUES (:id,:name,:location,:device_id)", entry
            )
            db.execute(
                "INSERT INTO events VALUES (?,?)",
                (now(), f"Camera added · {camera.name}"),
            )
        return entry

    def remove(self, key):
        with self.connection() as db:
            row = db.execute(
                "DELETE FROM cameras WHERE id=? RETURNING name", (key,)
            ).fetchone()
            if row:
                db.execute("DELETE FROM zones WHERE camera_id=?", (key,))
                db.execute(
                    "INSERT INTO events VALUES (?,?)",
                    (now(), f"Camera removed · {row[0]}"),
                )
            return bool(row)

    def observe(self, ok, violation, uncertain):
        if ok + violation + uncertain:
            with self.connection() as db:
                db.execute(
                    """INSERT INTO samples VALUES (?,?,?,?) ON CONFLICT(day) DO UPDATE SET
                compliant=compliant+excluded.compliant, violation=violation+excluded.violation,
                uncertain=uncertain+excluded.uncertain""",
                    (now()[:10], ok, violation, uncertain),
                )

    def stats(self, days):
        today = datetime.now(UTC).date()
        trend = {
            str(today - timedelta(days=d)): {
                "incidents": 0,
                "compliant": 0,
                "violation": 0,
                "uncertain": 0,
            }
            for d in reversed(range(days))
        }
        start = next(iter(trend))
        distribution = {}
        with self.connection() as db:
            for day, kind, n in db.execute(
                """SELECT substr(timestamp,1,10), type, count(*) FROM incidents
                WHERE timestamp>=? AND status!='Dismissed' GROUP BY 1,2""",
                (start,),
            ):
                if day in trend:
                    trend[day]["incidents"] += n
                    distribution[kind] = distribution.get(kind, 0) + n
            for day, ok, bad, unknown in db.execute(
                "SELECT * FROM samples WHERE day>=?", (start,)
            ):
                if day in trend:
                    trend[day].update(compliant=ok, violation=bad, uncertain=unknown)
            events = [
                dict(r)
                for r in db.execute("SELECT * FROM events ORDER BY rowid DESC LIMIT 6")
            ]
            total = db.execute("SELECT count(*) FROM incidents").fetchone()[0]
            pending = db.execute(
                "SELECT count(*) FROM incidents WHERE status='Open'"
            ).fetchone()[0]

        def rate(good, bad):
            return round(100 * good / (good + bad), 1) if good + bad else None

        for data in trend.values():
            data["compliance"] = rate(data["compliant"], data["violation"])
        sums = {
            key: sum(d[key] for d in trend.values())
            for key in ("compliant", "violation", "uncertain")
        }
        return dict(
            total=total,
            pending=pending,
            compliance=rate(sums["compliant"], sums["violation"]),
            **sums,
            distribution=distribution,
            trend=[dict(day=k, **v) for k, v in trend.items()],
            events=events,
            recent=self.search(limit=5)["items"],
        )
