import logging
import math
from io import BytesIO
from pathlib import Path
from threading import Lock
from uuid import uuid4

import cv2
import numpy as np
from PIL import Image

from app.config import FPS
from app.detection.pipeline import Pipeline
from app.detection.focus import FocusedPredictor
from app.storage.repository import now

SUFFIXES = {".mp4", ".mov", ".webm", ".avi", ".mkv"}
LOGGER = logging.getLogger(__name__)


def video_header(suffix: str, data: bytes) -> bool:
    """Reject mismatched containers and text playlists before passing files to a codec."""
    if suffix in {".mp4", ".mov"}:
        return data[4:8] in {b"ftyp", b"moov", b"mdat", b"wide", b"free"}
    if suffix == ".avi":
        return data[:4] == b"RIFF" and data[8:12] == b"AVI "
    return suffix in {".webm", ".mkv"} and data.startswith(bytes.fromhex("1a45dfa3"))


def decode_frame(raw):
    if not raw or len(raw) > 2_000_000:
        raise ValueError("Expected a JPEG up to 2 MB.")
    try:
        with Image.open(BytesIO(raw), formats=["JPEG"]) as im:
            if max(im.size) > 1920:
                raise ValueError("Limit webcam frames to 1920 pixels per side.")
    except OSError as exc:
        raise ValueError("Invalid JPEG.") from exc
    frame = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError("Invalid JPEG.")
    return frame


def sample_video(path):
    video = cv2.VideoCapture(str(path))
    try:
        fps = video.get(cv2.CAP_PROP_FPS)
        total = video.get(cv2.CAP_PROP_FRAME_COUNT)
        width, height = (
            video.get(n) for n in (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT)
        )
        if not video.isOpened() or not 0 < fps <= 240 or not math.isfinite(total):
            raise ValueError(
                "Unsupported video or unreadable frame rate. Try MP4 (H.264)."
            )
        if total > 0 and total / fps > 1800:
            raise ValueError("Choose a clip of 30 minutes or less.")
        if (
            not (0 < width <= 4096 and 0 < height <= 4096)
            or width * height > 4096 * 2160
        ):
            raise ValueError("Video exceeds 4K. Resize it before upload.")
        index = 0
        next_sample = 0
        while video.grab():
            if index >= 1800 * fps:
                raise ValueError("Video exceeded the 30-minute analysis limit.")
            if index >= next_sample:
                ok, frame = video.retrieve()
                if not ok:
                    raise ValueError("Frame decode failed.")
                h, w = frame.shape[:2]
                if (
                    max(w, h) > 4096
                    or w * h > 4096 * 2160
                    or max(w, h) > min(w, h) * 100
                ):
                    raise ValueError("Unsupported video dimensions.")
                yield (
                    frame,
                    round(index / fps, 3),
                    min(99, int(100 * (index + 1) / total)) if total > 0 else None,
                )
                next_sample += max(1, fps / FPS)
            index += 1
        if index == 0:
            raise ValueError("Video contains no decodable frames.")
        if total > 0 and index + max(2, fps) < total:
            raise ValueError("The video ended early. Results may be incomplete.")
    finally:
        video.release()


class Sessions:
    def __init__(self, repo, model):
        self.repo = repo
        self.model = model
        self.jobs = {}
        self.active = {}
        self.lock = Lock()

    def start(self, source, camera="default", threshold=0.025):
        key = uuid4().hex
        with self.lock:
            if len(self.active) >= 4:
                raise ValueError("Stop a session before starting another (limit 4).")
            if camera and not self.repo.valid_camera(camera):
                raise ValueError("Camera no longer registered.")
            if camera and any(s["camera"] == camera for s in self.active.values()):
                raise ValueError("This camera is already in use.")
            state = {
                "id": key,
                "camera": camera,
                "workers": 0,
                "source": source,
                "started": now(),
                "count": 0,
                "machines": 0,
                "threshold": threshold,
            }
            self.repo.start_session(state)
            self.active[key] = state

        return key

    def remove_camera(self, key):
        with self.lock:
            if any(s["camera"] == key for s in self.active.values()) or any(
                j["camera"] == key and j["state"] in ("queued", "running")
                for j in self.jobs.values()
            ):
                raise ValueError("Stop monitoring before removing this camera.")
            return self.repo.remove(key)

    def snapshot(self):
        with self.lock:
            return [dict(s) for s in self.active.values()]

    def stop(self, key):
        with self.lock:
            s = self.active.pop(key)
        self.repo.end_session(s)

    def update(self, key, result):
        with self.lock:
            self.active[key].update(
                workers=len(result["workers"]),
                count=result["count"],
                machines=len(result["machinery"]),
            )

    def reserve(self, source, camera="upload", threshold=0.025, *, recheck=False):
        with self.lock:
            if any(j["state"] in ("queued", "running") for j in self.jobs.values()):
                raise ValueError("Another video is being processed.")
            while len(self.jobs) >= 8:
                del self.jobs[next(iter(self.jobs))]
            key = uuid4().hex
            self.jobs[key] = {
                "id": key,
                "source": source,
                "state": "queued",
                "recheck": recheck,
                "camera": camera,
                "threshold": threshold,
                "progress": 0,
                "samples": 0,
                "summary": {
                    "workers": 0,
                    "helmets": 0,
                    "vests": 0,
                    "uncertain": 0,
                    "compliant": 0,
                    "violation": 0,
                },
                "latest": None,
                "error": None,
                "cancel": False,
            }
        return key

    def current_job(self):
        with self.lock:
            return next(
                (
                    {
                        field: j[field]
                        for field in (
                            "id",
                            "state",
                            "progress",
                            "source",
                            "camera",
                            "threshold",
                            "recheck",
                        )
                    }
                    for j in self.jobs.values()
                    if j["state"] in ("queued", "running")
                ),
                None,
            )

    def job(self, key, *, cancel=False):
        """Keep each poll consistent with one publication of an immutable sample."""
        with self.lock:
            job = self.jobs.get(key)
            if job is None:
                return None
            if cancel and job["state"] in ("queued", "running"):
                job["cancel"] = True
            return job.copy()

    def discard_reservation(self, key):
        with self.lock:
            if self.jobs.get(key, {}).get("state") == "queued":
                self.jobs.pop(key)

    def video(self, key, path: Path, *, synthetic=False):
        with self.lock:
            job = self.jobs[key]
        outcome = "cancelled"
        error = None
        session = None
        try:
            if job["cancel"]:
                return
            self.model.load()
            session = self.start(job["source"], job["camera"], job["threshold"])
            with self.lock:
                job["state"] = "running"
            pipeline = Pipeline(
                FocusedPredictor(self.model) if job['recheck'] else self.model,
                self.repo,
                job["source"],
                session,
                job["camera"],
                job["threshold"],
            )
            scene = 0
            for frame, offset, progress in sample_video(path):
                if job["cancel"]:
                    return
                if synthetic and int(offset // 3) != scene:
                    scene = int(offset // 3)
                    pipeline.cut()
                latest = pipeline.process(frame, offset)
                self.update(session, latest)
                summary = job["summary"].copy()
                for worker in latest["workers"]:
                    summary["workers"] += 1
                    summary[worker["state"]] += 1
                    summary["helmets"] += int(
                        worker["helmet"]["label"] == "Helmet detected"
                    )
                    summary["vests"] += int(worker["vest"]["label"] == "Vest detected")
                with self.lock:
                    job.update(
                        latest=latest,
                        progress=progress,
                        samples=job["samples"] + 1,
                        summary=summary,
                    )
            outcome = "complete"
        except Exception as exc:
            LOGGER.exception("Video analysis failed")
            outcome = "failed"
            error = (
                str(exc)
                if isinstance(exc, ValueError)
                else "Unable to process video. Check server logs."
            )
        finally:
            # Keep the slot occupied until both the upload and the session are closed.
            try:
                if not synthetic:
                    path.unlink(missing_ok=True)
            except OSError:
                LOGGER.exception("Upload cleanup failed")
                outcome, error = (
                    "failed",
                    "Unable to remove temporary video. Check server storage.",
                )
            try:
                if session:
                    self.stop(session)
            except Exception:
                LOGGER.exception("Session finalization failed")
                outcome, error = (
                    "failed",
                    "Unable to finalize session. Check server storage.",
                )
            with self.lock:
                if outcome == "complete":
                    if job["cancel"]:
                        outcome = "cancelled"
                    else:
                        job["progress"] = 100
                job.update(state=outcome, error=error)
