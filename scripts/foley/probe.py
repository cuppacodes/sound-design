"""Measure a reference in memory. Returns numbers only, never reusable audio."""

from pathlib import Path

import numpy as np
from scipy.io import wavfile


def measure(samples, rate):
    if (
        samples.ndim not in (1, 2)
        or (samples.ndim == 2 and samples.shape[1] not in (1, 2))
        or not 8000 <= rate <= 192000
        or not 0.05 <= len(samples) / rate <= 60
    ):
        raise ValueError("use mono/stereo WAV, 8 to 192 kHz and 0.05 to 60 seconds")
    x = samples.astype(float).reshape(len(samples), -1)
    if samples.dtype.kind == "u":
        x -= (np.iinfo(samples.dtype).max + 1) / 2
    if not np.isfinite(x).all() or abs(x).max() <= 0:
        raise ValueError("silent or invalid audio")
    x /= abs(x).max()
    # Mean channel power avoids cancellation between microphone positions.
    power = (x * x).mean(axis=1)
    edges = np.rint(np.arange(int(len(x) * 1000 / rate) + 1) * rate / 1000).astype(int)
    energy = np.add.reduceat(power, edges[:-1])
    energy[-1] = power[edges[-2] : edges[-1]].sum()
    energy /= np.diff(edges)
    onset = int(np.argmax(energy > energy.max() * 0.003))
    e = energy[onset:]
    reference = e[:50].mean()

    def tail(start, end):
        if len(e) < end:
            return None
        return round(float(10 * np.log10(max(1e-12, e[start:end].mean() / reference))), 2)

    # 20 ms integration, then suppress isolated crossings with a 7-frame majority.
    env = energy[: len(energy) // 20 * 20].reshape(-1, 20).mean(axis=1)
    active = np.convolve((env > env.max() * 0.01).astype(int), np.ones(7), "full")
    changes = np.diff(np.r_[False, active[3 : 3 + len(env)] >= 3, False].astype(int))
    regions = [
        [int(a) * 20, int(b) * 20]
        for a, b in zip(np.flatnonzero(changes == 1), np.flatnonzero(changes == -1))
        if b - a >= 4
    ]
    return {
        "onset_ms": onset,
        "peak_after_onset_ms": int(e.argmax()),
        "crest_db": round(float(-10 * np.log10(power.mean())), 2),
        "relative_db_100_300": tail(100, 300),
        "relative_db_300_800": tail(300, 800),
        "active_ms": regions,
    }


def read(path):
    if Path(path).stat().st_size > 96_000_000:
        raise ValueError("trim the WAV to under 96 MB")
    rate, x = wavfile.read(path)
    return measure(x, rate)
