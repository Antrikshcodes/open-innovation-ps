"""A bounded second opinion on ambiguous PPE, using the same pinned detector."""

from app.config import NEGATIVE_CONF, PERSON_CONF, PPE_CONF
from app.detection.model import Detection
from app.detection.tracking import belongs, overlap


class FocusedPredictor:
    """Per-job adapter. Share weights and locking with normal sessions."""

    def __init__(self, model):
        self.model = model

    def predict(self, frame):
        hits = self.model.predict(frame)
        return refine(frame, hits, self.model.predict)


def refine(frame, detections, infer):
    """Recheck unresolved items on at most two people per sampled frame."""
    height, width = frame.shape[:2]
    workers = sorted(
        (p for p in detections if p.label == "person" and p.score >= PERSON_CONF),
        key=lambda p: -p.score,
    )
    result = list(detections)
    for worker in workers[:2]:
        x, y, r, b = worker.box
        size = max(r - x, b - y)
        # Large workers already have substantial detail in the full-frame pass.
        # Never promote a new positive from an enlarged view of a large subject.
        allow_positive = size < max(width, height) * 0.45
        needed = set()
        for gear in ("helmet", "vest"):
            matches = [k for k in detections if k.label in (gear, "no_" + gear)
                       and belongs(worker, k, gear)]
            if not any(k.score >= (PPE_CONF if k.label == gear else NEGATIVE_CONF)
                       for k in matches):
                needed.add(gear)
        if not needed:
            continue
        side = max(r - x, 0.75 * size)
        cx, cy = (x + r) / 2, y + 0.27 * size
        left, top = max(0, round(cx - side/2)), max(0, round(cy - side/2))
        right, bottom = min(width, round(cx + side/2)), min(height, round(cy + side/2))
        if min(right - left, bottom - top) < 16:
            continue
        crop = frame[top:bottom, left:right]
        local = infer(crop)
        for d in local:
            negative = d.label.startswith("no_")
            gear = d.label.removeprefix("no_")
            threshold = NEGATIVE_CONF if negative else PPE_CONF
            if gear not in needed or d.score < threshold or (not negative and not allow_positive):
                continue
            l, t, a, z = d.box
            if min(l, t, right - left - a, bottom - top - z) < 2:
                continue
            opposite = gear if negative else "no_" + gear
            if any(k.label == opposite and overlap(k.box, d.box) >= 0.2 for k in local):
                continue
            hit = Detection(d.label, d.score, (left+l, top+t, left+a, top+z), rechecked=True)
            if not belongs(worker, hit, gear):
                continue
            if any(k.label == opposite and belongs(worker, k, gear) for k in detections):
                continue
            if any(k.label == hit.label and k.score >= threshold
                   and overlap(hit.box, k.box) >= 0.35 for k in result):
                continue
            result.append(hit)
    return result
