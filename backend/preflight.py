"""Run the actual checkpoint on local media. No persistence outside a temporary directory."""

from argparse import ArgumentParser
from collections import Counter
from importlib.util import find_spec
from itertools import islice
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

import cv2

from app.config import LIMIT
from app.detection.model import Detector
from app.detection.pipeline import Pipeline
from app.services.media import SUFFIXES, sample_video, video_header
from app.storage.repository import Repository


def inspect(model, frames):
    classes = Counter()
    alerts = Counter()
    associated = Counter()
    timings = []
    workers = 0
    with TemporaryDirectory() as folder:
        pipeline = Pipeline(model, Repository(Path(folder)), "Preflight")
        for frame, offset, _ in frames:
            start = perf_counter()
            result = pipeline.process(frame, offset)
            timings.append((perf_counter() - start) * 1000)
            classes.update(d["label"] for d in result["detections"])
            alerts.update(i["type"] for i in result["incidents"])
            workers += len(result["workers"])
            for worker in result["workers"]:
                for gear in ("helmet", "vest"):
                    associated[worker[gear]["label"]] += 1
    if not timings:
        raise ValueError("No samples decoded")
    print(
        "Selected device",
        model.status()["device"],
        "· samples",
        len(timings),
        "· worker observations",
        workers,
    )
    print(
        "Frame pipeline ms · first",
        round(timings[0], 1),
        "· subsequent median",
        round(median(timings[1:]), 1) if len(timings) > 1 else "n/a",
    )
    print("Raw boxes by class", dict(classes))
    print("Worker equipment decisions", dict(associated))
    print("PPE and proximity incidents", dict(alerts))
    if not workers:
        print("No accepted worker tracks. Choose clearer footage before demonstrating.")
    return workers


def frames(path, limit):
    if path:
        with path.open("rb") as f:
            if (
                path.stat().st_size > LIMIT
                or path.suffix.lower() not in SUFFIXES
                or not video_header(path.suffix.lower(), f.read(12))
            ):
                raise ValueError("Check the video type, container and upload size.")
        yield from islice(sample_video(path), limit)
    else:
        print(
            "Runtime check using the installed Ultralytics bus image. This is not a site accuracy test."
        )
        src = Path(find_spec("ultralytics").origin).parent / "assets" / "bus.jpg"
        image = cv2.imread(str(src))
        if image is None:
            raise ValueError("No bundled test image. Supply a local video.")
        for i in range(5):
            yield image.copy(), float(i), None


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("clip", nargs="?", type=Path)
    parser.add_argument("--samples", type=int, default=60)
    args = parser.parse_args()
    if not 1 <= args.samples <= 9000:
        parser.error("Choose 1 to 9000 samples.")
    detector = Detector()
    try:
        detector.load()
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    workers = inspect(detector, frames(args.clip, args.samples))
    if args.clip and not workers:
        raise SystemExit(2)
