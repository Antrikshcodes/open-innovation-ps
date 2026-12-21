import pytest

from app.detection.geometry import anchor, contains, gap, validate

square = [(0.2, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8)]


def test_polygon_geometry():
    assert validate(square) == square
    for shape in [
        square + [square[0]],
        [(0, 0), (1, 1), (0, 1), (0.7, 0)],
        [(0.1, 0.1), (0.2, 0.2), (0.3, 0.3)],
    ]:
        with pytest.raises(ValueError):
            validate(shape)
    assert contains(square, (0.8, 0.8)) and contains(square, (0.2, 0.3))
    assert contains(square[::-1], (0.3, 0.4))
    assert not contains(square, (0.9, 0.5))
    assert not contains([(0, 0), (1, 0), (1, 1), (0.5, 0.4), (0, 1)], (0.5, 0.7))


def test_anchor_not_box_overlap():
    assert not contains(square, anchor((10, 10, 70, 90), 100, 100, "feet"))
    assert contains(square, anchor((20, 20, 140, 180), 200, 200, "center"))
    assert gap((0, 0, 5, 5), (1, 1, 9, 9), 30, 40) == 0
    assert gap((0, 0, 5, 5), (8, 9, 10, 11), 30, 40) == 0.1
