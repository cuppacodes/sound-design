"""V6 finishing. The same 48 kHz mono source can be remixed without a GPU."""

import math
import re
import wave
from pathlib import Path

import numpy as np
from scipy import signal

from .dsp import Clock, check, db, unit
from .space import spatialize

RATE = 48000
MODEL = "OpenMOSS-Team/MOSS-SoundEffect-v2.0"
REVISION = "517659da401f2702565ddafda9379efc7ccfc6ab"
# (modal frequency, 60 dB decay time, relative strength). Artistic starting points.
BODIES = {
    "timber": [
        (108, 0.18, 1),
        (182, 0.125, 0.86),
        (348, 0.091, 0.66),
        (534, 0.077, 0.45),
        (901, 0.05, 0.22),
    ],
    "steel": [
        (416, 0.14, 0.56),
        (792, 0.18, 0.63),
        (1254, 0.104, 1),
        (2241, 0.095, 0.64),
        (3536, 0.074, 0.42),
    ],
    "shell": [
        (86, 0.091, 0.95),
        (147, 0.068, 1),
        (203, 0.048, 0.8),
        (337, 0.041, 0.54),
        (774, 0.022, 0.31),
    ],
}


def validate(p):
    required = {"model", "revision", "prompt", "seed", "seconds", "steps", "guidance"}
    optional = {
        "start",
        "end",
        "stereo",
        "peak_db",
        "highpass",
        "air",
        "material",
        "body_db",
        "paths",
        "pass_by",
        "fade_in_ms",
        "fade_ms",
        "source_sha256",
    }
    if not isinstance(p, dict) or not required <= p.keys() or p.keys() - required - optional:
        raise ValueError("invalid V6 fields")
    if p["model"] != MODEL or p["revision"] != REVISION:
        raise ValueError("unsupported model revision")
    if "source_sha256" in p and (
        not isinstance(p["source_sha256"], str)
        or not re.fullmatch("[a-f0-9]{64}", p["source_sha256"])
    ):
        raise ValueError("expected a SHA-256 digest")
    if not isinstance(p["prompt"], str) or not 1 <= len(p["prompt"].strip()) <= 1500:
        raise ValueError("expected a short text prompt")
    for key, lo, hi in [("seed", 0, 2**32 - 1), ("steps", 1, 200)]:
        if type(p[key]) is not int or not lo <= p[key] <= hi:
            raise ValueError(f"{key} must be an integer in [{lo}, {hi}]")
    check(p["guidance"], 1, 10, "guidance")
    seconds = check(p["seconds"], 0.5, 30, "seconds")
    if seconds != round(seconds, 1):
        raise ValueError("seconds must use tenths")
    start = check(p.get("start", 0), 0, seconds, "start")
    end = check(p.get("end", seconds), 0, seconds, "end")
    if end - start < 0.05:
        raise ValueError("keep at least 50 ms")
    if type(p.get("stereo", True)) is not bool:
        raise ValueError("stereo must be boolean")
    if p.get("material", "none") not in (*BODIES, "none"):
        raise ValueError("unknown resonant material")
    check(p.get("body_db", -24), -80, 0, "body_db")
    check(p.get("air", 0), 0, 1, "air")
    check(p.get("highpass", 25), 10, 800, "highpass")
    check(p.get("peak_db", -4), -60, -0.5, "peak_db")
    check(p.get("fade_in_ms", 1), 0.2, 1000, "fade_in_ms")
    check(p.get("fade_ms", 15), 0.2, 400, "fade_ms")
    if "pass_by" in p:
        motion = p["pass_by"]
        if not isinstance(motion, dict) or set(motion) != {
            "closest_s",
            "speed_mps",
            "offset_m",
            "width",
        }:
            raise ValueError("pass_by needs closest_s, speed_mps, offset_m and width")
        check(motion["closest_s"], 0, end - start, "closest point in trimmed audio")
        if not check(motion["speed_mps"], -120, 120, "pass speed"):
            raise ValueError("pass speed must be nonzero")
        check(motion["offset_m"], 0.5, 200, "roadside offset")
        check(motion["width"], 0, 1, "stereo width")
    paths = p.get("paths", [])
    if not isinstance(paths, list) or len(paths) > 12:
        raise ValueError("supply up to 12 echo paths")
    for path in paths:
        if not isinstance(path, list) or len(path) != 4:
            raise ValueError("expected four fields per echo path")
        length, level, hz, pan = path
        check(length, 0.2, 400, "additional path metres")
        check(level, -80, -3, "return gain")
        check(hz, 100, 18000, "cutoff")
        check(pan, -1, 1, "pan")


def read_source(path, seconds):
    with wave.open(str(Path(path)), "rb") as f:
        n = round(seconds * RATE)
        if f.getparams()[:4] != (1, 2, RATE, n):
            raise ValueError("expected the original mono PCM16 source at 48 kHz")
        raw = f.readframes(n)
    if len(raw) != 2 * n:
        raise ValueError("incomplete source")
    return np.frombuffer(raw, dtype="<i2").astype(float) / 32768


def body_response(force, material):
    """Bounded hardening spring plus decaying linear modes of the same body."""
    modes = BODIES[material]
    hz, decay, _ = modes[0]
    h = 2 * math.pi * hz / RATE
    damping = math.exp(-13.81551 / (RATE * decay))
    # Symplectic Euler. Spring stiffness grows smoothly and saturates.
    out = np.empty_like(force)
    v = q = 0.0
    for i, f in enumerate(force.tolist()):
        stiffness = 1 + 0.38 * q * q / (1 + q * q)
        v = damping * v + h * (f - stiffness * q)
        q += h * v
        out[i] = v
    c = Clock(RATE, len(force), np.random.default_rng(0))
    return 0.69 * unit(out) + 0.31 * unit(c.modes(force, modes[1:]))


def air_modulation(rng, count):
    """Keep the chaotic sequence reproducible on x86 and ARM."""
    chaos = np.empty(count)
    # NumPy uniform can fuse multiply-add on ARM. Even one bit changes the
    # logistic map after a few dozen steps. Round each operation in Python.
    y = 0.22 + (0.38 - 0.22) * rng.random()
    for i in range(len(chaos)):
        y = 3.92 * y * (1 - y)
        chaos[i] = y
    return chaos


def spray(c, x):
    """Motion in a noisy air jet follows the transient energy of the source."""
    flow = np.sqrt(np.maximum(0, signal.lfilter([0.005], [1, -0.995], x * x)))
    # Bound chaotic modulation to the noise amplitude, away from phase and feedback.
    chaos = air_modulation(c.rng, math.ceil(len(x) / 96))
    mod = np.interp(c.t, np.arange(len(chaos)) * 96 / RATE, chaos)
    return c.noise(1450, 12500) * flow * (0.35 + 0.65 * mod)


def finish_scene(p, source):
    validate(p)
    if source.shape != (round(RATE * p["seconds"]),) or not np.isfinite(source).all():
        raise ValueError("unexpected dry input")
    start = round(RATE * p.get("start", 0))
    end = round(RATE * p.get("end", p["seconds"]))
    x = source[start:end]
    c = Clock(RATE, len(x), np.random.default_rng(p["seed"]))
    x = signal.sosfilt(
        signal.butter(2, p.get("highpass", 25), btype="high", fs=RATE, output="sos"), x
    )
    if abs(x).max() < 1e-6:
        raise ValueError("silent selection")
    x = unit(x)
    body = p.get("material", "none")
    direct = x.copy()
    if body != "none":
        direct += db(p.get("body_db", -24)) * body_response(x, body)
    if p.get("air"):
        direct += p["air"] * spray(c, x)
    stereo = p.get("stereo", True)
    if stereo and "pass_by" in p:
        # A generated pass already has Doppler and distance cues. Pan the
        # direct arrival at constant power without shifting its pitch again.
        motion = p["pass_by"]
        along = (c.t - motion["closest_s"]) * motion["speed_mps"]
        pan = motion["width"] * along / np.hypot(along, motion["offset_m"])
        result = np.column_stack([direct * np.sqrt(1 - pan), direct * np.sqrt(1 + pan)])
    else:
        result = np.column_stack([direct, direct]) if stereo else direct.copy()
    for metres, level, cutoff, pan in p.get("paths", []):
        damped = signal.sosfilt(signal.butter(2, cutoff, fs=RATE, output="sos"), direct)
        reflected = np.interp(c.t - metres / 343, c.t, damped, left=0)
        result += db(level) * spatialize(reflected, RATE, p["seed"], stereo, 0, pan=pan)
    # Preserve the attack, including shots with only a few milliseconds of lead.
    tail = p.get("fade_ms", 15)
    for view, ms in [(result, p.get("fade_in_ms", min(1, tail))), (result[::-1], tail)]:
        n = min(len(view) // 2, round(RATE * ms / 1000))
        ramp = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
        view[:n] *= ramp[:, None] if stereo else ramp
    if not np.isfinite(result).all() or abs(result).max() < 1e-6:
        raise ValueError("invalid scene output")
    return unit(result) * db(p.get("peak_db", -4))
