"""Measure detector boxes separately from temporal decisions."""

import json
import platform
import statistics
from time import perf_counter

import cv2

from app.config import NEGATIVE_CONF, PERSON_CONF, PPE_CONF, REVISION
from app.detection.model import Detector
from app.detection.pipeline import preview
from evaluation.media import fixtures, verify
from evaluation.scoring import Score, targets

THRESHOLDS = dict(person=PERSON_CONF, helmet=PPE_CONF, vest=PPE_CONF,
                  no_helmet=NEGATIVE_CONF, no_vest=NEGATIVE_CONF)


def images(detector):
    entries = iter(fixtures())
    score = Score()
    elapsed = []
    for jpg, txt in zip(entries, entries):
        frame = cv2.imread(str(verify(jpg)))
        if frame is None:
            raise ValueError(f"Cannot read {jpg[0]}")
        frame = preview(frame)
        truth = list(targets(verify(txt), frame.shape[1], frame.shape[0]))
        start = perf_counter()
        hits = detector.predict(frame)
        elapsed.append((perf_counter() - start) * 1000)
        score.add(truth, [d for d in hits if d.score >= THRESHOLDS.get(d.label, 2)])
    return dict(images=len(elapsed), mean_ms=statistics.mean(elapsed),
                median_ms=statistics.median(elapsed), **score.report())


def main():
    detector = Detector()
    detector.load()
    output = dict(host=platform.platform(), opencv=cv2.__version__,
                  revision=REVISION, model=detector.status())
    output["boxes"] = images(detector)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
