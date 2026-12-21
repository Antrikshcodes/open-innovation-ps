"""A bounded second opinion on ambiguous PPE, using the same pinned detector."""

from app.config import NEGATIVE_CONF, PERSON_CONF, PPE_CONF
from app.detection.model import Detection
from app.detection.tracking import belongs, overlap


def refine(frame, detections, infer):
    """Add unopposed cues from up to two upper-body views of tracked candidates."""
    height, width = frame.shape[:2]
    workers = sorted(
        (p for p in detections if p.label == "person" and p.score >= PERSON_CONF),
        key=lambda p: -p.score,
    )
    result = list(detections)
    for worker in workers[:2]:
        x, y, r, b = worker.box
        size = max(r - x, b - y)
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
            if gear not in ("helmet", "vest") or d.score < threshold:
                continue
            l, t, a, z = d.box
            if min(l, t, right - left - a, bottom - top - z) < 2:
                continue
            opposite = gear if negative else "no_" + gear
            if any(k.label == opposite and overlap(k.box, d.box) >= 0.2 for k in local):
                continue
            hit = Detection(d.label, d.score, (left+l, top+t, left+a, top+z))
            if not belongs(worker, hit, gear):
                continue
            if any(k.label == opposite and belongs(worker, k, gear) for k in detections):
                continue
            if any(k.label == hit.label and k.score >= threshold
                   and overlap(hit.box, k.box) >= 0.35 for k in result):
                continue
            result.append(hit)
    return result
