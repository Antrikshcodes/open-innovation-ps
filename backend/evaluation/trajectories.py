"""One manually selected trajectory per labeled clip. No personal identifiers."""

from app.config import FPS
from app.detection.tracking import overlap
from app.services.media import sample_video

# Reference boxes drawn on unmarked 288 x 512 previews, in temporal order.
SHOVEL = [
    (0, 0, 102, 294), (0, 39, 124, 308), (0, 68, 132, 306),
    (0, 32, 123, 305), (0, 19, 129, 307), (1, 20, 137, 307),
    (0, 86, 148, 308), (0, 57, 141, 307), (4, 16, 135, 312),
    (4, 35, 130, 300), (6, 13, 127, 300),
]


def annotations(name):
    # Each gear is either an explicit visual class or None for unscorable.
    if name == "clip0":
        for index, box in enumerate(SHOVEL):
            yield index, (288, 512), box, (
                "no_helmet" if index else None,
                "no_vest" if index in (3, 4, 5, 8, 9, 10) else None,
            )
    elif name == "ladder":
        # Standing worker on the right of the ladder, prior to the angle change.
        for index in range(1, 8):
            yield index, (540, 303), (258, 40, 318, 141), ("helmet", "vest")
    elif name == "saw":
        # Only the outer garment is assessable. The hood obscures the head.
        for index in range(35):
            yield index, (135, 240), (45, 48, 130, 145), (None, "no_vest")
    else:
        raise ValueError("No trajectory annotations available for this clip.")


def trajectory(name, clip, model):
    if FPS != 2:
        raise ValueError("Annotations require SITEGUARD_SAMPLE_FPS=2.")
    from app.detection.pipeline import preview
    from app.detection.tracking import Tracker

    tracker = Tracker()
    labels = {i: (size, box, cues) for i, size, box, cues in annotations(name)}
    stats = {}
    tracks = []
    for index, (image, offset, _) in enumerate(sample_video(clip)):
        frame = preview(image)
        h, w = frame.shape[:2]
        rows = tracker.update(model.predict(frame), (w, h))
        if index not in labels:
            continue
        (rw, rh), box, cues = labels.pop(index)
        expected = tuple(a*b for a, b in zip(box, (w/rw, h/rh, w/rw, h/rh)))
        match = max(rows, key=lambda row: overlap(expected, row["bbox"]), default=None)
        if match and overlap(expected, match["bbox"]) < 0.5:
            match = None
        tracks.append(match["track"] if match else None)
        for item, target in zip(("helmet", "vest"), cues):
            if target is None:
                continue
            metric = stats.setdefault(target, dict(labeled=0, correct=0, opposite=0,
                                                   uncertain=0, missed=0, events=[]))
            metric["labeled"] += 1
            if match is None:
                outcome = "missed"
            else:
                found = match[item].get("class_name")
                outcome = "uncertain" if not found else "correct" if found == target else "opposite"
                if item in match["alerts"]:
                    metric["events"].append([match["track"], offset])
            metric[outcome] += 1
        if not labels:
            break
    if labels:
        raise ValueError("Incomplete annotated sample range")
    return {"track_by_sample": tracks, "items": stats}
