"""Make blind listening pairs with constant, loudness-matched gains."""

import argparse
import json
import random
import subprocess
from pathlib import Path

import numpy as np
from foley.dsp import db
from foley.render import render, write_wav
from library import ffmpeg
from synth import load_patch

EFFECTS = ("hinge", "duck", "car", "motorbike", "siren", "gunshot")
REVISED = ("hinge", "duck", "gunshot")
RATE = 48000


def loudness(samples):
    """Measure the input only. Never route the processed audio into the comparison."""
    result = subprocess.run(
        [
            ffmpeg(),
            "-hide_banner",
            "-nostats",
            "-f",
            "f32le",
            "-ar",
            str(RATE),
            "-ac",
            "2",
            "-i",
            "pipe:0",
            "-af",
            "loudnorm=print_format=json",
            "-f",
            "null",
            "-",
        ],
        input=samples.astype("<f4").tobytes(),
        capture_output=True,
        check=True,
        timeout=30,
    )
    log = result.stderr.decode(errors="replace")
    stats = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    level = float(stats["input_i"])
    if not np.isfinite(level):
        raise ValueError("unmeasurable audio")
    return level


def matched_pair(name, versions=("v3", "v4"), library=None):
    pair = []
    for version in versions:
        preset = f"{name}_{version}"
        if version == "v6":
            from foley.neural import replay

            folder = library / "neural"
            patch = json.loads((folder / f"{preset}.json").read_text(encoding="utf-8-sig"))
            y = replay(dict(patch, stereo=True), folder / f"{preset}.source.wav")
        else:
            patch = load_patch(preset)
            _, y, _ = render(dict(patch, scratch=True, stereo=True, rate=RATE))
        pair.append((preset, y, loudness(y)))
    target = min(-20, *(level for _, _, level in pair))
    return [(preset, y * db(target - level)) for preset, y, level in pair]


def compare(folder, seed=None, v5=False, v6=None):
    if folder.exists():
        raise FileExistsError("choose a new comparison folder")
    rng = random.Random(seed)
    clips = []
    key = []
    pause = np.zeros((int(0.36 * RATE), 2))
    # Counterbalance presentation order across effects.
    names = REVISED if v5 or v6 else EFFECTS
    versions = ("v5", "v6") if v6 else ("v4", "v5") if v5 else ("v3", "v4")
    count = len(names) // 2
    if len(names) % 2:
        count += rng.randrange(2)
    newer_first = rng.sample(names, count)
    for name in names:
        pair = matched_pair(name, versions, v6)
        if name in newer_first:
            pair.reverse()
        levels = []
        for preset, clip in pair:
            # Check the final 16-bit signal too, including any loudness gate changes.
            level = loudness(np.rint(clip * 32767) / 32768)
            levels.append(level)
            key.append(f"{sum(map(len, clips)) / RATE:06.2f}s   {preset:16} {level:.2f} LUFS")
            clips.extend((clip, pause))
        if abs(levels[0] - levels[1]) > 0.3:
            raise ValueError(f"{name} needs manual matching")
        clips.append(pause)
    folder.mkdir(parents=True)
    write_wav(folder / "pairs.wav", RATE, np.concatenate(clips[:-2]))
    (folder / "key.txt").write_text(chr(10).join(key) + chr(10), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--seed", type=int, help="repeat the order")
    version = parser.add_mutually_exclusive_group()
    version.add_argument("--v5", action="store_true", help="compare only the three V4/V5 pairs")
    version.add_argument(
        "--v6",
        type=Path,
        metavar="LIBRARY",
        help="compare V5 to the V6 takes in an audio-library checkout",
    )
    args = parser.parse_args()
    try:
        compare(args.folder, args.seed, args.v5, args.v6)
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        parser.error(str(e))
