"""Patch validation, layering, seam editing and little-endian PCM export."""

import re
import wave
import zlib
from pathlib import Path

import numpy as np

from .dsp import Clock, check, db
from .models import SOURCES
from .space import spatialize, travel_path


def layer_audio(layer, name, n, rate, seed):
    if not isinstance(layer, dict):
        raise TypeError(f"{name} must be an object")
    settings = layer.copy()
    source = settings.pop("source", None)
    if source not in SOURCES:
        raise ValueError(f"unknown source {source}, choose from {', '.join(SOURCES)}")
    gain = check(settings.pop("gain_db", 0), -96, 12, "gain_db")
    amp = settings.pop("amp", 1)
    tremolo = check(settings.pop("am_hz", 0), 0, 1000, "am_hz")
    depth = check(settings.pop("am_depth", 0.5), 0, 1, "am_depth")
    low = settings.pop("low", 18)
    high = settings.pop("high", 18000)
    if source == "noise":
        settings.update(low=low, high=high)
        low, high = 18, 18000
    start = check(settings.pop("start", 0), 0, 1, "start")
    end = check(settings.pop("end", 1), 0, 1, "end")
    i, j = round(start * n), round(end * n)
    if j - i < rate * 0.005:
        raise ValueError("each layer must span at least 5 ms")
    # Keep a layer's random sequence stable when other layers are added or moved.
    rng = np.random.default_rng([seed, zlib.crc32(name.encode())])
    c = Clock(rate, j - i, rng)
    character = settings.pop("character", None)
    raw = SOURCES[source](c, **settings)
    if character is not None:
        from .texture import combine

        if not isinstance(character, dict):
            raise ValueError("character must be an object")
        raw = combine(c, raw, source, settings, **character)
    if not np.isfinite(raw).all():
        raise ValueError("source returned non-finite samples")
    env = c.curve(amp, 0, 4, "amp")
    if tremolo:
        env *= 1 - depth * (0.5 - 0.5 * np.cos(c.phase(tremolo)))
    y = c.band(raw * env, low, high)
    fade = min(round(0.003 * rate), len(y) // 2)
    if i:
        y[:fade] *= np.linspace(0, 1, fade)
    if j < n:
        y[-fade:] *= np.linspace(1, 0, fade)
    return np.pad(y * db(gain) / max(np.abs(raw).max(), 1.0e-12), (i, n - j))


def finish(x, overlap, rate, fade_ms):
    if overlap:
        # The last sample precedes x[overlap] in the original. The start of
        # the file continues there. Crossfade once, away from the wrap point.
        dst = x[overlap:].copy()
        a = np.linspace(0, np.pi / 2, overlap)
        if x.ndim == 2:
            a = a[:, None]
        dst[-overlap:] = x[-overlap:] * np.cos(a) + x[:overlap] * np.sin(a)
        return dst
    length = min(len(x) // 2, max(2, round(rate * fade_ms / 1000)))
    ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, length))
    if x.ndim == 2:
        ramp = ramp[:, None]
    x[:length] *= ramp
    x[-length:] *= ramp[::-1]
    return x


def render(patch, stems=False):
    """Return sample rate, mono or stereo mix and optionally gain-matched layers."""
    if not isinstance(patch, dict):
        raise TypeError("a patch must be a JSON object")
    extra = patch.keys() - {
        "scratch",
        "duration",
        "rate",
        "seed",
        "peak_db",
        "loop",
        "layers",
        "fade_ms",
        "stereo",
        "space",
    }
    if extra:
        raise ValueError("unknown patch keys: " + ", ".join(sorted(extra)))
    rate = patch.get("rate", 48000)
    seed = patch.get("seed", 1)
    if type(rate) is not int or rate not in (44100, 48000):
        raise ValueError("rate must be 44100 or 48000")
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("seed must be an unsigned 32-bit integer")
    frames = round(rate * check(patch.get("duration"), 0.05, 60, "duration"))
    peak = db(check(patch.get("peak_db", -4), -60, -0.5, "peak_db"))
    fade = check(patch.get("fade_ms", 6), 0.1, 1000, "fade_ms")
    layers = patch.get("layers")
    if not isinstance(layers, dict) or not 1 <= len(layers) <= 32:
        raise ValueError("layers must contain 1 to 32 named sources")
    if type(patch.get("scratch", False)) is not bool:
        raise ValueError("scratch must be boolean")
    if patch.get("scratch"):
        for layer in layers.values():
            if isinstance(layer, dict) and (
                layer.get("source") == "texture" or "character" in layer or "profile" in layer
            ):
                raise ValueError("scratch mode forbids reference profiles and textures")
    if type(patch.get("loop", False)) is not bool:
        raise ValueError("loop must be true or false")
    overlap = min(frames // 4, rate // 2) if patch.get("loop") else 0
    stereo = patch.get("stereo", False)
    space = patch.get("space", {})
    if type(stereo) is not bool or not isinstance(space, dict):
        raise ValueError("stereo must be boolean and space an object")
    bus = np.zeros((frames, 2) if stereo else frames)
    parts = {}
    for name, layer in layers.items():
        if not re.fullmatch("[a-z][a-z0-9_]{0,39}", name):
            raise ValueError(
                "layer names need lowercase letters, digits or underscores, letter first"
            )
        try:
            placement = space
            if isinstance(layer, dict) and "pan" in layer:
                layer = layer.copy()
                placement = dict(space, pan=layer.pop("pan"))
            travel = None
            if isinstance(layer, dict) and "travel" in layer:
                layer = layer.copy()
                travel = layer.pop("travel")
                if (
                    not isinstance(travel, dict)
                    or "pan" in placement
                    or layer.get("speed", 0)
                    or overlap
                ):
                    raise ValueError(
                        "travel needs a one-shot, an object and no pan or source speed"
                    )
            raw = layer_audio(layer, name, frames + overlap, rate, seed)
            if travel is not None:
                raw, pan = travel_path(raw, rate, **travel)
                placement = dict(space, pan=pan)
            if stereo or placement:
                raw = spatialize(raw, rate, seed, stereo, overlap, **placement)
        except (ValueError, TypeError, OverflowError) as exc:
            raise ValueError(f"layer {name}: {exc}") from exc
        part = finish(raw, overlap, rate, fade)
        bus += part
        if stems:
            parts[name] = part
    level = np.max(abs(bus))
    if not np.isfinite(level) or level < 1e-10:
        raise ValueError("silent or invalid mix, check amplitude, motion and layer polarity")
    scale = peak / level
    for part in parts.values():
        part *= scale
        if np.max(abs(part)) > 1:
            raise ValueError("layer cancellation would clip a stem, lower peak_db")
    return rate, bus * scale, parts


def write_wav(path, rate, y):
    """Canonical PCM16 fmt/data layout. Use mono for the FiveM builder."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = path.open("xb")
    try:
        with handle as f, wave.open(f, "wb") as w:
            w.setparams(
                (1 if y.ndim == 1 else y.shape[1], 2, rate, len(y), "NONE", "not compressed")
            )
            w.writeframes(np.rint(y * 32767).astype("<i2").tobytes())
    except Exception:
        path.unlink(missing_ok=True)
        raise
