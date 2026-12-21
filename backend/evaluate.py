"""Measure detector boxes separately from temporal decisions."""

import argparse
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import platform
import statistics
from time import perf_counter

import cv2

from app.config import FPS, NEGATIVE_CONF, PERSON_CONF, PPE_CONF, REVISION
from app.detection.model import Detection, Detector
from app.detection.pipeline import Pipeline, preview
from app.detection.tracking import Tracker
from app.services.media import sample_video
from app.storage.repository import Repository
from evaluation.media import fixtures, verify
from evaluation.scoring import Score, targets

THRESHOLDS = dict(person=PERSON_CONF, helmet=PPE_CONF, vest=PPE_CONF,
                  no_helmet=NEGATIVE_CONF, no_vest=NEGATIVE_CONF)


def attributed(hits, width, height):
    # RF100 has independent stills. Never accumulate a streak across test images.
    for row in Tracker().update(hits, (width, height)):
        yield Detection("person", row["confidence"], row["bbox"])
        for gear in ("helmet", "vest"):
            item = row[gear]
            if item["confidence"] is not None:
                yield Detection(item["class_name"], item["confidence"], item["bbox"])


def images(detector, *, validation=False):
    entries = iter(fixtures(validation=validation))
    score, retained = Score(), Score()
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
        retained.add(truth, attributed(hits, frame.shape[1], frame.shape[0]))
    return dict(retained=retained.report()['classes'], images=len(elapsed), mean_ms=statistics.mean(elapsed),
                median_ms=statistics.median(elapsed), **score.report())


def motion(detector, clip):
    hits, cues, states, reasons, incidents = (Counter() for _ in range(5))
    samples = 0
    with TemporaryDirectory() as directory:
        pipeline = Pipeline(detector, Repository(Path(directory)), clip.name)
        start = perf_counter()
        for frame, offset, _ in sample_video(clip):
            result = pipeline.process(frame, offset)
            samples += 1
            hits.update(d["label"] for d in result["detections"])
            for worker in result["workers"]:
                states[worker["state"]] += 1
                for gear in ("helmet", "vest"):
                    cue = worker[gear]
                    if cue["reason"]:
                        reasons[cue["reason"]] += 1
                    else:
                        cues[cue["label"]] += 1
            incidents.update(event["type"] for event in result["incidents"])
        elapsed = perf_counter() - start
        return dict(samples=samples, target_hz=FPS, elapsed_seconds=elapsed,
                    tracks=pipeline.tracker.serial, decoded=hits, assigned=cues,
                    withheld=reasons, observations=states, incidents=incidents)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--validation", action="store_true", help="Use RF100 validation data")
    source.add_argument("--trajectories", action="store_true", help="Score labeled work-site tracks")
    source.add_argument("--sard", action="store_true", help="Run SARD clips through the full pipeline")
    source.add_argument("--videos", action="store_true", help="Evaluate temporal behavior instead")
    parser.add_argument("--recheck", action="store_true", help="Include upper-body PPE rechecks")
    args = parser.parse_args()
    detector = Detector()
    detector.load()
    output = dict(host=platform.platform(), opencv=cv2.__version__,
                  revision=REVISION, model=detector.status())
    output["recheck"] = args.recheck
    if args.recheck:
        from app.detection.focus import FocusedPredictor

        detector = FocusedPredictor(detector)
    if args.trajectories:
        from evaluation.sard import clip
        from evaluation.trajectories import trajectory

        paths = {"clip0": verify(next(fixtures(videos=True))),
                 "ladder": clip("ladder"), "saw": clip("saw")}
        output["trajectories"] = {key: trajectory(key, path, detector) for key, path in paths.items()}
    elif args.sard:
        from evaluation.sard import MEMBERS, clip

        output["motion"] = {key: motion(detector, clip(key)) for key in MEMBERS}
    elif args.videos:
        output["motion"] = {entry[0].name: motion(detector, verify(entry))
                            for entry in fixtures(videos=True)}
    else:
        output["split"] = "valid" if args.validation else "test"
        output["boxes"] = images(detector, validation=args.validation)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
