"""Transparent triage of raw effect takes. Rank technical defects only."""

import wave

import numpy as np
from scipy import signal

from .scene import RATE, read_source


def inspect(x):
    if x.ndim != 1 or len(x) < RATE // 10 or not np.isfinite(x).all():
        raise ValueError("use finite mono takes of at least 100 ms")
    peak = float(np.max(abs(x)))
    if peak < 0.0001:
        return {"score": 0, "flags": ["silent"]}
    y = x / peak
    hops = y[: len(y) // 960 * 960].reshape(-1, 960)
    rms = np.mean(hops**2, axis=1) ** 0.5
    crest = float(-10 * np.log10(np.mean(y**2)))
    flags = []
    penalty = 0
    # Look for flat tops even after V6 has scaled each take to 95% peak.
    hot = abs(y) > 0.9998
    if np.any(hot[2:] & hot[1:-1] & hot[:-2]):
        flags.append("flat peak")
        penalty += 40
    if abs(y.mean()) > 0.025:
        flags.append("DC offset")
        penalty += 15
    for name, edge in (("start", y[:96]), ("end", y[-96:])):
        amplitude = float(abs(edge).max())
        if amplitude > 0.035:
            flags.append("check " + name)
            penalty += min(4, 10 * amplitude)
    if rms[-1] > 0.4 * rms.max():
        flags.append("active tail")
        penalty += 3
    return {
        "score": max(1, round(100 - penalty, 1)),
        "flags": flags,
        "peak_s": round(int(abs(y).argmax()) / RATE, 3),
        "crest_db": round(crest, 1),
        "active_pct": round(100 * float((rms > 0.05 * rms.max()).mean()), 1),
    }


def load(path):
    with wave.open(str(path)) as f:
        frames = f.getnframes()
    if frames > 30 * RATE or frames < RATE // 10:
        raise ValueError("use dry takes between 100 ms and 30 seconds")
    return read_source(path, frames / RATE)


def signature(x):
    """Scale-free spectrum and coarse movement, with no neural embeddings."""
    f, energy = signal.welch(x, RATE, nperseg=4096)
    bands = np.histogram(f, bins=[0, 80, 180, 400, 900, 2000, 4400, 9000, 24000], weights=energy)[0]
    envelope = np.array([np.mean(part**2) for part in np.array_split(x, 12)])
    if min(bands.sum(), envelope.sum()) <= 0:
        raise ValueError("no usable energy for matching")
    return np.sqrt(np.r_[0.65 * bands / bands.sum(), 0.35 * envelope / envelope.sum()])


def shortlist(paths, like=None):
    ref = signature(load(like)) if like else None
    results = []
    for path in paths:
        x = load(path)
        row = {"path": str(path), **inspect(x)}
        if ref is not None and row["score"]:
            similarity = float(np.clip(ref @ signature(x), 0, 1))
            row["similarity"] = round(similarity, 4)
            row["score"] = round(row["score"] * (0.55 + 0.45 * similarity), 2)
        results.append(row)
    return sorted(results, key=lambda row: -row["score"])
