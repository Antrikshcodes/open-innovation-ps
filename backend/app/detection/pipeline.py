import base64
from dataclasses import asdict

import cv2

from app.detection.risk import Risk
from app.schemas import Incident
from app.storage.repository import now

from .overlay import annotate
from .tracking import Tracker


def preview(frame):
    h, w = frame.shape[:2]
    scale = 1280 / max(w, h)
    if scale >= 1:
        return frame
    return cv2.resize(frame, (round(w * scale), round(h * scale)),
                      interpolation=cv2.INTER_AREA)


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
        frame = preview(frame)
        ph, pw = frame.shape[:2]

        def source_box(box):
            if box is None:
                return None
            return tuple(max(0, min(limit, round(v * limit / size)))
                         for v, limit, size in zip(box, (w, h, w, h), (pw, ph, pw, ph)))

        hits = self.model.predict(frame)
        people = self.tracker.update(hits, (pw, ph))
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
            annotate(
                frame,
                people,
                machines,
                zones,
                credit_rows=30 if self.camera_id == "training" else 0,
            ),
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
                cue = "no-hardhat" if gear == "helmet" else "no-safety vest"
                scores = ", ".join(
                    f"{score:.1%}" + (" on crop" if cropped else "")
                    for score, cropped in zip(hit["trigger_scores"], hit["trigger_rechecks"])
                )
                incident = Incident(
                    type=hit["label"],
                    **context,
                    worker_id=person["track"],
                    confidence=hit["confidence"],
                    severity="High" if gear == "helmet" else "Medium",
                    bbox=person["bbox"],
                    description=(
                        f"Model classified {cue} on track W{person['track']} over three "
                        f"consecutive samples ({scores}, oldest first). "
                        "Confidence and image refer to the last sample. "
                        "Review visibility and site rules before acting."
                    ),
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
        for person in people:
            for item in (person, person["helmet"], person["vest"]):
                item["source_bbox"] = source_box(item["bbox"])
        return {
            "source_width": w,
            "source_height": h,
            "timestamp": observed_at,
            "offset": offset,
            "width": frame.shape[1],
            "height": frame.shape[0],
            "detections": [dict(asdict(hit), source_bbox=source_box(hit.box)) for hit in hits],
            "workers": people,
            "session_id": self.session_id,
            "camera_id": self.camera_id,
            "machinery": [dict(asdict(m), source_bbox=source_box(m.bbox)) for m in machines],
            "zones": zones,
            "incidents": incidents,
            "count": self.count,
            "preview": base64.b64encode(image).decode("ascii"),
        }
