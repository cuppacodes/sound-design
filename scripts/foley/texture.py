"""Seeded sinusoidal + stochastic synthesis from phase-free spectral profiles."""

import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d

from .dsp import check, unit

PROFILES = Path(__file__).resolve().parents[2] / "profiles"


@lru_cache(maxsize=12)
def load_profile(name):
    if not isinstance(name, str) or not re.fullmatch("[a-z][a-z0-9_]{0,39}", name):
        raise ValueError("use a bundled profile name")
    path = PROFILES / (name + ".json")
    if not path.is_file():
        path = PROFILES / "local" / (name + ".json")
    if not path.is_file():
        raise ValueError(f"unknown profile: {name}")
    return json.loads(path.read_text(encoding="utf-8"))


def partials(c, profile, position, ratio):
    """Integrate each frequency trajectory. A change in playback time does not retune it."""
    phase_time = position * (1000 / profile["step_ms"])
    forward = (np.diff(phase_time) >= 0).all()
    y = np.zeros(c.n)
    for start, pairs in profile["tracks"]:
        end = start + len(pairs) - 1
        if forward:
            spans = [np.searchsorted(phase_time, [start - 1, end + 1])]
        else:
            inside = (phase_time > start - 1) & (phase_time < end + 1)
            spans = np.flatnonzero(np.diff(inside.astype(np.int8), prepend=0, append=0)).reshape(
                -1, 2
            )
        freq, level = np.array(pairs).T
        grid = np.arange(start, end + 1)
        for i, j in spans:
            if j <= i:
                continue
            time = phase_time[i:j]
            hz = np.interp(time, grid, freq) * ratio[i:j]
            amp = np.interp(time, grid, 10 ** (level / 20))
            window = np.clip(np.minimum(time - start + 1, end + 1 - time), 0, 1)
            amp *= window * np.clip((0.47 * c.rate - hz) / (0.045 * c.rate), 0, 1)
            phase = np.cumsum(hz) * (2 * np.pi / c.rate) + c.rng.uniform(-np.pi, np.pi)
            y[i:j] += amp * np.sin(phase)
    return y


def residual(c, profile, position, ratio):
    """Excite independent overlapping frames from interpolated noise power densities."""
    hop = round(profile["noise_ms"] * 0.001 * c.rate)
    n = 4 * hop
    win = np.sqrt(np.hanning(n) * 0.5)
    freq = np.fft.rfftfreq(n, 1 / c.rate)
    band_db = np.array(profile["noise_db"])
    centers = profile["bands"]
    y = np.zeros(c.n + n + hop)
    for i in range(0, c.n + hop, hop):
        j = min(c.n - 1, i)
        frame = min(position[j] * 1000 / profile["noise_ms"], len(band_db) - 1)
        low = int(frame)
        blend = frame - low
        levels = (1 - blend) * band_db[low] + blend * band_db[min(low + 1, len(band_db) - 1)]
        amp = 10 ** (np.interp(freq / ratio[j], centers, levels, right=-100) / 20)
        white = c.rng.standard_normal(len(freq)) + 1j * c.rng.standard_normal(len(freq))
        white[0] = 0
        block = np.fft.irfft(white * amp, n) * np.sqrt(n * 0.5)
        y[i : i + n] += block * win
    return y[n // 2 : n // 2 + c.n]


def texture(c, profile, bend=0, motion=None, noise_db=0, drift=12, detail=0.65):
    """Bend in semitones, drift in cents, motion as normalized source time."""
    cursor = c.u if motion is None else c.curve(motion, name="motion")
    pitch = 2 ** (c.curve(bend, -12, 12, "bend") / 12)
    return synthesize(c, profile, cursor, pitch, noise_db, drift, detail)


def synthesize(c, profile, cursor, pitch, noise_db, drift, detail):
    data = load_profile(profile)
    position = cursor * data["seconds"]
    cents = check(drift, 0, 150, "drift")
    nudge = cents * (c.drift(3) + 0.28 * c.drift(19))
    ratio = pitch * 2 ** (nudge / 1200)
    y = partials(c, data, position, ratio)
    y += residual(c, data, position, ratio) * 10 ** (check(noise_db, -36, 18, "noise_db") / 20)
    # Match the fine attack and release while retaining beating between partials.
    times = np.arange(0, c.n, max(1, round(0.002 * c.rate)))
    power = np.add.reduceat(y * y, times) / np.diff(np.append(times, c.n))
    target = np.interp(
        position[times] * 500, np.arange(len(data["envelope_db"])), data["envelope_db"]
    )
    diff = target - 10 * np.log10(1e-10 + power)
    delta = gaussian_filter1d(np.clip(diff, -60, 18), 1)
    amount = check(detail, 0, 1, "detail")
    gain = np.interp(np.arange(c.n), times, 10 ** (amount * delta / 20))
    return y * gain


def combine(
    c,
    raw,
    source,
    settings,
    profile,
    mix=0.8,
    anchor=None,
    motion=None,
    bend=0,
    noise_db=0,
    drift=12,
    detail=0.68,
):
    """Keep control of the same gesture when a physical model has a measured component."""
    check(mix, 0, 1, "mix")
    if not mix:
        return raw
    ratio = 2 ** (c.curve(bend, -12, 12, "bend") / 12)
    cursor = c.u if motion is None else c.curve(motion, name="motion")
    envelope = 1.0
    if source == "hinge":
        if motion is not None:
            raise ValueError("use angle to drive a hinge")
        # A stopped door must not freeze a squeak. Follow the worn patch in
        # either direction and let its vibration decay as the pin comes to rest.
        angle = c.curve(settings["angle"])
        wear = np.clip(settings.get("wear", 0.48), 0.01, 0.99)
        cursor = np.interp(angle, [0, wear, 1], [0.012, 0.55, 0.88])
        speed = np.clip(abs(np.gradient(angle)) * c.rate, 0, 1)
        pole = np.exp(-1 / (0.009 * c.rate))
        envelope = signal.lfilter([1 - pole], [1, -pole], np.sqrt(speed))
        ratio *= settings.get("scale", 1)
    if source == "engine":
        envelope = (0.28 + 0.72 * c.curve(settings["load"])) ** 0.62
    if anchor is not None:
        key = {"engine": "rpm", "tone": "hz", "voice": "pitch"}.get(source)
        if key is None:
            raise ValueError("anchor needs an engine, tone or voice")
        target = c.curve(settings[key], 1, 24000)
        reference = c.curve(anchor, 1, 24000, "anchor")
        ratio *= np.clip(target / reference, 0.25, 4)
    detail_sound = synthesize(c, profile, cursor, ratio, noise_db, drift, detail)
    return (1 - mix) * unit(raw) + mix * unit(detail_sound) * envelope
