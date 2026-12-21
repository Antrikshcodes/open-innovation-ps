import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
DATA = ROOT / os.getenv("SITEGUARD_DATA", "backend/data")
WEIGHTS = ROOT / os.getenv("SITEGUARD_WEIGHTS", "backend/weights/buildvision-v03.pt")
# Keep a Phase 1/2 default checkpoint intact during upgrades.
if WEIGHTS == ROOT / "backend/weights/best.pt":
    WEIGHTS = WEIGHTS.with_name("buildvision-v03.pt")
ONNX_WEIGHTS = WEIGHTS.with_suffix(".onnx")
ONNX_DIGEST = "55f4dd2f53158eac4ff093d938b9fbda80c99454a03672145bbc36f539988249"
ENGINE = os.getenv("SITEGUARD_ENGINE", "auto")
if ENGINE not in ("auto", "torch", "opencv"):
    raise RuntimeError("SITEGUARD_ENGINE must be auto, torch or opencv.")
DEVICE = os.getenv("SITEGUARD_DEVICE", "auto")
ORIGINS = os.getenv(
    "SITEGUARD_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",")
LIMIT = max(1, int(os.getenv("SITEGUARD_UPLOAD_MB", "200"))) * 1048576
FPS = max(1, min(5, int(os.getenv("SITEGUARD_SAMPLE_FPS", "2"))))
REVISION = "536995acc2a157197b6adf90c60ccc4c55ce528e"
DIGEST = "ab31a6b2ddcd21a081d6393a11e8062a058c218c333be11481fc0678a9c67e2e"


def confidence(name, default, minimum):
    value = float(os.getenv("SITEGUARD_" + name, str(default)))
    if not minimum <= value <= 1:
        raise RuntimeError(f"SITEGUARD_{name} must be between {minimum} and 1.")
    return value


PERSON_CONF = confidence("PERSON_CONF", 0.50, 0.35)
PPE_CONF = confidence("PPE_CONF", 0.50, 0.35)
NEGATIVE_CONF = confidence("NEGATIVE_CONF", 0.65, 0.65)
MACHINE_CONF = confidence("MACHINE_CONF", 0.50, 0.35)


PERSON_WEIGHTS = ROOT / "backend/weights/yolov8n.pt"
PERSON_DIGEST = "f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36"
