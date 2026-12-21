"""Render the same review cues in the monitor and in stored evidence."""

import cv2
import numpy as np

from .geometry import anchor

INK = (30, 25, 21)
WHITE = (240, 244, 245)
ALERT = (72, 87, 255)
AMBER = (50, 162, 255)
GREEN = (150, 222, 74)
BLUE = (255, 202, 85)
MUTED = (202, 196, 186)
FONT = cv2.FONT_HERSHEY_SIMPLEX
AA = cv2.LINE_AA


def intersection(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(
        0, min(a[3], b[3]) - max(a[1], b[1])
    )


def position(box, size, bounds, occupied, subjects):
    """Prefer the top edge, then sides, minimizing occlusion of people and tags."""
    l, t, r, b = box
    w, h = size
    width, height = bounds

    def fit(x, y):
        x = max(0, min(x, width - w))
        y = max(0, min(y, height - h))
        return (x, y, x + w, y + h)

    candidates = [
        fit(l, t - h),
        fit(r - w, t - h),
        fit(r, t),
        fit(l - w, t),
        fit(l, b),
        fit(r - w, b),
        fit(l, b - h),
    ]
    return min(
        candidates,
        key=lambda rect: (
            sum(intersection(rect, p) for p in occupied),
            sum(intersection(rect, p) for p in subjects),
        ),
    )


def nearest(a, b):
    """The endpoints correspond to the two-dimensional gap used by Risk."""

    def axis(i):
        low, high = max(a[i], b[i]), min(a[i + 2], b[i + 2])
        if low <= high:
            mid = (low + high) // 2
            return mid, mid
        return (high, low) if a[i] < b[i] else (low, high)

    x1, x2 = axis(0)
    y1, y2 = axis(1)
    return (x1, y1), (x2, y2)


def gear_text(match, gear):
    if match["confidence"] is None:
        return gear + " ?"
    prefix = "No " if " not detected" in match["label"] else ""
    if prefix and match.get("samples", 3) < 3:
        return f"{prefix}{gear}? {match['confidence']:.0%}"
    return f"{prefix}{gear} {match['confidence']:.0%}"


def annotate(frame, people, machines, zones, *, credit_rows=0):
    h, w = frame.shape[:2]
    # Keep inference and zone coordinates in full-frame space. Clip only drawing.
    original = frame
    if 0 < credit_rows < h:
        frame = frame[:-credit_rows]
    usable = frame.shape[0]
    scale = min(0.59, max(0.38, w / 1900))
    row = round(40 * scale)
    subjects = [p["bbox"] for p in people]
    occupied = []

    def badge(box, lines, color):
        def measure(s):
            return cv2.getTextSize(s, FONT, scale, 1)[0][0]

        fitted = []
        for line in lines:
            line = line.encode("ascii", "replace").decode()
            while line and measure(line) > w - 18:
                line = line[:-1]
            fitted.append(line)
        width = min(w, max(map(measure, fitted)) + 18)
        height = min(usable, len(lines) * row + 4)
        rect = position(box, (width, height), (w, usable), occupied, subjects)
        occupied.append(rect)
        x, y, right, bottom = rect
        cv2.rectangle(frame, (x, y), (right - 1, bottom - 1), INK, -1)
        cv2.rectangle(frame, (x, y), (x + 3, bottom - 1), color, -1)
        for i, line in enumerate(fitted):
            cv2.putText(
                frame,
                line,
                (x + 10, y + (i + 1) * row - 4),
                FONT,
                scale,
                WHITE if i == 0 else (222, 223, 223),
                1,
                AA,
            )

    zone_colors = {}
    labels = []
    if zones:
        tint = frame.copy()
        for z in zones:
            color = ALERT if z["severity"] == "High" else AMBER
            zone_colors[z["id"]] = color
            poly = np.round(np.asarray(z["points"]) * [w - 1, h - 1]).astype(np.int32)
            cv2.fillPoly(tint, [poly], color)
            cv2.polylines(frame, [poly], True, color, 2, AA)
            x, y, width, height = cv2.boundingRect(poly)
            labels.append(
                ((x, y, x + width, y + height), ["ZONE / " + z["name"][:32]], color)
            )
        cv2.addWeighted(frame, 0.91, tint, 0.09, 0, frame)
    equipment = {m.id: m for m in machines}
    for m in machines:
        l, t, r, b = m.bbox
        cv2.rectangle(frame, (l, t), (r, b), BLUE, 2, AA)
        labels.append((m.bbox, [f"M{m.id}  {m.label}  {m.confidence:.0%}"], BLUE))
    workers = []
    for p in people:
        box = p["bbox"]
        l, t, r, b = box
        high = (
            p["near"]
            or ALERT in (zone_colors[k] for k in p["zones"])
            or (p["state"] == "violation"
                and p["helmet"].get("samples", 3) >= 3
                and " not detected" in p["helmet"]["label"])
        )
        color = (
            ALERT
            if high
            else AMBER
            if p["zones"] or p["state"] == "violation"
            else GREEN
            if p["state"] == "compliant"
            else MUTED
        )
        cv2.rectangle(frame, (l, t), (r, b), color, 2, AA)
        segment = min(16, (r - l) // 3, (b - t) // 3)
        for x, dx in ((l, segment), (r, -segment)):
            for y, dy in ((t, segment), (b, -segment)):
                cv2.line(frame, (x, y + dy), (x, y), color, 4, AA)
                cv2.line(frame, (x, y), (x + dx, y), color, 4, AA)
        for gear in ("helmet", "vest"):
            match = p[gear]
            if match["bbox"]:
                x, y, x2, y2 = match["bbox"]
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x2, y2),
                    AMBER if " not detected" in match["label"] else GREEN,
                    1,
                    AA,
                )
        for ref in {z["reference"] for z in zones if z["id"] in p["zones"]}:
            x, y = anchor(box, w, h, ref)
            point = (round(x * (w - 1)), round(y * (h - 1)))
            cv2.circle(frame, point, 6, INK, -1, AA)
            cv2.circle(frame, point, 4, color, -1, AA)
        for key in p["near"]:
            start, end = nearest(box, equipment[key].bbox)
            cv2.line(frame, start, end, INK, 5, AA)
            cv2.line(frame, start, end, ALERT, 3, AA)
            for point in (start, end):
                cv2.circle(frame, point, 5, ALERT, 2, AA)
        context = "  ZONE" if p["zones"] else ""
        if p["near"]:
            context += f"  NEAR M{p['near'][0]}"
        state = {"compliant": "PPE OK", "violation": "PPE FLAG"}.get(p["state"], "PPE ?")
        title = f"W{p['track']}  {p['confidence']:.0%}  {state}" + context
        detail = gear_text(p["helmet"], "Helmet") + "   " + gear_text(p["vest"], "Vest")
        workers.append((box, [title, detail], color))
    for args in workers + labels:
        badge(*args)
    return original
