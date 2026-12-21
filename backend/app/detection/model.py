import math
import re
import subprocess
import sys
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from threading import Lock

from app.config import (
    DEVICE,
    DIGEST,
    ENGINE,
    MACHINE_CONF,
    NEGATIVE_CONF,
    ONNX_DIGEST,
    ONNX_WEIGHTS,
    PERSON_CONF,
    PERSON_DIGEST,
    PERSON_WEIGHTS,
    PPE_CONF,
    WEIGHTS,
)
from app.detection.risk import MACHINES
from app.schemas import Box

LABELS = {
    "person": "person",
    "hardhat": "helmet",
    "nohardhat": "no_helmet",
    "safetyvest": "vest",
    "nosafetyvest": "no_vest",
}


@dataclass(frozen=True)
class Detection:
    label: str
    score: float
    box: Box
    rechecked: bool = False


@lru_cache(maxsize=1)
def runtime_available():
    """A restricted macOS host can abort inside libtorch before Python can catch it."""
    if sys.platform != "darwin":
        return True
    try:
        result = subprocess.run(
            [sys.executable, "-c", "import torch"],
            timeout=35,
            capture_output=True,
            check=False,
        )
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


class Detector:
    def __init__(self):
        self.lock = Lock()
        self.net = None
        self.people = None
        self.device = DEVICE
        self.engine = ENGINE
        self.error = None

    def status(self):
        state = (
            "ready"
            if self.net
            else "error"
            if self.error
            else "installed"
            if WEIGHTS.is_file()
            else "missing"
        )
        return {
            "state": state,
            "engine": self.engine,
            "checkpoint": "BuildVision v0.3",
            "person_fallback": self.people is not None,
            "device": self.device,
            "error": self.error,
            "thresholds": {
                "person": PERSON_CONF,
                "gear": PPE_CONF,
                "negative": NEGATIVE_CONF,
                "machine": MACHINE_CONF,
            },
        }

    def load(self):
        with self.lock:
            if self.net is not None:
                return
            if not WEIGHTS.is_file():
                raise ValueError(
                    "PPE model missing. Run python download_model.py in backend, then retry."
                )
            try:
                if sha256(WEIGHTS.read_bytes()).hexdigest() != DIGEST:
                    raise ValueError(
                        "PPE checkpoint digest mismatch. Reinstall the model."
                    )
                if ENGINE == "opencv" or (ENGINE == "auto" and not runtime_available()):
                    import cv2

                    if (
                        not ONNX_WEIGHTS.is_file()
                        or sha256(ONNX_WEIGHTS.read_bytes()).hexdigest() != ONNX_DIGEST
                    ):
                        raise ValueError(
                            "PPE checkpoint ONNX verification failed. Run python download_model.py."
                        )
                    self.net = cv2.dnn.readNetFromONNX(str(ONNX_WEIGHTS))
                    self.device = "cpu"
                    self.engine = "opencv"
                    self.error = None
                    return
                if not runtime_available():
                    raise ValueError(
                        "PyTorch failed to start on macOS. Run the preflight check in Terminal and verify your Python environment."
                    )
                import torch
                from ultralytics import YOLO

                if self.device == "auto":
                    self.device = "mps" if torch.backends.mps.is_available() else "cpu"
                model = YOLO(str(WEIGHTS), task="detect")
                self.labels = {
                    idx: (LABELS | MACHINES).get(re.sub("[^a-z]", "", name.lower()))
                    for idx, name in model.names.items()
                }
                if not set(LABELS.values()) <= set(self.labels.values()):
                    raise ValueError("Checkpoint lacks the required PPE classes.")
                if PERSON_WEIGHTS.is_file():
                    if sha256(PERSON_WEIGHTS.read_bytes()).hexdigest() != PERSON_DIGEST:
                        raise ValueError(
                            "PPE checkpoint companion failed verification. Reinstall both weights."
                        )
                    companion = YOLO(str(PERSON_WEIGHTS), task="detect")
                    if companion.names.get(0) != "person":
                        raise ValueError("Checkpoint lacks the COCO person label.")
                    self.people = companion
                self.net = model
                self.engine = "torch"
                self.error = None
            except Exception as exc:
                self.error = (
                    str(exc)
                    if isinstance(exc, ValueError)
                    and str(exc).startswith(
                        ("PPE checkpoint", "Checkpoint lacks", "PyTorch failed")
                    )
                    else "Check PyTorch, Ultralytics and the installed weights."
                )
                raise ValueError(f"Model setup failed. {self.error}") from exc

    def predict(self, frame):
        self.load()
        with self.lock:
            if self.engine == "opencv":
                from app.detection.onnx import predict

                return predict(self.net, frame)
            hits = self._predict(self.net, self.labels, frame)
            if self.people is not None and not any(
                d.label == "person" and d.score >= PERSON_CONF for d in hits
            ):
                # One person source per frame. COCO never supplies equipment labels.
                people = self._predict(self.people, {0: "person"}, frame, classes=[0])
                hits = [d for d in hits if d.label != "person"] + people
            return hits

    def _predict(self, net, labels, frame, classes=None):
        def infer():
            return net.predict(
                frame,
                imgsz=640,
                conf=0.35,
                device=self.device,
                classes=classes,
                verbose=False,
                max_det=100,
            )[0]

        try:
            output = infer()
        except RuntimeError:
            if DEVICE != "auto" or self.device != "mps":
                raise
            self.device = "cpu"
            for detector in (self.net, self.people):
                if detector is not None:
                    detector.to("cpu")
                    detector.predictor = None
            output = infer()
        detections = []
        h, w = frame.shape[:2]
        for x, y, r, b, confidence, idx in output.boxes.data.detach().cpu().tolist():
            if not all(map(math.isfinite, (x, y, r, b, confidence, idx))):
                continue
            if not 0.35 <= confidence <= 1 or not float(idx).is_integer():
                continue
            label = labels.get(int(idx))
            x, y, r, b = max(0, int(x)), max(0, int(y)), min(w, int(r)), min(h, int(b))
            if label and x < r and y < b:
                detections.append(Detection(label, confidence, (x, y, r, b)))
        return detections
