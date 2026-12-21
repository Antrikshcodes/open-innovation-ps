"""Opt-in local fixtures. No media is distributed with the project."""

import argparse
import subprocess
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1] / "data/cv"
# Roboflow 100 construction-safety-gsnvb v1, CC BY 4.0, mirrored by LibreYOLO.
BASE = "https://huggingface.co/datasets/LibreYOLO/construction-safety-gsnvb/resolve/5a26ef51fa718295cb0c7fec1015056dd28f8798/"
# Original Commons uploads in order: Akum20 (CC0), CDC/NIOSH (PD-USGov),
# Eric Harrison (CC BY-SA 2.0). Attribution and links in docs/cv-evaluation.md.
VIDEOS = [
    ("https://upload.wikimedia.org/wikipedia/commons/d/d6/Men_at_work_in_building_site.webm",
     "f7cbf03f56e0a864ddba057c47b8a67c57f176e10e04995c59e14d8ab00024d7"),
    ("https://upload.wikimedia.org/wikipedia/commons/2/29/Construction_Workers_and_Musculoskeletal_Disorders.webm",
     "a9d624975c1ba01ad6fe2baddcb8d9a14b1f9e4153188f5f1ef571a7d54263f8"),
    ("https://upload.wikimedia.org/wikipedia/commons/0/0e/Workers_on_the_roof.webm",
     "e027cc1e91f6e6cb573edb465c5036f4227019d9675ef9ca21d9949b392b1a51"),
]


def fixtures(videos=False, *, validation=False):
    if videos:
        for i, (url, digest) in enumerate(VIDEOS):
            yield ROOT / f"clip{i}.webm", url, digest
        return
    split, size, manifest = (
        ("valid", 119, "rf100-valid.sha256") if validation else ("test", 90, "rf100.sha256")
    )
    lines = Path(__file__).with_name(manifest).read_text().splitlines()
    if len(lines) != size or len(set(line.split()[0] for line in lines)) != size:
        raise ValueError(f"Expected the complete {size}-image {split} split.")
    for row in lines:
        name, jpg, txt = row.split()
        for key, digest in [(f"{split}/images/{name}.jpg", jpg), (f"{split}/labels/{name}.txt", txt)]:
            yield ROOT / key, BASE + key, digest


def verify(entry, download=False):
    path, url, digest = entry
    if path.is_file():
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch. Move aside {path} before retrying.")
        return path
    if not download:
        raise FileNotFoundError(f"Missing {path}. See evaluation/media.py --help")
    path.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=path.parent) as temp:
        stage = Path(temp) / "download"
        subprocess.run(["curl", "--proto", "=https", "--max-filesize", "20000000",
                        "--max-time", "120", "--retry", "2", "-fsSL", url, "-o", str(stage)],
                       check=True)
        if sha256(stage.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {url}")
        stage.replace(path)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--validation", action="store_true", help="Use RF100 validation data")
    source.add_argument("--videos", action="store_true", help="Use Commons videos instead of RF100")
    parser.add_argument("--download", action="store_true", help="Download missing files with curl")
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=4) as pool:
        paths = list(pool.map(lambda item: verify(item, args.download), fixtures(args.videos, validation=args.validation)))
    print(f"Verified {len(paths)} files under {ROOT}")
