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
    out = capsys.readouterr().out
    assert "worker observations 1" in out
    assert "Uncertain detection\x27: 2" in out


def test_reject_bad_sample(tmp_path):
    clip = tmp_path / "clip.avi"
    clip.write_text("bad")
    with pytest.raises(ValueError):
        next(frames(clip, 2))


def test_reel_checks_integrity_before_replacement(tmp_path):
    from sample_clip import build

    old = tmp_path / "synthetic-ppe-test.avi"
    old.write_bytes(b"previous reel")
    with pytest.raises(ValueError):
        build(tmp_path, lambda name: b"invalid")
    assert old.read_bytes() == b"previous reel"
