"""Check the local guided presentation without creating incidents or resetting data."""

from hashlib import file_digest
from pathlib import Path

import httpx

REEL = Path(__file__).resolve().parent / "data/samples/synthetic-ppe-test.avi"


def verify(client, reel=REEL):
    def get(path):
        return client.get(path).raise_for_status().json()

    health = get("/health")
    if (
        health.get("demo") is not True
        or get("/api/auth/status").get("storage") != "local"
    ):
        raise ValueError(
            "Use bash scripts/start.sh --demo on the presentation machine."
        )
    if (
        not health.get("sample_ready")
        or not reel.is_file()
        or not reel.with_suffix(".sha256").is_file()
    ):
        raise ValueError("Prepare the reel with bash scripts/rehearse.sh --synthetic.")
    with reel.open("rb") as f:
        if (
            file_digest(f, "sha256").hexdigest()
            != reel.with_suffix(".sha256").read_text().strip()
        ):
            raise ValueError(
                "Reel checksum mismatch. Run bash scripts/rehearse.sh --synthetic again."
            )
    sessions = get("/api/sessions")
    if sessions["active"] or get("/api/video/current"):
        raise ValueError("Stop the camera or finish the analysis first.")
    if (
        sessions["history"]
        or get("/api/dashboard/stats")["total"]
        or get("/api/zones")
        or get("/api/cameras")
    ):
        raise ValueError(
            "Demo has prior activity or configuration. Use Overview > Reset demo > Start fresh for a clean pitch."
        )
    model = client.post("/api/model/load").raise_for_status().json()["model"]
    if (
        model["state"] != "ready"
        or model["engine"] != "opencv"
        or model["device"] != "cpu"
    ):
        raise ValueError("Expected a ready OpenCV CPU detector. Check Settings.")
    return f"{model['checkpoint']} loaded on CPU. Configured sampling rate is {health['sample_fps']} fps."


if __name__ == "__main__":
    try:
        with httpx.Client(
            base_url="http://127.0.0.1:8100",
            headers={"Origin": "http://127.0.0.1:3100"},
            trust_env=False,
            timeout=30,
        ) as client:
            print(verify(client))
    except (ValueError, httpx.HTTPError, OSError, KeyError, TypeError) as exc:
        raise SystemExit(
            f"Pitch check failed. {exc} Check the demo API, sample and model in Settings."
        ) from exc
    print(
        "Clean demo and verified reel. Open http://127.0.0.1:3100 and choose Try synthetic reel."
    )
