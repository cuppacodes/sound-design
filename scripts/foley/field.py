"""Opt-in import from one pinned CC0 collection. Mixing never needs the network."""

import hashlib
import io
import re
from urllib.parse import quote

import numpy as np
from scipy import signal
from scipy.io import wavfile

from .dsp import unit
from .render import write_wav
from .scene import RATE

REV = "beb2f4041f3d6740fa0aeaf0e71159bd65a78c1b"
REPO = "buddingmonkey/FreeFirearmsSFXLibrary"
LICENSE = "https://creativecommons.org/publicdomain/zero/1.0/"
CREDIT = "Free Firearms SFX Library, Ben Jaszczak and team"


def origin(track):
    if (
        not isinstance(track, str)
        or not re.fullmatch(
            r"(Master Tracks|Prepared SFX)/[A-Za-z0-9 .&_-]{1,70}/[A-X]_[0-9]{1,2}P?[.]wav", track
        )
        or ".." in track
        or "/./" in track
    ):
        raise ValueError("use the exact collection path, including the WAV filename")
    return f"https://raw.githubusercontent.com/{REPO}/{REV}/{quote(track)}"


def validate_field(name, spec):
    fields = {"track", "start_frame", "frames", "source_sha256", "original_sha256", "license"}
    if not name.startswith("cc0_") or not isinstance(spec, dict) or set(spec) != fields:
        raise ValueError("incomplete field provenance")
    origin(spec["track"])
    if spec["license"] != LICENSE or any(
        not isinstance(spec[k], str) or not re.fullmatch("[a-f0-9]{64}", spec[k])
        for k in ("source_sha256", "original_sha256")
    ):
        raise ValueError("invalid field license or digest")
    for k, lo, hi in (("start_frame", 0, 600 * RATE), ("frames", RATE // 20, 30 * RATE)):
        if type(spec[k]) is not int or not lo <= spec[k] <= hi:
            raise ValueError(f"invalid field {k}")
    return spec["frames"] / RATE


def prepare(raw, start, length):
    """Mono edit in 48 kHz frames. Auto mode leaves 12 ms before the first strong attack."""
    rate, pcm = wavfile.read(io.BytesIO(raw))
    if rate not in (48000, 96000, 192000) or pcm.dtype.kind != "i" or pcm.ndim not in (1, 2):
        raise ValueError("expected integer PCM at 48, 96 or 192 kHz")
    if pcm.ndim == 2 and pcm.shape[1] != 2:
        raise ValueError("use mono or stereo")
    if not 0.05 <= length <= 30 or not len(pcm):
        raise ValueError("choose a 50 ms to 30 second excerpt")
    x = pcm.astype(float) / (np.iinfo(pcm.dtype).max + 1)
    if x.ndim == 2:
        x = x.mean(axis=1)
    if rate != RATE:
        x = signal.resample_poly(x, 1, rate // RATE)
    if abs(x).max() < 1e-7:
        raise ValueError("silent field input")
    if start is None:
        first = int(np.argmax(abs(x) >= abs(x).max() * 0.065))
        i = max(0, first - round(0.012 * RATE))
    else:
        if not 0 <= start <= 600:
            raise ValueError("invalid start time")
        i = round(start * RATE)
    y = x[i : i + round(length * RATE)]
    if len(y) < RATE // 20 or abs(y).max() < 1e-7:
        raise ValueError("empty or short edit")
    return i, 0.89 * unit(y)


def save(raw, path, track, start, length):
    origin(track)
    i, y = prepare(raw, start, length)
    write_wav(path, RATE, y)
    return {
        "track": track,
        "start_frame": i,
        "frames": len(y),
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "original_sha256": hashlib.sha256(raw).hexdigest(),
        "license": LICENSE,
    }
