from pathlib import Path
from unittest.mock import Mock

import pytest

from app.services.media import Sessions


@pytest.mark.parametrize("failure", [None, "unlink", "end"])
def test_terminal_publication_follows_cleanup(monkeypatch, tmp_path, failure):
    repo = Mock()
    sessions = Sessions(repo, Mock())
    key = sessions.reserve("test.avi")

    def end(_):
        assert sessions.job(key)["state"] == "running"
        with pytest.raises(ValueError, match="Another video"):
            sessions.reserve("busy.avi")
        if failure == "end":
            raise RuntimeError("private detail")

    repo.end_session.side_effect = end
    monkeypatch.setattr("app.services.media.sample_video", lambda _: iter(()))
    if failure == "unlink":

        def fail(*args, **kwargs):
            raise OSError("private detail")

        monkeypatch.setattr(Path, "unlink", fail)
    sessions.video(key, tmp_path / "test.avi")
    repo.end_session.assert_called_once()
    job = sessions.job(key, cancel=True)
    assert job["state"] == ("failed" if failure else "complete")
    assert "private detail" not in str(job)
    assert not job["cancel"]
    assert not sessions.snapshot() and sessions.current_job() is None
    job["state"] = "changed"
    assert sessions.job(key)["state"] != "changed"
