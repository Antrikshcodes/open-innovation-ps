import numpy as np
import pytest

from app.detection.model import Detection
from app.detection.pipeline import Pipeline
from app.storage.repository import Repository


@pytest.mark.parametrize("width,height", [(3840, 2160), (1080, 1920), (320, 240)])
def test_source_and_preview_space(tmp_path, width, height):
    class Model:
        def predict(self, frame):
            h, w = frame.shape[:2]
            return [Detection("person", 0.91, (w//4, h//4, w//2, h)),
                    Detection("helmet", 0.72, (w//3, h//4, w//3+20, h//4+20)),
                    Detection("Excavator", 0.86, (0, 0, w//4, h//4))]

    data = Pipeline(Model(), Repository(tmp_path), "upload").process(
        np.zeros((height, width, 3), np.uint8))
    assert (data["source_width"], data["source_height"]) == (width, height)
    worker = data["workers"][0]
    assert worker["bbox"][3] == data["height"]
    assert worker["source_bbox"] == (width//4, height//4, width//2, height)
    assert data["detections"][0]["source_bbox"] == worker["source_bbox"]
    assert worker["helmet"]["source_bbox"] == data["detections"][1]["source_bbox"]
    assert worker["vest"]["source_bbox"] is None
    assert data["machinery"][0]["source_bbox"] == (0, 0, width//4, height//4)
