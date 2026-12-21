from app.detection.model import Detection
from app.detection.tracking import Tracker


def person(left, score=0.9):
    return Detection("person", score, (left, 10, left + 100, 210))


def test_duplicates_expiry_and_non_reuse():
    tracker = Tracker()
    for _ in range(12):
        rows = tracker.update([person(21, 0.7), person(20), person(20)])
        assert len(rows) == 1 and rows[0]["confidence"] == 0.9
    for _ in range(5):
        assert not tracker.update([])
    assert tracker.update([person(20)])[0]["track"] == 1
    for _ in range(6):
        tracker.update([])
    assert not tracker.tracks
    assert tracker.update([person(20)])[0]["track"] == 2


def test_track_collision_does_not_transfer_pending_violation():
    tracker = Tracker()
    cue = Detection("no_helmet", 0.93, (35, 14, 55, 38))
    for _ in range(2):
        tracker.update([person(60), person(0), cue])
    assert tracker.tracks[2].streak['helmet'] == -2
    # The two people merge to one box, equally close to either track.
    row = tracker.update([person(30), cue])[0]
    assert not row["alerts"] and row["state"] == "uncertain"
