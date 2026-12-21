"""CPU inference for the pinned BuildVision v0.3 export, without importing torch."""

import cv2
import numpy as np

# Index order from the pinned model config. Ignore out-of-scope classes.
CLASSES = {
    0: "person",
    1: "helmet",
    2: "no_helmet",
    3: "vest",
    4: "no_vest",
    8: "Excavator",
    9: "Wheel loader",
    10: "Dump truck",
}


def decode(prediction, width, height, scale, left, top):
    from app.detection.model import Detection

    if prediction.shape != (1, 18, 8400):
        raise ValueError("Unexpected YOLO output dimensions.")
    rows = prediction[0].T
    # Ignore malformed predictions before NMS so they cannot suppress valid hits.
    rows = rows[np.isfinite(rows).all(axis=1) & (rows[:, 2:4] > 0).all(axis=1)]
    scores = rows[:, 4:].max(axis=1)
    labels = rows[:, 4:].argmax(axis=1)
    # Match the integer raster actually placed in the letterbox on each axis.
    sx = max(1, round(width * scale)) / width
    sy = max(1, round(height * scale)) / height
    result = []
    for idx, name in CLASSES.items():
        selected = (labels == idx) & (scores >= 0.35) & (scores <= 1)
        if not np.any(selected):
            continue
        boxes = rows[selected, :4].copy()
        boxes[:, :2] -= boxes[:, 2:] / 2
        conf = scores[selected]
        keep = cv2.dnn.NMSBoxes(boxes.tolist(), conf.tolist(), 0.34999, 0.7)
        for i in np.asarray(keep, dtype=int).ravel():
            x, y, w, h = boxes[i]
            x, y = (float(x) - left) / sx, (float(y) - top) / sy
            x1, y1 = max(0, round(x)), max(0, round(y))
            x2, y2 = min(width, int(round(x + float(w) / sx))), min(height, int(round(y + float(h) / sy)))
            if x1 < x2 and y1 < y2:
                result.append(
                    Detection(name, float(conf[i]), (x1, y1, x2, y2))
                )
    return sorted(result, key=lambda d: -d.score)[:100]


def predict(net, frame):
    h, w = frame.shape[:2]
    scale = 640 / max(h, w)
    shape = (max(1, round(w * scale)), max(1, round(h * scale)))
    left, top = ((640 - n) // 2 for n in shape)
    padded = np.full((640, 640, 3), 114, np.uint8)
    padded[top : top + shape[1], left : left + shape[0]] = cv2.resize(frame, shape)
    net.setInput(cv2.dnn.blobFromImage(padded, 1 / 255, swapRB=True))
    return decode(net.forward(), w, h, scale, left, top)
