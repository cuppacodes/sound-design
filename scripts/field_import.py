"""Download one named CC0 recording, cut a 48 kHz mono source and print its recipe entry."""

import argparse
import json
from pathlib import Path
from urllib.request import urlopen

from foley.environments import slug
from foley.field import origin, save


def fetch(track, library, name, start=None, length=1.5):
    if not slug(name).startswith("cc0_"):
        raise ValueError("use a cc0_ source name")
    path = library / "field" / (name + ".source.wav")
    if path.exists() or path.is_symlink() or path.parent.is_symlink():
        raise FileExistsError(path)
    with urlopen(origin(track), timeout=30) as f:
        raw = f.read(72_000_001)
    if len(raw) > 72_000_000:
        raise ValueError("track exceeds the 72 MB import budget")
    return save(raw, path, track, start, length)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("track", help="e.g. Master Tracks/1911/A_41.wav")
    cli.add_argument("name", help="a new cc0_ identifier")
    cli.add_argument("--library", type=Path, required=True)
    cli.add_argument("--start", type=float, help="seconds, default detects a strong onset")
    cli.add_argument("--length", type=float, default=1.5, help="maximum duration in seconds")
    a = cli.parse_args()
    try:
        entry = fetch(a.track, a.library, a.name, a.start, a.length)
        print(json.dumps({a.name: entry}, indent=2))
    except (ValueError, OSError, EOFError) as e:
        cli.error(str(e))
