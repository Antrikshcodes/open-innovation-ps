"""Optional noncommercial test input. Never adds records or annotations to SiteGuard."""

from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

import cv2
import numpy as np

SOURCE = "https://github.com/Simuletic/cctv-ppe-compliance-detection-dataset"
REV = "c196a62478bf9789d2e71fe47dff42133b4a6010"
BASE = f"https://raw.githubusercontent.com/Simuletic/cctv-ppe-compliance-detection-dataset/{REV}/images/val/"
FILES = {
    "ppe_0004.jpg": "40a6a9ab76264acec841bd0b933586efefb114771d13ebf985a0eb826fe36c19",
    "ppe_0022.jpg": "15dd352697d4dbd7fa0eb2be5b339ded073317595aac2ade920f7f060861752e",
    "ppe_0028.jpg": "063ad469babb364f3e19bee1b4fe23d86fa47aa8d28f5611687734f5d5bfee3d",
    "ppe_0032.jpg": "65936f700d056b32c8e460b235aace748a086d890f311aa61088e73d072991ee",
    "ppe_0034.jpg": "0b0eea7ad05ee2c6c1c9d8bd17ca62b45efb73eef981113d71b81df3027a960c",
    "ppe_0035.jpg": "da89aa308db8bf3787d1ee898b67bfc45b1c9a4de2120756616a1f24261170af",
    "ppe_0037.jpg": "c22399b94d771cdec49b31e3d6c3e74ca3f374af46db65d8adb773f0460fe384",
    "ppe_0040.jpg": "79069d893a92d10541d50e41af782bff69003e73d3b038020e1b630d2b7bd3b6",
}
CREDIT = f"""Simuletic · CCTV Construction PPE Compliance Detection Dataset
{SOURCE}/tree/{REV}
CC BY-NC 4.0 · https://creativecommons.org/licenses/by-nc/4.0/
Synthetic validation stills resized, captioned and repeated as a test reel.
{", ".join(FILES)}
This is not continuous footage. Do not use repeated observations to evaluate accuracy.
"""


def download(name):
    with urlopen(BASE + name, timeout=40) as r:
        return r.read(1_000_000)


def build(folder, read=download):
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "synthetic-ppe-test.avi"
    with TemporaryDirectory(dir=folder) as tmp:
        clip = Path(tmp) / target.name
        writer = cv2.VideoWriter(
            str(clip), cv2.VideoWriter_fourcc(*"MJPG"), 10, (1280, 720)
        )
        if not writer.isOpened():
            raise RuntimeError("MJPEG encoder unavailable")
        try:
            for i, (name, digest) in enumerate(FILES.items(), 1):
                data = read(name)
                if sha256(data).hexdigest() != digest:
                    raise ValueError(f"Test image checksum failed for {name}")
                image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
                frame = cv2.resize(image, (1280, 720), interpolation=cv2.INTER_AREA)
                cv2.rectangle(frame, (0, 690), (1280, 720), (30, 25, 21), -1)
                cv2.putText(
                    frame,
                    f"SYNTHETIC STILL  {i}/{len(FILES)}    |    Simuletic    CC BY-NC 4.0    |    Repeated for software testing",
                    (18, 711),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.58,
                    (255, 255, 255),
                    1,
                    cv2.LINE_AA,
                )
                for _ in range(30):
                    writer.write(frame)
        finally:
            writer.release()
        target.with_suffix(".txt").write_text(CREDIT, encoding="utf-8")
        clip.replace(target)
        with target.open("rb") as stream:
            target.with_suffix(".sha256").write_text(
                file_digest(stream, "sha256").hexdigest()
            )
    return target


if __name__ == "__main__":
    print(CREDIT)
    print(build(Path(__file__).resolve().parent / "data" / "samples"))
