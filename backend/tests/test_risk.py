from app.detection.model import Detection
from app.detection.risk import Risk
from app.detection.tracking import Tracker


def test_proximity_and_tracking():
    risk = Risk(0.03)
    worker = {"track": 3, "bbox": (5, 5, 50, 80), "confidence": 0.9}

    def sample(x):
        machines = risk.machines([Detection("Truck", 0.87, (x, 5, x + 20, 70))])
        return risk.evaluate([worker], {3}, machines, [], 100, 100, {"source": "Test"})

    assert not sample(53)
    assert not sample(53)
    event = sample(53)[0]
    assert (
        event.machine_id == 1
        and event.worker_id == 3
        and event.type == "Potential proximity risk"
    )
    assert not sample(53)
    assert not sample(60)
    assert sum(len(sample(53)) for _ in range(3)) == 1


def test_zone_entries_and_loss():
    tracker = Tracker()
    risk = Risk()
    z = {
        "id": "z",
        "name": "Edge",
        "reference": "feet",
        "severity": "Medium",
        "points": [(0, 0), (0.5, 0), (0.5, 0.8), (0, 0.8)],
    }

    def move(bottom):
        workers = tracker.update(
            [Detection("person", 0.85, (10, 10, 60, bottom))] if bottom else []
        )
        return risk.evaluate(
            workers, tracker.tracks, [], [z], 100, 100, {"source": "Test"}
        )

    assert not move(84)
    assert move(80)[0].worker_id == 1
    assert not move(None)
    assert not move(75)
    assert not move(85)
    assert move(76)[0].zone_name == "Edge"
    for _ in range(6):
        move(None)
    assert move(76)[0].worker_id == 2


def test_predicted_motion_across_gap_and_reordered_detections():
    tracker = Tracker()

    def p(x):
        return Detection("person", 0.9, (x, 10, x + 40, 120))

    assert [r["track"] for r in tracker.update([p(0), p(170)])] == [1, 2]
    assert [r["track"] for r in tracker.update([p(155), p(15)])] == [2, 1]
    tracker.update([])
    assert [r["track"] for r in tracker.update([p(45), p(125)])] == [1, 2]
