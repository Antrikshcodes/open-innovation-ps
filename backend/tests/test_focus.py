import numpy as np
import pytest

from app.detection.model import Detection
from app.detection.focus import refine

frame = np.zeros((480, 640, 3), np.uint8)
person = Detection("person", 0.88, (200, 100, 300, 300))
cue = Detection("no_helmet", 0.71, (50, 25, 90, 50))


def test_skip_resolved_items_and_limit_new_positives_to_small_subjects():
    hits = [person, Detection("helmet", 0.88, (225, 104, 265, 129)),
            Detection("vest", 0.86, (210, 160, 275, 230))]
    assert refine(frame, hits, lambda _: pytest.fail("unnecessary second pass")) == hits
    positive = Detection("helmet", 0.88, cue.box)
    assert len(refine(frame, [person], lambda _: [positive])) == 2
    assert refine(frame[:340, :360], [person], lambda _: [positive]) == [person]


def test_mapping_and_no_original_mutation():
    hits = [person]
    result = refine(frame, hits, lambda _: [cue, cue])
    assert hits == [person]
    assert result == [person, Detection("no_helmet", 0.71, (225, 104, 265, 129))]


@pytest.mark.parametrize("items", [
    [Detection("no_helmet", 0.649, cue.box)],
    [Detection("no_helmet", 0.99, (0, 5, 60, 50))],
    [Detection("no_helmet", 0.93, (45, 110, 80, 132))],
    [cue, Detection("helmet", 0.44, cue.box)],
    [Detection("person", 0.91, cue.box)],
])
def test_ignore_clipped_misplaced_conflicting_and_weak_items(items):
    assert refine(frame, [person], lambda _: items) == [person]


def test_full_frame_disagreement_vetoes_new_cue_and_work_is_bounded():
    seen = []

    def predict(crop):
        seen.append(crop.shape)
        return [cue]

    hits = [person, Detection("helmet", 0.49, (225, 104, 265, 129))]
    assert refine(frame, hits, predict) == hits
    assert refine(frame, [], predict) == []
    refine(frame, [person] * 10, predict)
    assert len(seen) == 3
