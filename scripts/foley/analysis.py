"""Measure magnitude, timing and partial trajectories for an offline effect.
Phase and sample data never enter the profile. All levels are relative to the input peak.
"""

import json
import re
import wave
from pathlib import Path

import numpy as np
from scipy import signal

# step, tonal window, maximum partials per frame, noise hop in milliseconds
PARAMETERS = {
    "car": (10, 68, 16, 8),
    "motorbike": (10, 72, 16, 8),
    "duck": (4, 24, 18, 4),
    "gunshot": (4, 22, 0, 2),
    "hinge": (7, 39, 12, 4),
    "siren": (6, 36, 6, 6),
}


def analyze(path, name, model, directory):
    """Local profile only. The caller decides which permitted source to measure."""
    if not re.fullmatch("[a-z][a-z0-9_]{0,39}", name):
        raise ValueError("use a lowercase identifier for the profile name")
    path = Path(path)
    if (directory / (name + ".json")).exists():
        raise ValueError("choose a new name, that profile is bundled with the engine")
    out = directory / "local" / (name + ".json")
    if out.exists():
        raise FileExistsError(f"profile already exists: {name}")
    if model not in PARAMETERS:
        raise ValueError(f"choose an analysis model from {', '.join(PARAMETERS)}")
    with wave.open(str(path), "rb") as w:
        rate = w.getframerate()
        n = w.getnframes()
        channels = w.getnchannels()
        if (
            rate not in (44100, 48000)
            or channels not in (1, 2)
            or w.getsampwidth() != 2
            or not rate * 0.05 <= n <= rate * 30
        ):
            raise ValueError("use a 0.05–30 second mono or stereo PCM16 WAV at 44.1 or 48 kHz")
        x = np.frombuffer(w.readframes(n), dtype="<i2")
        if len(x) != n * channels:
            raise ValueError("truncated source")
        x = x.reshape(n, channels).mean(axis=1) / 32768
    if np.max(abs(x)) < 0.0001:
        raise ValueError("silent source after mono fold-down")
    if rate != 48000:
        x = signal.resample_poly(x, 160, 147)
    step, window, voices, noise = PARAMETERS[model]
    profile = measure(x, 48000, step_ms=step, window_ms=window, partials=voices, noise_ms=noise)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x", encoding="utf-8") as f:
        json.dump(profile, f, separators=(",", ":"), allow_nan=False)
        f.write("\n")
    return out


def frames(x, length, step):
    padded = np.pad(x, length // 2)
    return np.lib.stride_tricks.sliding_window_view(padded, length)[::step]


def tracks(x, rate, ms, length, count):
    """Match spectral peaks across windows, with slope prediction at crossings."""
    if not count:
        return []
    size = 4 * length
    window = np.hanning(length)
    step = round(rate * ms / 1000)
    active = []
    finished = []
    for frame, section in enumerate(frames(x, length, step)):
        mag = 2 * abs(np.fft.rfft(window * section, size)) / window.sum()
        peaks = signal.find_peaks(mag, height=0.0007, distance=6)[0]
        peaks = peaks[(peaks > 1) & (peaks < 9000 * size / rate)]
        peaks = peaks[(-mag[peaks]).argsort()[:count]]
        current = []
        for k in peaks:
            a, b, d = np.log(mag[k - 1 : k + 2] + 1e-14)
            shift = 0.5 * (a - d) / (a + d - 2 * b)
            hz = round((k + shift) * rate / size, 1)
            if hz < 29:
                continue
            level = round(20 * np.log10(mag[k]))

            # Predict a continuing chirp before matching the strongest partial.
            def distance(track, hz=hz, level=level):
                series = track[1]
                freq, db = series[-1]
                slope = freq - series[-2][0] if len(series) > 1 else 0
                return abs(hz - freq - 0.65 * slope) / (18 + 0.041 * hz) + 0.018 * abs(level - db)

            best = min(active, key=distance, default=None)
            if best is not None and distance(best) < 1:
                active.remove(best)
                best[1].append([hz, level])
                current.append(best)
            else:
                current.append([frame, [[hz, level]]])
        finished.extend(active)
        active = current
    return [t for t in finished + active if len(t[1]) >= 4 and max(p[1] for p in t[1]) >= -53]


def measure(x, rate, *, step_ms=10, window_ms=60, partials=15, noise_ms=8):
    """Estimate a sinusoidal model with a time-varying residual power spectrum."""
    x = x / np.max(abs(x))
    length = round(rate * window_ms / 2000) * 2
    tone = tracks(x, rate, step_ms, length, partials)
    # The long window resolves the rotating orders. A second shorter window
    # retains the shape of the attack in each noise band.
    hop = round(noise_ms * rate / 1000)
    n = 4 * hop
    win = np.hanning(n)
    spectrum = np.fft.rfft(frames(x, n, hop) * win)
    power = abs(spectrum) ** 2 / np.sum(win**2)
    freq = np.fft.rfftfreq(n, 1 / rate)
    # Approximate the footprint of each sinusoid under the short Hann window.
    for start, pairs in tone:
        time = (start + np.arange(len(pairs))) * step_ms
        pitch, level = np.array(pairs).T
        for i in range(
            int(np.ceil(time[0] / noise_ms)), min(len(power), int(time[-1] / noise_ms) + 1)
        ):
            hz = np.interp(i * noise_ms, time, pitch)
            amp = 10 ** (np.interp(i * noise_ms, time, level) / 20)
            k = hz * n / rate
            left = max(0, int(k) - 2)
            band = slice(left, int(k) + 4)
            offset = (freq[band] - hz) * n / rate
            power[i, band] -= amp**2 * n / 6 * np.exp(-1.35 * offset**2)
    bounds = np.unique(np.round(np.geomspace(1, len(freq) - 1, 62)).astype(int))
    residual = np.maximum(power[:, 1:], 0)
    energies = np.add.reduceat(residual, bounds[:-1] - 1, axis=1) / np.diff(bounds)
    levels = np.rint(10 * np.log10(np.maximum(energies, 1e-10))).astype(int)
    # Sub-frame impulse detail for scrape chatter, combustion and sharp onsets.
    short = int(rate * 0.002)
    env = np.sqrt(np.mean(frames(x, 2 * short, short) ** 2, axis=1))
    return {
        "step_ms": step_ms,
        "tracks": tone,
        "noise_ms": noise_ms,
        "bands": np.round((freq[bounds[:-1]] + freq[bounds[1:] - 1]) / 2).astype(int).tolist(),
        "noise_db": levels.tolist(),
        "envelope_db": np.rint(20 * np.log10(env + 1e-5)).astype(int).tolist(),
        "seconds": len(x) / rate,
    }
