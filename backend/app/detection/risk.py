"""Session-local machine tracking and reviewable image-plane events."""

from dataclasses import dataclass

from app.config import MACHINE_CONF
from app.detection.geometry import anchor, contains, gap
from app.detection.tracking import overlap
from app.schemas import Incident

MACHINES = {
    "excavator": "Excavator",
    "excavators": "Excavator",
    "truck": "Truck",
    "dumptruck": "Dump truck",
    "wheelloader": "Wheel loader",
}


@dataclass
class Machine:
    id: int
    label: str
    bbox: tuple
    confidence: float
    missed: int = 0


class Risk:
    def __init__(self, threshold=0.025):
        self.threshold = threshold
        self.serial = 0
        self.tracks = {}
        self.inside = set()
        self.near = {}

    def machines(self, detections):
        for tr in self.tracks.values():
            tr.missed += 1
        for hit in sorted(detections, key=lambda d: -d.score):
            if hit.label not in MACHINES.values() or hit.score < MACHINE_CONF:
                continue
            candidates = [
                m for m in self.tracks.values() if m.missed and m.label == hit.label
            ]
            best = max(candidates, key=lambda m: overlap(m.bbox, hit.box), default=None)
            if best and overlap(best.bbox, hit.box) >= 0.30:
                best.bbox = hit.box
                best.confidence = hit.score
                best.missed = 0
            else:
                self.serial += 1
                self.tracks[self.serial] = Machine(
                    self.serial, hit.label, hit.box, hit.score
                )
        self.tracks = {k: v for k, v in self.tracks.items() if v.missed <= 5}
        return [m for m in self.tracks.values() if not m.missed]

    def evaluate(self, people, active_ids, machines, zones, width, height, context):
        current = {z["id"] for z in zones}
        self.inside = {k for k in self.inside if k[0] in active_ids and k[1] in current}
        visible = {p["track"] for p in people}
        self.near = {
            k: v
            for k, v in self.near.items()
            if k[0] in active_ids
            and k[1] in self.tracks
            and (v >= 3 or (k[0] in visible and not self.tracks[k[1]].missed))
        }
        events = []
        for person in people:
            track = person["track"]
            data = dict(context, worker_id=track, bbox=person["bbox"])
            person["zones"] = []
            person["near"] = []
            for z in zones:
                key = (track, z["id"])
                point = anchor(person["bbox"], width, height, z["reference"])
                if not contains(z["points"], point):
                    self.inside.discard(key)
                    continue
                person["zones"].append(z["id"])
                if key not in self.inside:
                    self.inside.add(key)
                    events.append(
                        Incident(
                            **data,
                            type="Restricted zone entry",
                            severity=z["severity"],
                            zone_id=z["id"],
                            zone_name=z["name"],
                            confidence=person["confidence"],
                            description=f"Worker {track} observed inside {z['name']} using the {z['reference']} point. Review recommended.",
                        )
                    )
            for m in machines:
                key = (track, m.id)
                distance = gap(person["bbox"], m.bbox, width, height)
                if distance > self.threshold:
                    self.near.pop(key, None)
                    continue
                person["near"].append(m.id)
                self.near[key] = self.near.get(key, 0) + 1
                if self.near[key] == 3:
                    events.append(
                        Incident(
                            **data,
                            type="Potential proximity risk",
                            severity="High",
                            machine=m.label,
                            machine_id=m.id,
                            confidence=min(m.confidence, person["confidence"]),
                            description=f"Worker {track} and {m.label} {m.id} within {self.threshold:.1%} of the frame diagonal in three samples. Visual estimate only. Review recommended.",
                        )
                    )
        return events
