"""Normalized closed polygons with inclusive edges and a selectable worker anchor."""

from math import hypot

EPS = 1e-9


def cross(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def edge(a, b, p):
    return abs(cross(a, b, p)) <= EPS and all(
        min(x, y) - EPS <= z <= max(x, y) + EPS for x, y, z in zip(a, b, p)
    )


def edges(points):
    return list(zip(points, points[1:] + points[:1]))


def validate(points):
    if len(set(points)) != len(points):
        raise ValueError("Vertices must be distinct.")
    segments = edges(points)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in segments)
    if abs(area) < 0.0001:
        raise ValueError("Draw a larger polygon with non-collinear vertices.")
    for i, (a, b) in enumerate(segments):
        if edge(a, b, points[i - 1]) or edge(points[i - 1], a, b):
            raise ValueError("Adjacent edges cannot overlap.")
        for c, d in segments[i + 1 :]:
            if b == c or a == d:
                continue
            if (
                edge(a, b, c)
                or edge(a, b, d)
                or edge(c, d, a)
                or edge(c, d, b)
                or (
                    cross(a, b, c) * cross(a, b, d) < 0
                    and cross(c, d, a) * cross(c, d, b) < 0
                )
            ):
                raise ValueError("Polygon edges cannot cross or touch.")
    return points


def contains(points, point):
    x, y = point
    inside = False
    for a, b in edges(points):
        if edge(a, b, point):
            return True
        if (a[1] > y) != (b[1] > y) and x < a[0] + (y - a[1]) * (b[0] - a[0]) / (
            b[1] - a[1]
        ):
            inside = not inside
    return inside


def anchor(box, width, height, reference):
    l, t, r, b = box
    return ((l + r) / (2 * width), (b if reference == "feet" else (t + b) / 2) / height)


def gap(a, b, width, height):
    """Minimum 2D rectangle gap as a fraction of image diagonal."""
    return hypot(
        max(0, a[0] - b[2], b[0] - a[2]), max(0, a[1] - b[3], b[1] - a[3])
    ) / hypot(width, height)
