import pytest

from app.detection.model import Detection
from evaluation.scoring import Score, targets
from evaluation import media


def test_duplicate_and_substitution_are_not_true_positives(tmp_path):
    path = tmp_path / "boxes.txt"
    path.write_text("4 0.25 0.25 0.5 0.5\n1 0.75 0.75 0.5 0.5")
    truth = list(targets(path, 200, 100))
    assert truth[0] == ("vest", (0, 0, 100, 50))
    score = Score()
    vest = Detection("vest", 0.8, truth[0][1])
    score.add(truth, [vest, vest, Detection("helmet", 0.9, truth[1][1])])
    report = score.report()
    assert report["actual_by_predicted"][1][0] == 1
    assert report["classes"]["vest"]["precision"] == 0.5
    assert report["classes"]["vest"]["f1"] == 0.6667
    assert report["classes"]["helmet"]["fp"] == 1
    assert report["classes"]["no_helmet"]["fn"] == 1
    assert report["classes"]["person"]["recall"] is None


def test_unreviewed_candidate_never_reaches_opencv(tmp_path):
    from compare_ppe import Candidate

    model = tmp_path / "unknown.onnx"
    model.write_bytes(b"unknown")
    with pytest.raises(ValueError, match="exact reviewed"):
        Candidate("p2", model)


def test_retention_requires_a_worker_and_preserves_class():
    from evaluate import attributed

    person = Detection("person", 0.9, (10, 10, 100, 180))
    helmet = Detection("no_helmet", 0.82, (45, 15, 70, 43))
    assert list(attributed([helmet], 200, 200)) == []
    assert list(attributed([person, helmet], 200, 200)) == [person, helmet]


def test_manifest_and_digest_guard(tmp_path):
    test = list(media.fixtures())
    validation = list(media.fixtures(validation=True))
    assert len(test) == 180 and len(validation) == 238
    assert not {d for p, _, d in test if p.suffix == ".jpg"} & {
        d for p, _, d in validation if p.suffix == ".jpg"
    }
    path = tmp_path / "test"
    path.write_bytes(b"wrong")
    with pytest.raises(ValueError, match="Checksum"):
        media.verify((path, "unused", "abc"), download=True)
    assert path.read_bytes() == b"wrong"
