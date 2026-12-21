import base64
from dataclasses import asdict

import cv2
import numpy as np

from app.detection.risk import Risk
from app.schemas import Incident
from app.storage.repository import now

from .tracking import Tracker

COLORS = {
    "violation": (40, 110, 255),
    "compliant": (118, 210, 55),
    "uncertain": (216, 206, 180),
}


def annotate(frame, people, machines, zones):
    h, w = frame.shape[:2]
    for zone in zones:
        poly = np.round(np.asarray(zone["points"]) * [w - 1, h - 1]).astype(np.int32)
        color = (50, 138, 255) if zone["severity"] == "High" else (63, 211, 242)
        cv2.polylines(frame, [poly], True, color, 2, cv2.LINE_AA)
        x, y = poly[0]
        cv2.putText(
            frame,
            zone["name"][:32],
            (int(x), max(18, int(y))),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color,
            2,
        )
    for m in machines:
        l, t, r, b = m.bbox
        color = (255, 200, 92)
        cv2.rectangle(frame, (l, t), (r, b), color, 2)
        cv2.putText(
            frame,
            f"M{m.id} {m.label} {m.confidence:.0%}",
            (l, max(t, 16)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.52,
            color,
            2,
        )
    for p in people:
        x, y, r, b = p["bbox"]
        color = COLORS["violation" if p["zones"] or p["near"] else p["state"]]
        cv2.circle(frame, ((x + r) // 2, b), 4, color, -1)
        cv2.rectangle(frame, (x, y), (r, b), color, 2)
        lines = [f"#{p['track']} Person {p['confidence']:.0%}"]
        for gear in ("helmet", "vest"):
            match = p[gear]
            if match["bbox"]:
                l, t, right, bottom = match["bbox"]
                cv2.rectangle(frame, (l, t), (right, bottom), color, 1)
                lines.append(f"{match['label']} {match['confidence']:.0%}")
            else:
                lines.append(gear.title() + " uncertain")
        x = max(0, min(x, frame.shape[1] - 195))
        top = max(0, y - 54)
        for index, text in enumerate(lines):
            ty = top + index * 17
            cv2.rectangle(frame, (x, ty), (x + 190, ty + 17), (30, 25, 21), -1)
            cv2.putText(
                frame,
                text,
                (x + 3, ty + 13),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.43,
                color,
                1,
                cv2.LINE_AA,
            )
    return frame


class Pipeline:
    def __init__(
        self, model, repo, source, session_id=None, camera_id="default", threshold=0.025
    ):
        self.risk = Risk(threshold)
        self.session_id = session_id
        self.camera_id = camera_id
        self.model = model
        self.repo = repo
        self.source = source
        self.tracker = Tracker()
        self.count = 0

    def cut(self):
        """Drop episode and motion history across known scene cuts. Never reuse IDs."""
        self.tracker.tracks.clear()
        self.risk.tracks.clear()
        self.risk.inside.clear()
        self.risk.near.clear()

    def process(self, frame, offset=None):
        observed_at = now()
        h, w = frame.shape[:2]
        scale = min(1, 1280 / max(w, h))
        if scale < 1:
            frame = cv2.resize(
                frame,
                (round(w * scale), round(h * scale)),
                interpolation=cv2.INTER_AREA,
            )
        hits = self.model.predict(frame)
        people = self.tracker.update(hits)
        zones = [z for z in self.repo.zones(self.camera_id) if z["enabled"]]
        machines = self.risk.machines(hits)
        context = {
            "session_id": self.session_id,
            "camera_id": self.camera_id,
            "source": self.source,
            "offset": offset,
        }
        events = self.risk.evaluate(
            people,
            self.tracker.tracks,
            machines,
            zones,
            frame.shape[1],
            frame.shape[0],
            context,
        )
        ok, encoded = cv2.imencode(
            ".jpg",
            annotate(frame, people, machines, zones),
            [cv2.IMWRITE_JPEG_QUALITY, 82],
        )
        if not ok:
            raise ValueError("Unable to encode frame.")
        image = encoded.tobytes()
        incidents = [
            self.repo.add(event, image, observed_at=observed_at) for event in events
        ]
        for person in people:
            for gear in person["alerts"]:
                hit = person[gear]
                incident = Incident(
                    type=hit["label"],
                    **context,
                    worker_id=person["track"],
                    confidence=hit["confidence"],
                    severity="High" if gear == "helmet" else "Medium",
                    bbox=person["bbox"],
                    description=f"Explicit negative PPE class across three samples on track {person['track']}. Review the evidence before acting.",
                )
                incidents.append(
                    self.repo.add(incident, image, observed_at=observed_at)
                )
        self.count += len(incidents)
        self.repo.observe(
            *(
                sum(p["state"] == state for p in people)
                for state in ("compliant", "violation", "uncertain")
            )
        )
        return {
            "timestamp": observed_at,
            "offset": offset,
            "width": frame.shape[1],
            "height": frame.shape[0],
            "detections": [asdict(hit) for hit in hits],
            "workers": people,
            "session_id": self.session_id,
            "camera_id": self.camera_id,
            "machinery": [asdict(m) for m in machines],
            "zones": zones,
            "incidents": incidents,
            "count": self.count,
            "preview": base64.b64encode(image).decode("ascii"),
        }
