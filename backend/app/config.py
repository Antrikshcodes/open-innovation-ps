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
