"""Offline comparison only. No installation or change of the live detector."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import cv2

from app.detection import onnx
from app.detection.model import Detector
from evaluate import images


# Names in the ONNX export, normalized to application labels. None is ignored.
EXPORTS = {
    "p2": (
        "dae6921291bab19d75b76297140662f8a5e18d08309b0206898a00f5e77e6484",
        34000,
        ["helmet", "vest", "no_helmet", "no_vest"],
    ),
    "yolo11s": (
        "f3d600afc077aac988a25f6f51a04f80a81857fa30943fc91fb11eebc0afe1e4",
        8400,
        ["helmet", "no_helmet", "vest", "no_vest", "person"],
    ),
    "nano": (
        "1d5f3cf69883e89ba6e2b3836a0b21623044e9a682f1f00dfbacac97b99baf94",
        8400,
        ["helmet", None, "no_helmet", None, "no_vest", "person", None, "vest", None, None],
    ),
}


class Candidate:
    def __init__(self, profile, path):
        digest, anchors, labels = EXPORTS[profile]
        if path.stat().st_size > 50_000_000 or sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Use the exact reviewed ONNX export for this profile.")
        self.net = cv2.dnn.readNetFromONNX(str(path))
        self.classes = {i: name for i, name in enumerate(labels) if name}
        self.shape = (1, 4 + len(labels), anchors)
        self.people = None
        if "person" not in labels:
            self.people = Detector()
            self.people.load()
            if self.people.engine != "opencv":
                raise ValueError("Set SITEGUARD_ENGINE=opencv for BuildVision person boxes.")

    def predict(self, frame):
        hits = onnx.predict(self.net, frame, classes=self.classes, shape=self.shape)
        if self.people:
            hits.extend(d for d in self.people.predict(frame) if d.label == "person")
        return hits


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=EXPORTS)
    parser.add_argument("weights", type=Path)
    args = parser.parse_args()
    model = Candidate(args.profile, args.weights)
    print(json.dumps({"profile": args.profile, "validation": images(model, validation=True)}, indent=2))
