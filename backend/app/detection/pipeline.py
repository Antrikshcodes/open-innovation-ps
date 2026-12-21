import base64
from dataclasses import asdict

import cv2

from app.schemas import Incident
from app.storage.repository import now

from .tracking import Tracker

COLORS = {
    "violation": (40, 110, 255),
    "compliant": (118, 210, 55),
    "uncertain": (216, 206, 180),
}


def annotate(frame, people):
    for p in people:
        x, y, r, b = p["bbox"]
        color = COLORS[p["state"]]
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
    def __init__(self, model, repo, source):
        self.model = model
        self.repo = repo
        self.source = source
        self.tracker = Tracker()
        self.count = 0

    def process(self, frame, offset=None):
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
        ok, encoded = cv2.imencode(
            ".jpg", annotate(frame, people), [cv2.IMWRITE_JPEG_QUALITY, 82]
        )
        if not ok:
            raise ValueError("Unable to encode frame.")
        image = encoded.tobytes()
        incidents = []
        for person in people:
            for gear in person["alerts"]:
                hit = person[gear]
                incident = Incident(
                    type=hit["label"],
                    source=self.source,
                    confidence=hit["confidence"],
                    severity="High" if gear == "helmet" else "Medium",
                    bbox=person["bbox"],
                    offset=offset,
                    description=f"Explicit negative PPE class across three samples on track {person['track']}. Review the evidence before acting.",
                )
                incidents.append(self.repo.add(incident, image))
        self.count += len(incidents)
        self.repo.observe(
            *(
                sum(p["state"] == state for p in people)
                for state in ("compliant", "violation", "uncertain")
            )
        )
        return {
            "timestamp": now(),
            "offset": offset,
            "width": frame.shape[1],
            "height": frame.shape[0],
            "detections": [asdict(hit) for hit in hits],
            "workers": people,
            "incidents": incidents,
            "count": self.count,
            "preview": base64.b64encode(image).decode("ascii"),
        }
