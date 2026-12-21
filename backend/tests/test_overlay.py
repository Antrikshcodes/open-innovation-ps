import numpy as np

from app.detection.overlay import annotate, gear_text, intersection, nearest, position
from app.detection.risk import Machine


def test_label_collision_and_edges():
    first = position((2, 0, 38, 50), (80, 30), (160, 100), [], [])
    second = position((0, 0, 38, 50), (80, 30), (160, 100), [first], [])
    assert not intersection(first, second)
    for x, y, r, b in (first, second):
        assert 0 <= x < r <= 160 and 0 <= y < b <= 100


def test_caption_protected_even_when_zone_reaches_lower_edge():
    frame = np.full((240, 420, 3), 33, np.uint8)
    zone = dict(
        id="credit",
        name="Test",
        points=[(0, 0), (1, 0), (1, 1), (0, 1)],
        reference="feet",
        severity="High",
    )
    result = annotate(frame, [], [], [zone], credit_rows=30)
    assert np.all(result[-30:] == 33)
    assert np.any(result[:-30] != 33)


def test_connector_for_gap_and_overlap():
    a = (5, 10, 25, 40)
    assert nearest(a, (30, 30, 45, 50)) == ((25, 35), (30, 35))
    assert nearest(a, (2, 0, 40, 50)) == ((15, 25), (15, 25))


def test_tag_uses_explicit_class_and_handles_tiny_frames():
    empty = {"label": "Uncertain detection", "confidence": None, "bbox": None}
    negative = {
        "label": "Helmet not detected",
        "confidence": 0.871,
        "bbox": (5, 0, 20, 12),
    }
    assert gear_text(empty, "Vest") == "Vest ?"
    assert gear_text(negative, "Helmet") == "No Helmet 87%"
    assert gear_text(dict(negative, samples=2), "Helmet") == "No Helmet? 87%"
    assert gear_text(dict(negative, samples=3), "Helmet") == "No Helmet 87%"
    person = dict(
        track=3,
        bbox=(0, 0, 29, 58),
        confidence=0.8,
        helmet=negative,
        vest=empty,
        state="uncertain",
        near=[1],
        zones=["a"],
    )
    zone = dict(
        id="a",
        name="Test",
        points=[(0, 0), (1, 0), (1, 1)],
        reference="center",
        severity="Medium",
    )
    image = annotate(
        np.zeros((60, 90, 3), np.uint8),
        [person],
        [Machine(1, "Truck", (26, 5, 86, 59), 0.9)],
        [zone],
    )
    assert image.shape == (60, 90, 3) and image.any()
