import json
from uuid import uuid4


class Zones:
    rehearsal = False

    def valid_camera(self, key):
        if key == "training":
            return self.rehearsal
        return key in ("default", "upload") or any(
            c["id"] == key for c in self.cameras()
        )

    def zones(self, camera=None):
        with self.connection() as db:
            rows = db.execute(
                "SELECT * FROM zones"
                + (" WHERE camera_id=?" if camera else "")
                + " ORDER BY name",
                (camera,) if camera else (),
            )
            return [
                dict(
                    dict(row),
                    points=json.loads(row["points"]),
                    enabled=bool(row["enabled"]),
                )
                for row in rows
            ]

    def save_zone(self, body, key=None):
        with self.connection() as db:
            args = (
                body.camera_id,
                body.name,
                body.severity,
                int(body.enabled),
                body.reference,
                json.dumps(body.points),
            )
            if key is None:
                key = uuid4().hex
                db.execute(
                    "INSERT INTO zones (camera_id,name,severity,enabled,reference,points,id) VALUES (?,?,?,?,?,?,?)",
                    (*args, key),
                )
            elif not db.execute(
                "UPDATE zones SET camera_id=?,name=?,severity=?,enabled=?,reference=?,points=? WHERE id=?",
                (*args, key),
            ).rowcount:
                return None
        return {"id": key, **body.model_dump()}

    def delete_zone(self, key):
        with self.connection() as db:
            return bool(db.execute("DELETE FROM zones WHERE id=?", (key,)).rowcount)
