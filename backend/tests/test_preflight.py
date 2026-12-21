import numpy as np
import pytest

from app.detection.model import Detection
from preflight import frames, inspect


class Model:
    def status(self):
        return {"device": "cpu"}

    def predict(self, frame):
        return [Detection("person", 0.8, (0, 0, 84, 96))]


def test_rehearsal_uses_temporary_data(capsys):
    assert inspect(Model(), [(np.zeros((100, 100, 3), np.uint8), 0, None)]) == 1
    assert "worker observations 1" in capsys.readouterr().out


def test_reject_bad_sample(tmp_path):
    clip = tmp_path / "clip.avi"
    clip.write_text("bad")
    with pytest.raises(ValueError):
        next(frames(clip, 2))
