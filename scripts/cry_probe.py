"""Measure prominent voice bursts in dry PCM. Keep doubtful pitch frames unlabelled."""

import argparse
import json
import wave
from pathlib import Path

try:
    import numpy as np
except ModuleNotFoundError as exc:
    if __name__ != "__main__" or exc.name != "numpy":
        raise
    raise SystemExit("Install numpy and praat-parselmouth to run the voice probe.") from None


def read_voice(path):
    with wave.open(str(path), "rb") as source:
        rate, frames = source.getframerate(), source.getnframes()
        if (
            source.getnchannels() != 1
            or source.getsampwidth() != 2
            or not 8000 <= rate <= 96000
            or not 0.1 <= frames / rate <= 30
        ):
            raise ValueError("use mono PCM16, 8-96 kHz, from 0.1 to 30 seconds")
        raw = source.readframes(frames)
        if len(raw) != frames * 2:
            raise ValueError("incomplete WAV")
    x = np.frombuffer(raw, "<i2").astype(float) / 32768
    return x - x.mean(), rate


def bursts(x, rate, threshold_db):
    """10 ms RMS blocks, gaps up to 60 ms bridged, spans under 60 ms omitted."""
    edges = np.rint(np.arange(int(np.ceil(len(x) * 100 / rate))) * rate / 100).astype(int)
    edges = edges[edges < len(x)]
    energy = np.add.reduceat(x * x, edges) / np.diff(np.append(edges, len(x)))
    if energy.max() <= 1e-10:
        return []
    active = np.flatnonzero(energy >= energy.max() * 10 ** (threshold_db / 10))
    groups = np.split(active, np.flatnonzero(np.diff(active) > 7) + 1)
    spans = []
    for group in groups:
        start = edges[group[0]]
        end = edges[group[-1] + 1] if group[-1] + 1 < len(edges) else len(x)
        if end - start >= round(rate * 0.06):
            spans.append((start / rate, end / rate))
    return spans


def pitch_track(x, rate):
    """Optional Praat analysis. Do not bridge breaks or force octave corrections."""
    import parselmouth

    sound = parselmouth.Sound(x, sampling_frequency=rate)
    opts = {
        "time_step": 0.005,
        "pitch_floor": 90,
        "pitch_ceiling": 2400,
        "voicing_threshold": 0.5,
        "octave_jump_cost": 0.14,
    }
    ac, cc = sound.to_pitch_ac(**opts), sound.to_pitch_cc(**opts)
    t = ac.xs()
    idx = np.rint((t - cc.x1) / cc.dx).astype(int)
    keep = (idx >= 0) & (idx < cc.nx)
    a, b = ac.selected_array[keep], cc.selected_array[idx[keep]]
    f, g = a["frequency"], b["frequency"]
    ok = (
        (f > 0)
        & (g > 0)
        & (a["strength"] >= 0.6)
        & (b["strength"] >= 0.6)
        & (np.maximum(f, g) <= np.minimum(f, g) * 2 ** (0.7 / 12))
    )
    times = t[keep]
    return times, supported_pitch(x, rate, times, np.where(ok, f, np.nan))


def supported_pitch(x, rate, times, candidates):
    """Conservatively reject submultiples, even if a missing fundamental is possible."""
    ok = np.isfinite(candidates)
    half = round(0.015 * rate)
    window = np.hanning(2 * half)
    nfft = 1 << (round(0.1 * rate) - 1).bit_length()
    bin_width = rate / nfft
    for i in np.flatnonzero(ok):
        center = round(times[i] * rate)
        if center < half or center + half > len(x):
            ok[i] = False
            continue
        band = abs(np.fft.rfft(window * x[center - half : center + half], nfft))
        radius = max(18, 0.035 * candidates[i])
        lo = int(np.ceil((candidates[i] - radius) / bin_width))
        hi = int(np.floor((candidates[i] + radius) / bin_width)) + 1
        strongest = band.max()
        ok[i] = strongest > 0 and band[lo:hi].max() >= 0.1 * strongest
    return np.where(ok, candidates, np.nan)


def median(section):
    values = section[np.isfinite(section)]
    if len(values) < max(4, len(section) * 0.5):
        return None
    return round(float(np.median(values)))


def measure(path, threshold_db=-20):
    if not -40 <= threshold_db <= -6:
        raise ValueError("threshold must be between -40 and -6 dB")
    x, rate = read_voice(path)
    spans = bursts(x, rate, threshold_db)
    result = []
    if not spans:
        return result
    t, f = pitch_track(x, rate)
    for left, right in spans:
        region = f[(t >= left) & (t < right)]
        valid = region[np.isfinite(region)]
        share = len(valid) / max(1, len(region))

        result.append(
            {
                "start_s": round(float(left), 3),
                "end_s": round(float(right), 3),
                "span_s": round(float(right - left), 3),
                "supported_pct": round(100 * share),
                "median_hz": median(region),
                "thirds_hz": [median(part) for part in np.array_split(region, 3)],
            }
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path, nargs="+")
    parser.add_argument("--threshold-db", type=float, default=-20)
    args = parser.parse_args()
    try:
        for path in args.wav:
            data = measure(path, args.threshold_db)
            print(
                json.dumps({"file": path.name, "threshold_db": args.threshold_db, "bursts": data})
            )
    except ImportError:
        parser.error("pitch tracking requires the optional praat-parselmouth package")
    except (OSError, EOFError, ValueError, RuntimeError, wave.Error) as exc:
        parser.error(str(exc) or "invalid WAV")


if __name__ == "__main__":
    main()
