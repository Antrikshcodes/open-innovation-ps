import numpy as np
import pytest

from app.detection.model import Detection
from evaluation import trajectories
from evaluation.sard import MEMBERS, clip


def test_missing_and_opposite_remain_in_denominator(monkeypatch):
    monkeypatch.setattr(trajectories, "FPS", 2)
    monkeypatch.setattr(trajectories, "sample_video",
                        lambda _: ((np.zeros((303, 540, 3), np.uint8), i / 2, 0) for i in range(8)))

    class TestDetector:
        index = -1

        def predict(self, image):
            self.index += 1
            if self.index < 3:
                return []
            return [Detection("person", 0.94, (258, 40, 318, 141)),
                    Detection("no_helmet", 0.83, (277, 43, 302, 60))]

    report = trajectories.trajectory("ladder", None, TestDetector())
    assert report["items"]["helmet"] == dict(labeled=7, correct=0, opposite=5, missed=2,
                                             uncertain=0, events=[[1, 2.5]])
    assert report["items"]["vest"]["uncertain"] == 5


def test_sampling_mismatch_and_unverified_video(monkeypatch, tmp_path):
    monkeypatch.setattr(trajectories, "FPS", 1)
    with pytest.raises(ValueError, match="SAMPLE_FPS"):
        trajectories.trajectory("saw", None, None)
    monkeypatch.setattr("evaluation.sard.ROOT", tmp_path)
    (tmp_path / "sard-saw.mp4").write_bytes(b"other content")
    with pytest.raises(ValueError, match="mismatched"):
        clip("saw")
    assert len(MEMBERS) == 4
