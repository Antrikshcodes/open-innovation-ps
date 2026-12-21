"""Install the reviewed checkpoint only after a digest match."""

from hashlib import sha256
from urllib.request import urlopen

from app.config import DIGEST, REVISION, WEIGHTS

if __name__ == "__main__":
    url = f"https://huggingface.co/baskarmother/yolov8-ppe-construction/resolve/{REVISION}/best.pt"
    if WEIGHTS.exists() and sha256(WEIGHTS.read_bytes()).hexdigest() == DIGEST:
        print("Verified existing model", WEIGHTS)
    else:
        with urlopen(url, timeout=90) as response:
            data = response.read(8_000_000)
        if sha256(data).hexdigest() != DIGEST:
            raise SystemExit("Checkpoint digest mismatch. No file installed.")
        WEIGHTS.parent.mkdir(parents=True, exist_ok=True)
        temp = WEIGHTS.with_suffix(".partial")
        temp.write_bytes(data)
        temp.replace(WEIGHTS)
        print("Verified and installed", WEIGHTS)
