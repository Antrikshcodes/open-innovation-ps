"""Session-local, one-to-one IoU matching and conservative PPE attribution."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from app.schemas import Box

if TYPE_CHECKING:
    from .model import Detection


def overlap(a, b):
    x, y, r, d = a
    X, Y, R, D = b
    area = max(0, min(r, R) - max(x, X)) * max(0, min(d, D) - max(y, Y))
    return area / ((r - x) * (d - y) + (R - X) * (D - Y) - area)


def belongs(p: Detection, item: Detection, gear):
    x, y, r, b = p.box
    l, t, right, bottom = item.box
    cx, cy = (l + right) / 2, (t + bottom) / 2
    relative = (cy - y) / (b - y)
    # A torso-sized box may cover the whole worker. A head must be local.
    return (
        x <= cx <= r
        and (right - l) <= (r - x) * 1.1
        and (
            (-0.06 <= relative <= 0.32 and (bottom - t) <= (b - y) * 0.43)
            if gear == "helmet"
            else 0.18 <= relative <= 0.73
        )
    )


@dataclass
class Track:
    id: int
    box: Box
    missed: int = 0
    streak: dict = field(default_factory=dict)
    alerted: set = field(default_factory=set)

    def assess(self, gear, candidates):
        positive = [d for d in candidates if d.label == gear]
        negative = [d for d in candidates if d.label == "no_" + gear]
        result = {"label": "Uncertain detection", "confidence": None, "bbox": None}
        sign = 0
        if bool(positive) != bool(negative):
            best = max(candidates, key=lambda d: d.score)
            if best.score >= (0.5 if positive else 0.65):
                sign = 1 if positive else -1
                result.update(
                    label=gear.title() + (" detected" if positive else " not detected"),
                    confidence=best.score,
                    bbox=best.box,
                )
        old = self.streak.get(gear, 0)
        self.streak[gear] = old + sign if old * sign > 0 else sign
        if self.streak[gear] >= 3:
            self.alerted.discard(gear)
        alert = self.streak[gear] <= -3 and gear not in self.alerted
        if alert:
            self.alerted.add(gear)
        return result, alert


class Tracker:
    def __init__(self):
        self.tracks = {}
        self.serial = 0

    def update(self, detections):
        people = [p for p in detections if p.label == "person" and p.score >= 0.5]
        assigned = {}
        matches = sorted(
            (
                (overlap(tr.box, p.box), key, i)
                for key, tr in self.tracks.items()
                for i, p in enumerate(people)
            ),
            reverse=True,
        )
        used = set()
        for score, key, i in matches:
            if score >= 0.35 and key not in used and i not in assigned:
                assigned[i] = self.tracks[key]
                used.add(key)
        for key, tr in list(self.tracks.items()):
            if key not in used:
                tr.missed += 1
                tr.streak.clear()
                if tr.missed > 5:
                    del self.tracks[key]

        results = []
        for i, p in enumerate(people):
            if i not in assigned:
                self.serial += 1
                self.tracks[self.serial] = Track(self.serial, p.box)
                assigned[i] = self.tracks[self.serial]
            tr = assigned[i]
            tr.missed = 0
            tr.box = p.box
            row = {"track": tr.id, "bbox": p.box, "confidence": p.score, "alerts": []}
            for gear in ("helmet", "vest"):
                candidates = []
                ambiguous = False
                for hit in detections:
                    if hit.label not in (gear, "no_" + gear) or not belongs(
                        p, hit, gear
                    ):
                        continue
                    if sum(belongs(other, hit, gear) for other in people) != 1:
                        ambiguous = True
                    candidates.append(hit)
                row[gear], alert = tr.assess(gear, [] if ambiguous else candidates)
                if alert:
                    row["alerts"].append(gear)
            if any(tr.streak[g] <= -3 for g in ("helmet", "vest")):
                row["state"] = "violation"
            elif all(tr.streak[g] >= 3 for g in ("helmet", "vest")):
                row["state"] = "compliant"
            else:
                row["state"] = "uncertain"
            results.append(row)
        return results
