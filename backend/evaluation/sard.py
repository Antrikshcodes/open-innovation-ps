"""Small opt-in subset of Wu's SARD CoreSet v1 (CC BY 4.0).

Fetch only the four specified deflated member payloads. Never extract archive
paths or accept partial downloads. See docs/ppe-comparison.md for provenance.
"""

import argparse
from hashlib import sha256
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import zlib

from evaluation.media import ROOT

ARCHIVE = "https://zenodo.org/records/19926448/files/CoreSet.zip"
# Member data start, compressed byte count, SHA-256 of original video.
MEMBERS = {
    "ladder": (238707972, 1178491, "3bb2ebfba9861ff3a72cf1c03b349263c3fb95359db098f2bfc081934bab5528"),
    "bricks": (1708243104, 5880552, "4a3e611588e9506f890ca46d46511d13459cfaa2dce2b03694b77f0c85c59a73"),
    "mix": (2672530579, 14605874, "264108b054f4bfbbd684785495d381094ee98444d9b84d0b4bafabea872cabab"),
    "saw": (6557698958, 1561408, "bbbe8002a1f284362c3283a82751cdbd63877626eda77e9f911bec2f6ebabcb7"),
}


def clip(name, download=False):
    start, size, digest = MEMBERS[name]
    path = ROOT / f"sard-{name}.mp4"
    if not path.exists() and download:
        path.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=path.parent) as temp:
            payload = subprocess.check_output([
                "curl", "--proto", "=https", "--max-time", "120", "--retry", "2",
                "--max-filesize", str(size), "-fsSL", "-r", f"{start}-{start+size-1}", ARCHIVE,
            ])
            stream = zlib.decompressobj(-15)
            data = stream.decompress(payload, 20_000_000)
            if len(payload) != size or not stream.eof or sha256(data).hexdigest() != digest:
                raise ValueError(f"Invalid SARD archive member for {name}")
            stage = Path(temp) / "verified"
            stage.write_bytes(data)
            stage.replace(path)
    if not path.is_file():
        raise FileNotFoundError("Run python -m evaluation.sard --download")
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Move aside the mismatched file {path} before retrying.")
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    for key in MEMBERS:
        print("Verified", clip(key, args.download).name)
