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


def test_cropped_head_cannot_trigger_on_unclipped_cue():
    track = Tracker()
    cropped = Detection("person", 0.96, (10, 0, 110, 200))
    cue = Detection("no_helmet", 0.91, (25, 5, 50, 35))
    for _ in range(9):
        row = track.update([cropped, cue], (180, 240))[0]
        assert row["helmet"]["reason"] == "Cropped view"
        assert row["state"] == "uncertain" and not row["alerts"]


def test_one_incomplete_sample_interrupts_compliance():
    track = Tracker()
    helmet = Detection("helmet", 0.91, (25, 15, 50, 35))
    vest = Detection("vest", 0.84, (10, 55, 95, 145))
    for _ in range(3):
        row = track.update([person(0), helmet, vest])[0]
    assert row["state"] == "compliant"
    assert track.update([person(0), vest])[0]["state"] == "uncertain"
    assert track.update([person(0), helmet, vest])[0]["state"] == "uncertain"


def test_trigger_keeps_only_uninterrupted_samples():
    tracker = Tracker()
    for score in (0.93, 0.95, 0.51, 0.79, 0.82, 0.73):
        row = tracker.update([person(0), Detection("no_vest", score, (15, 60, 85, 145))])[0]
    assert row["alerts"] == ["vest"]
    assert row["vest"]["trigger_scores"] == [0.79, 0.82, 0.73]


def test_uncertain_reasons_reset_confirmation():
    tracker = Tracker()
    valid = Detection("no_helmet", 0.87, (30, 14, 64, 32))

    def helmet(*hits):
        return tracker.update([person(0), *hits], (250, 250))[0]["helmet"]

    for other, reason in [
        (Detection("no_helmet", 0.85, (0, 15, 30, 35)), "Cropped view"),
        (Detection("no_helmet", 0.85, (40, 15, 45, 30)), "Too little detail"),
        (Detection("no_helmet", 0.90, (68, 15, 130, 35)), "No matching cue"),
        (Detection("no_helmet", 0.50, valid.box), "Below confidence threshold"),
    ]:
        assert helmet(valid)["samples"] == 1
        assert helmet(valid)["samples"] == 2
        result = helmet(other)
        assert result["reason"] == reason and not result["samples"]
        assert result["confidence"] is None and result["bbox"] is None
    assert helmet(valid, Detection("helmet", 0.5, valid.box))["reason"] == "Conflicting cues"
    assert helmet(valid, person(25))["reason"] == "Overlapping workers"
