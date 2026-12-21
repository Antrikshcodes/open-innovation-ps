import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
DATA = ROOT / os.getenv("SITEGUARD_DATA", "backend/data")
WEIGHTS = ROOT / os.getenv("SITEGUARD_WEIGHTS", "backend/weights/best.pt")
DEVICE = os.getenv("SITEGUARD_DEVICE", "auto")
ORIGINS = os.getenv(
    "SITEGUARD_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",")
LIMIT = max(1, int(os.getenv("SITEGUARD_UPLOAD_MB", "200"))) * 1048576
FPS = max(1, min(5, int(os.getenv("SITEGUARD_SAMPLE_FPS", "2"))))
REVISION = "3213ed51de90cbc76e577e6944e84f7c74343526"
DIGEST = "8714b4b2bbde95b3a07dcdbe873995e34742b5ce628464a4da232721d4691ffe"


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
