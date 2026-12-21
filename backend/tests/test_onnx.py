import numpy as np
import pytest

from app.detection.onnx import decode


def test_per_class_suppression_and_unpadding():
    # 1280x720 frame letterboxed to 640. Overlapping opposite labels must survive.
    data = np.zeros((1, 18, 8400), np.float32)
    for i, (label, score) in enumerate(
        [(1, 0.8), (1, 0.75), (2, 0.7), (6, 0.9), (0, 0.15)]
    ):
        data[0, :4, i] = [60, 160, 80, 60]
        data[0, 4 + label, i] = score
    hits = decode(data, 1280, 720, 0.5, 0, 140)
    assert [h.label for h in hits] == ["helmet", "no_helmet"]
    assert hits[0].box == (40, 0, 200, 100)
    with pytest.raises(ValueError):
        decode(data[:, :16], 1280, 720, 0.5, 0, 140)
