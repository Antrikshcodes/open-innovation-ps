"""Trace class scores before suppression without persisting images or incidents."""

import argparse
import json
import os
from collections import Counter
from pathlib import Path

import cv2

os.environ["SITEGUARD_ENGINE"] = "opencv"

from app.detection.model import Detector
from app.detection.onnx import CLASSES, predict
from app.detection.tracking import Tracker
from app.services.media import sample_video


class Probe:
    def __init__(self, net):
        self.net = net
        self.peak = Counter()

    def setInput(self, blob):
        self.net.setInput(blob)

    def forward(self):
        raw = self.net.forward()
        for idx, label in CLASSES.items():
            self.peak[label] = max(self.peak[label], float(raw[0, 4 + idx].max()))
        return raw


def trace(path):
    model = Detector()
    model.load()
    probe = Probe(model.net)
    tracker = Tracker()
    decoded, attributed, states, alerts = (Counter() for _ in range(4))
    samples = 0
    for frame, _, _ in sample_video(path):
        h, w = frame.shape[:2]
        scale = 1280 / max(h, w)
        if scale < 1:
            frame = cv2.resize(frame, (round(w * scale), round(h * scale)),
                               interpolation=cv2.INTER_AREA)
        samples += 1
        hits = predict(probe, frame)
        decoded.update(hit.label for hit in hits)
        for worker in tracker.update(hits):
            states[worker["state"]] += 1
            alerts.update(worker["alerts"])
            for gear in ("helmet", "vest"):
                if worker[gear]["confidence"] is not None:
                    attributed[worker[gear]["label"]] += 1
    return dict(samples=samples, raw_peaks=probe.peak, decoded=decoded,
                attributed=attributed, observations=states, ppe_alerts=alerts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    print(json.dumps(trace(parser.parse_args().video), indent=2))
