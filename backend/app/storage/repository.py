from app.services.events import Events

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
        self.events = Events()
        self.root = root
        root.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS reviews(id TEXT PRIMARY KEY,incident_id TEXT,timestamp TEXT,status TEXT,notes TEXT,resolution TEXT);
            CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY,source TEXT,camera_id TEXT,started TEXT,ended TEXT,workers INTEGER,incidents INTEGER);
            CREATE TABLE IF NOT EXISTS reports(id TEXT PRIMARY KEY,created TEXT,kind TEXT,start_day TEXT,end_day TEXT,scope TEXT,total INTEGER,format TEXT);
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

            existing = {r["name"] for r in db.execute("PRAGMA table_info(incidents)")}
            for col in (
                "camera_id",
                "session_id",
                "worker_id",
                "machine_id",
                "machine",
                "zone_id",
                "zone_name",
                "notes",
                "resolution",
                "resolved_at",
            ):
                if col not in existing:
                    dtype = "INTEGER" if col in ("worker_id", "machine_id") else "TEXT"
                    db.execute(f"ALTER TABLE incidents ADD COLUMN {col} {dtype}")
            db.execute(
                "CREATE INDEX IF NOT EXISTS incident_zone ON incidents(zone_id,timestamp)"
            )
            db.execute(
                "CREATE INDEX IF NOT EXISTS incident_session ON incidents(session_id,worker_id)"
            )

            db.executescript("""
            CREATE INDEX IF NOT EXISTS timeline_points ON incidents(session_id,"offset",timestamp) WHERE evidence IS NOT NULL;
            CREATE INDEX IF NOT EXISTS incident_status ON incidents(status,timestamp);
            CREATE INDEX IF NOT EXISTS incident_camera ON incidents(camera_id,timestamp);
            CREATE INDEX IF NOT EXISTS review_history ON reviews(incident_id,timestamp);
            CREATE INDEX IF NOT EXISTS session_recent ON sessions(started);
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
            db.execute(
                "INSERT INTO events (timestamp,message) VALUES (?,?)", (now(), message)
            )

    def write_image(self, key, image):
        (self.root / f"{key}.jpg").write_bytes(image)

    def discard_image(self, key):
        (self.root / f"{key}.jpg").unlink(missing_ok=True)

    def add(self, item: Incident, image: bytes | None = None, *, observed_at=None):
        key = uuid4().hex
        entry = dict(
            id=key,
            timestamp=observed_at or now(),
            **item.model_dump(),
            status="Open",
            evidence=None,
            notes="",
            resolution="",
            resolved_at=None,
        )
        entry["bbox"] = json.dumps(item.bbox)
        stored = False
        try:
            if image:
                self.write_image(key, image)
                stored = True
                entry["evidence"] = f"/api/incidents/{key}/evidence"
            with self.connection() as db:
                # All keys come from the fixed Incident model and server-managed fields.
                columns = ",".join(f'"{col}"' for col in entry)
                slots = ",".join("?" for _ in entry)
                db.execute(
                    f"INSERT INTO incidents ({columns}) VALUES ({slots})",
                    tuple(entry.values()),
                )
                db.execute(
                    "INSERT INTO events (timestamp,message) VALUES (?,?)",
                    (entry["timestamp"], f"{item.type} · {item.source}"),
                )
        except Exception:
            if stored:
                self.discard_image(key)
            raise
        self.events.emit("created", entry)
        return dict(unpack(entry), reviews=[])

    def get(self, key):
        with self.connection() as db:
            row = db.execute("SELECT * FROM incidents WHERE id=?", (key,)).fetchone()
            if not row:
                return None
            item = unpack(row)
            item["reviews"] = [
                dict(r)
                for r in db.execute(
                    "SELECT * FROM reviews WHERE incident_id=? ORDER BY timestamp DESC,rowid DESC",
                    (key,),
                )
            ]
            return item

    def evidence(self, key):
        item = self.get(key)
        if item and item["evidence"]:
            return self.root / f"{item['id']}.jpg"

    def search(
        self,
        q="",
        kind=None,
        status=None,
        severity=None,
        limit=50,
        offset=0,
        zone_id=None,
        camera_id=None,
        session_id=None,
        worker_id=None,
    ):
        conditions = []
        params = []
        if q.strip():
            conditions.append(
                "instr(lower(id||' '||source||' '||type||' '||description||' '||coalesce(zone_name,'')||' '||coalesce(notes,'')||' '||coalesce(session_id,'')),lower(?))>0"
            )
            params.append(q.strip())
        for col, value in [
            ("type", kind),
            ("status", status),
            ("severity", severity),
            ("zone_id", zone_id),
            ("camera_id", camera_id),
            ("session_id", session_id),
            ("worker_id", worker_id),
        ]:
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

    def review(self, key, status, notes="", resolution=""):
        timestamp = now()
        with self.connection() as db:
            if db.execute(
                "UPDATE incidents SET status=?,notes=?,resolution=?,resolved_at=? WHERE id=?",
                (
                    status,
                    notes,
                    resolution,
                    timestamp if status == "Resolved" else None,
                    key,
                ),
            ).rowcount:
                db.execute(
                    "INSERT INTO reviews (id,incident_id,timestamp,status,notes,resolution) VALUES (?,?,?,?,?,?)",
                    (uuid4().hex, key, timestamp, status, notes, resolution),
                )
                db.execute(
                    "INSERT INTO events (timestamp,message) VALUES (?,?)",
                    (now(), f"Incident {key[:8]} · {status}"),
                )
        item = self.get(key)
        if item:
            self.events.emit("updated", item)
        return item

    def cameras(self):
        with self.connection() as db:
            return [dict(r) for r in db.execute("SELECT * FROM cameras ORDER BY name")]

    def register(self, camera: Camera):
        entry = dict(id=uuid4().hex, **camera.model_dump())
        with self.connection() as db:
            db.execute(
                "INSERT INTO cameras (id,name,location,device_id) VALUES (?,?,?,?)",
                (entry["id"], entry["name"], entry["location"], entry["device_id"]),
            )
            db.execute(
                "INSERT INTO events (timestamp,message) VALUES (?,?)",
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
                    "INSERT INTO events (timestamp,message) VALUES (?,?)",
                    (now(), f"Camera removed · {row[0]}"),
                )
            return bool(row)

    def observe(self, ok, violation, uncertain):
        if ok + violation + uncertain:
            with self.connection() as db:
                db.execute(
                    """INSERT INTO samples (day,compliant,violation,uncertain) VALUES (?,?,?,?) ON CONFLICT(day) DO UPDATE SET
                compliant=compliant+excluded.compliant, violation=violation+excluded.violation,
                uncertain=uncertain+excluded.uncertain""",
                    (now()[:10], ok, violation, uncertain),
                )

    def assessed(self, start, end):
        """Only sample counts are needed to answer the PPE question."""
        with self.connection() as db:
            row = db.execute(
                """SELECT COALESCE(SUM(compliant),0) AS good,
                          COALESCE(SUM(violation),0) AS bad
                   FROM samples WHERE day BETWEEN ? AND ?""",
                (str(start), str(end)),
            ).fetchone()
        return int(row["good"]), int(row["bad"])

    def stats(self, days, end=None):
        today = end or datetime.now(UTC).date()
        until = str(today + timedelta(days=1))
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
                WHERE timestamp>=? AND timestamp<? AND status!='Dismissed' GROUP BY 1,2""",
                (start, until),
            ):
                if day in trend:
                    trend[day]["incidents"] += n
                    distribution[kind] = distribution.get(kind, 0) + n
            for day, ok, bad, unknown in db.execute(
                "SELECT * FROM samples WHERE day>=? AND day<?", (start, until)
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

    def start_session(self, s):
        with self.connection() as db:
            db.execute(
                "INSERT INTO sessions (id,source,camera_id,started,workers,incidents) VALUES (?,?,?,?,0,0)",
                (s["id"], s["source"], s["camera"], s["started"]),
            )

            db.execute(
                "INSERT INTO events (timestamp,message) VALUES (?,?)",
                (s["started"], f"Monitoring started · {s['source']}"),
            )

    def end_session(self, s):
        with self.connection() as db:
            db.execute(
                "UPDATE sessions SET ended=?,workers=?,incidents=? WHERE id=?",
                (now(), s["workers"], s["count"], s["id"]),
            )

            db.execute(
                "INSERT INTO events (timestamp,message) VALUES (?,?)",
                (now(), f"Monitoring stopped · {s['source']}"),
            )

    def timeline(self, key, offset=0, limit=60, open_only=False):
        """Bounded evidence index. Client-submitted incidents cannot attach evidence."""
        with self.connection() as db:
            session = db.execute("SELECT * FROM sessions WHERE id=?", (key,)).fetchone()
            if session is None:
                return None
            condition = " FROM incidents WHERE session_id=? AND evidence IS NOT NULL"
            counts = db.execute(
                """
                SELECT count(*) AS total,
                count(CASE WHEN status='Open' THEN 1 END) AS pending,
                count(CASE WHEN severity='High' AND status='Open' THEN 1 END) AS high_open,
                count(DISTINCT worker_id) AS tracks
            """
                + condition,
                (key,),
            ).fetchone()
            if open_only:
                condition += " AND status='Open'"
            items = db.execute(
                """
                SELECT id,source,type,status,severity,timestamp,"offset",evidence,
                worker_id,zone_name,machine,machine_id,description,confidence,bbox
            """
                + condition
                + ' ORDER BY "offset",timestamp,rowid LIMIT ? OFFSET ?',
                (key, limit, offset),
            )
            return {
                "session": dict(session),
                "summary": dict(counts),
                "items": [unpack(r) for r in items],
            }

    def sessions(self):
        with self.connection() as db:
            return [
                dict(r)
                for r in db.execute(
                    "SELECT * FROM sessions ORDER BY started DESC LIMIT 50"
                )
            ]

    def records(self, start, until, camera=None, zone=None):
        query = "SELECT * FROM incidents WHERE timestamp>=? AND timestamp<?"
        args = [start, until]
        if camera:
            query += " AND camera_id=?"
            args.append(camera)
        if zone:
            query += " AND zone_id=?"
            args.append(zone)
        with self.connection() as db:
            return [
                unpack(r)
                for r in db.execute(query + " ORDER BY timestamp DESC,rowid DESC", args)
            ]
