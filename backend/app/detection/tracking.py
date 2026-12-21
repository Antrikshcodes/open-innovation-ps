"""Session-local, one-to-one IoU matching and conservative PPE attribution."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from app.config import NEGATIVE_CONF, PERSON_CONF, PPE_CONF
from app.schemas import Box

if TYPE_CHECKING:
    from .model import Detection


def overlap(a, b):
    x, y, r, d = a
    X, Y, R, D = b
    area = max(0, min(r, R) - max(x, X)) * max(0, min(d, D) - max(y, Y))
    return area / ((r - x) * (d - y) + (R - X) * (D - Y) - area)


def coverage(p, item):
    l, t, r, b = item.box
    x, y, right, bottom = p.box
    area = max(0, min(r, right) - max(x, l)) * max(0, min(b, bottom) - max(y, t))
    return area / ((r - l) * (b - t))


def belongs(p: Detection, item: Detection, gear):
    x, y, r, b = p.box
    l, t, right, bottom = item.box
    cx, cy = (l + right) / 2, (t + bottom) / 2
    relative = (cy - y) / (b - y)
    # A torso-sized box may cover the whole worker. A head must be local.
    return (
        x <= cx <= r
        and coverage(p, item) >= 0.60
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
    recent: dict = field(default_factory=dict)
    alerted: set = field(default_factory=set)

    velocity: tuple[float, float] = (0, 0)

    def affinity(self, box):
        # Predict through short dropouts without discarding the last measured overlap.
        step = min(self.missed + 1, 3)
        predicted = tuple(
            v + self.velocity[i % 2] * step for i, v in enumerate(self.box)
        )
        return max(overlap(self.box, box) * 0.95, overlap(predicted, box))

    def measure(self, box):
        dt = 1 + self.missed
        self.velocity = tuple(
            0.7 * ((box[i] + box[i + 2]) - (self.box[i] + self.box[i + 2])) / (2 * dt)
            + 0.3 * self.velocity[i]
            for i in (0, 1)
        )
        self.missed = 0
        self.box = box

    def assess(self, gear, candidates, reason=None):
        positive = [d for d in candidates if d.label == gear]
        negative = [d for d in candidates if d.label == "no_" + gear]
        result = {"label": "Uncertain detection", "confidence": None, "bbox": None}
        sign = 0
        if not reason and positive and negative:
            reason = "Conflicting cues"
        elif not reason and not candidates:
            reason = "No matching cue"
        elif not reason:
            reason = "Below confidence threshold"
            best = max(candidates, key=lambda d: d.score)
            if best.score >= (PPE_CONF if positive else NEGATIVE_CONF):
                reason = None
                sign = 1 if positive else -1
                result.update(
                    label=gear.title() + (" detected" if positive else " not detected"),
                    class_name=best.label,
                    rechecked=best.rechecked,
                    confidence=best.score,
                    bbox=best.box,
                )
        old = self.streak.get(gear, 0)
        self.streak[gear] = old + sign if old * sign > 0 else sign
        history = self.recent.get(gear, []) if old * sign > 0 else []
        sample = (result["confidence"], result.get("rechecked", False))
        self.recent[gear] = (history + [sample])[-3:] if sign else []
        if self.streak[gear] >= 3:
            self.alerted.discard(gear)
        alert = self.streak[gear] <= -3 and gear not in self.alerted
        if alert:
            self.alerted.add(gear)
            result["trigger_scores"] = [score for score, _ in self.recent[gear]]
            result["trigger_rechecks"] = [used for _, used in self.recent[gear]]
        result.update(reason=reason, samples=min(3, abs(self.streak[gear])))
        return result, alert


class Tracker:
    def __init__(self):
        self.tracks = {}
        self.serial = 0

    def update(self, detections, frame_size=None):
        detections = list(detections)
        # A repeated box cannot create a second episode. Keep distinct silhouettes.
        people = []
        candidates = sorted(
            (p for p in detections if p.label == "person" and p.score >= PERSON_CONF),
            key=lambda p: -p.score,
        )
        for person in candidates:
            if all(overlap(person.box, p.box) < 0.97 for p in people):
                people.append(person)
        people.sort(key=detections.index)
        assigned = {}
        matches = sorted(
            (
                (tr.affinity(p.box) * (1 - 0.06 * tr.missed), key, i)
                for key, tr in self.tracks.items()
                for i, p in enumerate(people)
            ),
            reverse=True,
        )
        # Don't carry a two-sample streak through a crossing with two viable IDs.
        contested = set()
        best = {}
        for score, key, i in matches:
            if score < 0.35:
                break
            for side in (("track", key), ("box", i)):
                top, owner, index = best.setdefault(side, (score, key, i))
                if score >= top - 0.05 and (score, key, i) != (top, owner, index):
                    contested.update((index, i))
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
            tr.measure(p.box)
            if i in contested:
                tr.streak.clear()
            row = {"track": tr.id, "bbox": p.box, "confidence": p.score, "alerts": []}
            for gear in ("helmet", "vest"):
                candidates = []
                reason = None
                for hit in detections:
                    if hit.label not in (gear, "no_" + gear) or not belongs(
                        p, hit, gear
                    ):
                        continue
                    if any(other is not p and coverage(other, hit) >= 0.60 for other in people):
                        reason = "Overlapping workers"
                    if frame_size and hit.label.startswith("no_"):
                        width, height = frame_size
                        x, y, r, b = hit.box
                        if min(x, y, width - r, height - b) <= 1 or (
                            gear == "helmet" and p.box[1] <= 1
                        ):
                            reason = "Cropped view"
                        elif min(r - x, b - y) < 8:
                            reason = "Too little detail"
                    candidates.append(hit)
                row[gear], alert = tr.assess(gear, candidates, reason)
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
