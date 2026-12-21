import re
from dataclasses import dataclass
from hashlib import sha256
from threading import Lock

from app.config import (
    DEVICE,
    DIGEST,
    MACHINE_CONF,
    NEGATIVE_CONF,
    PERSON_CONF,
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


class Detector:
    def __init__(self):
        self.lock = Lock()
        self.net = None
        self.device = DEVICE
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
                self.net = model
                self.error = None
            except Exception as exc:
                self.error = (
                    str(exc)
                    if isinstance(exc, ValueError)
                    and str(exc).startswith(("PPE checkpoint", "Checkpoint lacks"))
                    else "Check PyTorch, Ultralytics and the installed weights."
                )
                raise ValueError(f"Model setup failed. {self.error}") from exc

    def predict(self, frame):
        self.load()
        with self.lock:
            try:
                output = self.net.predict(
                    frame,
                    imgsz=640,
                    conf=0.35,
                    device=self.device,
                    verbose=False,
                    max_det=100,
                )[0]
            except RuntimeError:
                if DEVICE != "auto" or self.device != "mps":
                    raise
                self.device = "cpu"
                self.net.predictor = None
                output = self.net.predict(
                    frame,
                    imgsz=640,
                    conf=0.35,
                    device="cpu",
                    verbose=False,
                    max_det=100,
                )[0]
            detections = []
            for x, y, r, b, confidence, idx in (
                output.boxes.data.detach().cpu().tolist()
            ):
                label = self.labels.get(int(idx))
                h, w = frame.shape[:2]
                x, y, r, b = max(0, x), max(0, y), min(w, r), min(h, b)
                if label and int(x) < int(r) and int(y) < int(b):
                    detections.append(
                        Detection(
                            label,
                            round(confidence, 4),
                            (int(x), int(y), int(r), int(b)),
                        )
                    )
            return detections
