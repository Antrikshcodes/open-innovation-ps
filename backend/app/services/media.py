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
        if max(width, height) > 4096 or width * height > 4096 * 2160:
            raise ValueError("Video exceeds 4K. Resize it before upload.")
        index = 0
        next_sample = 0
        while video.grab():
            if index >= next_sample:
                ok, frame = video.retrieve()
                if not ok:
                    raise ValueError("Frame decode failed.")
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

    def start(self, source, camera=None):
        key = uuid4().hex
        with self.lock:
            if camera and any(s["camera"] == camera for s in self.active.values()):
                raise ValueError("This camera is already in use.")
            self.active[key] = {"camera": camera, "workers": 0, "source": source}
        self.repo.event(f"Monitoring started · {source}")
        return key

    def snapshot(self):
        with self.lock:
            return [dict(s) for s in self.active.values()]

    def stop(self, key):
        with self.lock:
            s = self.active.pop(key)
        self.repo.event(f"Monitoring stopped · {s['source']}")

    def reserve(self, source):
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
                "progress": 0,
                "samples": 0,
                "latest": None,
                "error": None,
                "cancel": False,
            }
        return key

    def video(self, key, path: Path):
        job = self.jobs[key]
        session = None
        try:
            if job["cancel"]:
                job["state"] = "cancelled"
                return
            self.model.load()
            session = self.start(job["source"])
            job["state"] = "running"
            pipeline = Pipeline(self.model, self.repo, job["source"])
            for frame, offset, progress in sample_video(path):
                if job["cancel"]:
                    job["state"] = "cancelled"
                    return
                latest = pipeline.process(frame, offset)
                self.active[session]["workers"] = len(latest["workers"])
                job.update(latest=latest, progress=progress, samples=job["samples"] + 1)
            if job["cancel"]:
                job["state"] = "cancelled"
            else:
                job.update(state="complete", progress=100)
        except Exception as exc:
            LOGGER.exception("Video analysis failed")
            job.update(
                state="failed",
                error=str(exc)
                if isinstance(exc, ValueError)
                else "Unable to process video. Check server logs.",
            )
        finally:
            path.unlink(missing_ok=True)
            if session:
                self.stop(session)
