"""Install reviewed checkpoints atomically after digest checks."""

from hashlib import sha256
from urllib.request import urlopen

from app.config import DIGEST, PERSON_DIGEST, PERSON_WEIGHTS, REVISION, WEIGHTS


def install(url, path, digest):
    if path.exists() and sha256(path.read_bytes()).hexdigest() == digest:
        print("Verified existing model", path)
        return
    with urlopen(url, timeout=90) as response:
        data = response.read(8_000_000)
    if sha256(data).hexdigest() != digest:
        raise SystemExit("Checkpoint digest mismatch. No file installed.")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".partial")
    temp.write_bytes(data)
    temp.replace(path)
    print("Verified and installed", path)


if __name__ == "__main__":
    install(
        f"https://huggingface.co/baskarmother/yolov8-ppe-construction/resolve/{REVISION}/best.pt",
        WEIGHTS,
        DIGEST,
    )
    install(
        "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt",
        PERSON_WEIGHTS,
        PERSON_DIGEST,
    )
