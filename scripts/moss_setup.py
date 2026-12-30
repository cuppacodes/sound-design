"""Optional local CUDA runtime. Only the explicit --install operation uses the network."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path
from tempfile import NamedTemporaryFile

from foley.scene import MODEL, REVISION

RUNTIME = "6d24d68d3cb785c9ce8b627e18e1ae83c162c7f0"
HOME = Path(os.environ.get("CUPPA_SFX_HOME", "~/.local/share/cuppa-sfx")).expanduser().resolve()
PYTHON = HOME / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
WEIGHTS = HOME / "moss-v2"


def check_file(path, expected):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1024**2):
            h.update(block)
    if h.hexdigest() != expected:
        raise ValueError(
            f"Unexpected model checksum for {path.name}. Move that file aside and reinstall."
        )


def weights(install=False):
    manifest = json.loads(Path(__file__).with_name("moss-files.json").read_text(encoding="utf-8"))
    for name, digest in manifest.items():
        path = WEIGHTS / name
        if not path.resolve().is_relative_to(WEIGHTS.resolve()):
            raise ValueError("unexpected weight path")
        if not install or path.exists():
            check_file(path, digest)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {name}", flush=True)
        with NamedTemporaryFile(dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
        try:
            url = f"https://huggingface.co/{MODEL}/resolve/{REVISION}/{name}"
            with urllib.request.urlopen(url, timeout=180) as src, tmp.open("wb") as out:
                while data := src.read(1024**2):
                    out.write(data)
            check_file(tmp, digest)
            tmp.rename(path)
        finally:
            tmp.unlink(missing_ok=True)
    print(f"Verified {len(manifest)} model files", flush=True)


def install_runtime():
    if not PYTHON.is_file():
        if (HOME / "venv").exists():
            raise ValueError("incomplete environment, choose another CUPPA_SFX_HOME")
        subprocess.run(["uv", "venv", "--python", "3.12", str(HOME / "venv")], check=True)
    pip = ["uv", "pip", "install", "--python", str(PYTHON)]
    deps = Path(__file__).with_name("moss-requirements.txt")
    if os.name == "nt":
        pip.extend(["-c", str(Path(__file__).with_name("moss-windows-constraints.txt"))])
    subprocess.run([*pip, "-r", str(deps)], check=True)
    package = (
        f"git+https://github.com/OpenMOSS/MOSS-TTS.git@{RUNTIME}#subdirectory=moss_soundeffect_v2"
    )
    subprocess.run([*pip, "--no-deps", package], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--install",
        action="store_true",
        help="install the separate Python runtime and download about 11.2 GB of weights",
    )
    args = parser.parse_args()
    try:
        if args.install:
            install_runtime()
        if not PYTHON.is_file() or not (args.install or WEIGHTS.is_dir()):
            raise ValueError(
                "Missing V6 runtime or weights. Run python scripts/moss_setup.py --install first."
            )
        subprocess.run(
            [
                str(PYTHON),
                "-I",
                "-B",
                "-W",
                "ignore::SyntaxWarning",
                "-c",
                "import torch, moss_soundeffect_v2, sys; sys.exit(0 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else 'BF16 CUDA GPU required')",
            ],
            check=True,
        )
        weights(args.install)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
