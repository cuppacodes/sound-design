"""Layered V7 and V8 scenes. Timeline times are heard times."""

import hashlib
import json
import re
import zlib
from pathlib import Path

import numpy as np
from scipy import signal

from . import events8, paths8
from .ambience import GENERATORS
from .dsp import Clock, check, db, unit
from .field import validate_field
from .render import finish, write_wav
from .scene import RATE, read_source, validate
from .space import response, spatialize, travel_path
from .vocal import perform

PRESETS = Path(__file__).resolve().parents[2] / "scenes"
# First return (ms), approximate decay (s), diffuse send (dB), discrete
# returns (ms after the direct sound, gain dB, pan). Designed listening perspectives.
PLACES = {
    "open": (64, 0.72, -28, [(115, -26, -0.5)]),
    "forest": (38, 0.92, -25, [(54, -23, 0.54), (96, -26, -0.72), (131, -32, 0.33)]),
    "garage": (13, 1.16, -18, [(11, -11, -0.53), (28, -15, 0.48), (47, -18, -0.76)]),
    "blocks": (
        52,
        1.65,
        -22,
        [(82, -14, -0.67), (157, -17, 0.78), (319, -21, -0.4), (481, -27, 0.31)],
    ),
    "underpass": (19, 1.4, -19, [(14, -13, -0.76), (36, -16, 0.85), (91, -21, -0.34)]),
    "room": (8, 0.46, -20, [(5, -14, 0.61), (16, -17, -0.53)]),
    "tunnel": (32, 1.93, -17, [(33, -11, 0.67), (67, -16, -0.82), (172, -22, 0.46)]),
}


def slug(name):
    if not isinstance(name, str) or not re.fullmatch("[a-z][a-z0-9_]{0,31}", name):
        raise ValueError(f"invalid source or layer name: {name}")
    return name


def source_path(root, name, version=7):
    if version == 8 and slug(name).startswith("cc0_"):
        return Path(root) / "field" / (name + ".source.wav")
    return (
        Path(root)
        / ("neural" if slug(name).endswith("_v6") else "scenes")
        / (name + ".source.wav")
    )


def sources(p, root):
    takes = p.get("takes", {})
    if not isinstance(takes, dict) or len(takes) > 16:
        raise ValueError("use up to 16 source takes")
    if any(not isinstance(layer, dict) for layer in p["layers"].values()):
        raise ValueError("use named layer objects")
    used = {slug(layer["source"]) for layer in p["layers"].values()} - GENERATORS.keys()
    if p["version"] == 8:
        used -= events8.GENERATORS.keys()
    if used != takes.keys():
        raise ValueError("list every used dry take exactly once")
    for name, spec in takes.items():
        path = source_path(root, name, p["version"])
        if p["version"] == 8 and name.startswith("cc0_"):
            seconds = validate_field(name, spec)
        else:
            validate(spec)
            seconds = spec["seconds"]
        if (
            path.is_symlink()
            or path.parent.is_symlink()
            or path.stat().st_size != 44 + 2 * round(seconds * RATE)
        ):
            raise ValueError(f"expected plain source WAV: {path}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != spec.get("source_sha256"):
            raise ValueError(f"source mismatch: {path}")
        yield name, read_source(path, seconds)


def lowpass(x, hz, order=2):
    return signal.sosfilt(signal.butter(order, hz, fs=RATE, output="sos"), x)


def through_wall(x):
    # A resonant panel and a quieter, less filtered flanking path.
    cabinet = lowpass(x, 615, 3) + 0.36 * lowpass(x, 240)
    around = lowpass(x, 1810)
    cabinet[523:] += 0.155 * around[:-523]
    return cabinet * 0.37


def perspective(x, distance, wall):
    # Relative mix controls, deliberately gentler than free-field loss.
    x = lowpass(x, 17400 / (1 + distance / 58))
    if wall:
        x = through_wall(x)
    falloff = (1 + distance / 12) ** -0.56
    return x * falloff, x * falloff**0.48


def reflections(send, place, seed, version=7):
    delay, decay, level, taps = PLACES[place]
    rng = np.random.default_rng([seed, 747])
    out = np.zeros((len(send), 2))
    dull = lowpass(send, 2800)
    first = np.argmax(send != 0)
    for i in range(2):
        ir = response(RATE, decay, delay, rng)
        if version == 8:
            # A denser, wider return under the discrete paths. Keep the attack clear.
            diffuse = np.random.default_rng([seed, 819, i])
            t = np.arange(len(ir)) / RATE - delay * 0.001
            envelope = np.clip(t / 0.036, 0, 1) * np.exp(-5.3 * np.maximum(t, 0) / decay)
            scatter = diffuse.standard_normal(len(ir)) * envelope
            ir += 2.05 * scatter / np.linalg.norm(scatter)
        out[:, i] = db(level) * signal.oaconvolve(dull, ir)[: len(send)]
        for ms, gain, pan in taps:
            n = round(ms * RATE / 1000)
            out[n:, i] += db(gain) * np.sqrt(1 + (2 * i - 1) * pan) * dull[:-n]
    # FFT convolution can leak roundoff into digital silence.
    out[:first] = 0
    return out


def layer_audio(name, layer, dry, seed, total, overlap, envelopes, version=7):
    fields = dict(layer)
    source = slug(fields.pop("source"))
    at = round(RATE * check(fields.pop("at", 0), 0, total / RATE, "at"))
    n = round(RATE * check(fields.pop("duration", (total - at) / RATE), 0.05, 60, "duration"))
    if n + at > total or (overlap and (source not in ("rumble", "air") or at or n != total)):
        raise ValueError(
            "fit layers inside the timeline, use full-length rumble or air for loops"
        )
    rng = np.random.default_rng([seed, zlib.crc32(slug(name).encode())])
    c = Clock(RATE, n + overlap, rng)
    generators = GENERATORS if version == 7 else GENERATORS | events8.GENERATORS
    if source in generators:
        if source in events8.GENERATORS and n > RATE * (12 if source == "pack" else 24):
            raise ValueError("use up to 12 seconds per pack or 24 per new event")
        x = generators[source](c, **fields.pop("controls", {}))
    else:
        take = dry[source]
        trim = round(RATE * check(fields.pop("trim", 0), 0, len(take) / RATE, "trim"))
        speed = 2 ** (check(fields.pop("semitones", 0), -12, 12, "semitones") / 12)
        if trim + (n - 1) * speed > len(take) - 1 + 1e-6:
            raise ValueError(f"shorten {name} to fit the dry take")
        if speed > 1:
            take = lowpass(take, 20700 / speed, 6)
        x = np.interp(trim + np.arange(n) * speed, np.arange(len(take)), take)
        if "vocal" in fields:
            x = perform(c, x, fields.pop("vocal"))
    if not np.isfinite(x).all() or abs(x).max() < 1e-6:
        raise ValueError(f"silent or nonfinite layer: {name}")
    x = unit(x)
    flight = None
    screen = None
    if version == 8 and "passby" in fields:
        if (
            source not in generators
            or overlap
            or not isinstance(fields["passby"], dict)
            or {"pan", "distance_m", "travel", "wall", "barrier"} & fields.keys()
        ):
            raise ValueError("use passby alone on a stationary procedural emitter")
        flight = fields.pop("passby")
    if version == 8 and "barrier" in fields:
        screen = fields.pop("barrier")
        if not isinstance(screen, dict):
            raise ValueError("use a barrier object")
    if "travel" in fields:
        if source not in generators or overlap or "pan" in fields:
            raise ValueError("use travel only on stationary procedural sources, without pan")
        x, pan = travel_path(x, RATE, **fields.pop("travel"))
    else:
        pan = c.curve(fields.pop("pan", 0), -1, 1, "pan")
    x = c.band(x, fields.pop("low", 24), fields.pop("high", 18500))
    x *= db(check(fields.pop("gain_db", 0), -96, 12, "gain_db")) * c.curve(
        fields.pop("amp", 1), 0, 3, "amp"
    )
    wall = fields.pop("wall", False)
    if "follow" in fields:
        key = slug(fields.pop("follow"))
        if key not in envelopes:
            raise ValueError(f"{name} must follow an earlier layer, got {key}")
        x *= envelopes[key][at : at + len(x)]
    distance = check(fields.pop("distance_m", 1), 0, 900, "distance_m")
    send = db(check(fields.pop("send_db", 0), -60, 12, "send_db"))
    if not overlap:
        for edge, default, view in (("attack_ms", 3, x), ("release_ms", 90, x[::-1])):
            f = min(
                len(x), round(RATE / 1000 * check(fields.pop(edge, default), 0.1, 3000, edge))
            )
            view[:f] *= np.sin(np.linspace(0, np.pi / 2, f)) ** 2
    if fields or type(wall) is not bool:
        raise ValueError(
            f"unknown layer fields or invalid wall setting in {name}: {list(fields)}"
        )
    if flight is not None:
        direct, room, pan = paths8.passby(c, x, **flight)
    elif version == 8:
        direct, room = paths8.stationary(c, x, distance, wall, screen)
    else:
        direct, room = perspective(x, distance, wall)
    return at, spatialize(direct, RATE, seed, True, 0, pan=pan), room * send


def peak(x):
    # Include inter-sample peaks without a long, 4x stereo scratch buffer.
    result = float(abs(x).max())
    for y in np.atleast_2d(x.T):
        result = max(result, float(abs(signal.resample_poly(y, 4, 1)).max()))
    return result


def integrated(x):
    """Approximate BS.1770 K weighting and two-stage gate at 48 kHz."""
    power = np.zeros(len(x))
    for y in np.atleast_2d(x.T):
        shelf = signal.lfilter(
            [1.53512485958697, -2.69169618940638, 1.19839281085285],
            [1, -1.69065929318241, 0.73248077421585],
            y,
        )
        power += signal.lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], shelf) ** 2
    blocks = np.lib.stride_tricks.sliding_window_view(power, RATE * 4 // 10)[:: RATE // 10].mean(
        axis=1
    )
    audible = blocks[blocks > 10 ** ((-70 + 0.691) / 10)]
    if not len(audible):
        raise ValueError("no audible blocks for loudness matching")
    return -0.691 + 10 * np.log10(audible[audible > 0.1 * audible.mean()].mean())


def render(p, root, mono=None, stems=False):
    if (
        not isinstance(p, dict)
        or p.keys()
        - {
            "version",
            "seed",
            "seconds",
            "mono",
            "place",
            "loop",
            "master_db",
            "target_lufs",
            "takes",
            "layers",
        }
        or type(p.get("version")) is not int
        or p["version"] not in (7, 8)
    ):
        raise ValueError("expected a V7 or V8 recipe")
    if type(p.get("mono", False)) is not bool:
        raise ValueError("use a boolean for mono")
    if mono is None:
        mono = p.get("mono", False)
    total = round(RATE * check(p["seconds"], 0.5, 60, "seconds"))
    seed = p["seed"]
    if type(seed) is not int or not 0 <= seed < 2**32 or p["place"] not in PLACES:
        raise ValueError("choose a 32-bit unsigned seed and a known place")
    if (
        type(p.get("loop", False)) is not bool
        or not isinstance(p["layers"], dict)
        or not 1 <= len(p["layers"]) <= 64
    ):
        raise ValueError("use a boolean loop and 1 to 64 named layers")
    if stems and total * (len(p["layers"]) + 1) > RATE * 300:
        raise ValueError("render shorter or fewer layers when saving stems")
    overlap = min(RATE * 2, total // 2) if p.get("loop") else 0
    dry = dict(sources(p, root))
    mix = np.zeros((total + overlap, 2))
    send = np.zeros(len(mix))
    parts = {}
    drivers = {slug(layer["follow"]) for layer in p["layers"].values() if "follow" in layer}
    if len(drivers) * total > RATE * 300:
        raise ValueError("reduce the number of envelope drivers or shorten the scene")
    envelopes = {}

    def add(name, offset, audio):
        stop = offset + len(audio)
        mix[offset:stop] += audio
        if stems:
            parts[name] = np.zeros_like(mix)
            parts[name][offset:stop] = audio

    for name, layer in p["layers"].items():
        if name == "room_return":
            raise ValueError("room_return is reserved for the shared reflections")
        at, direct, wet = layer_audio(
            name, layer, dry, seed, total, overlap, envelopes, p["version"]
        )
        if name in drivers:
            # Causal energy follower. Modulate only the added component.
            power = np.zeros(len(mix))
            power[at : at + len(direct)] = np.mean(direct**2, axis=1)
            a = np.exp(-1 / (RATE * 0.032))
            envelopes[name] = unit(np.sqrt(signal.lfilter([1 - a], [1, -a], power)))
        add(name, at, direct)
        send[at : at + len(wet)] += wet
    add("room_return", 0, reflections(send, p["place"], seed, p["version"]))

    def edit(x):
        return finish(x.mean(axis=1) if mono else x, overlap, RATE, 12)

    mix = edit(mix)
    level = peak(mix)
    if not np.isfinite(level) or level < 1e-7:
        raise ValueError("silent scene")
    if "target_lufs" in p:
        if "master_db" in p:
            raise ValueError("choose target_lufs or master_db")
        gain = check(p["target_lufs"], -50, -9, "target_lufs") - integrated(mix)
    else:
        gain = check(p.get("master_db", 0), -60, 48, "master_db")
    scale = min(db(gain), db(-1.5) / level)
    if np.max(abs(mix)) * scale * 32767 <= 0.5:
        raise ValueError("silent after PCM16 conversion, increase the gain")
    for name, audio in parts.items():
        parts[name] = edit(audio) * scale
        if abs(parts[name]).max() >= 1:
            raise ValueError("stem overload, reduce master_db")
    return mix * scale, parts


def export(args):
    recipe = (
        Path(args.recipe)
        if args.recipe.endswith(".json")
        else PRESETS / (slug(args.recipe) + ".json")
    )
    p = json.loads(recipe.read_text(encoding="utf-8-sig"))
    if not isinstance(p, dict):
        raise TypeError("expected an object for the scene")
    if args.target_lufs is not None:
        p.pop("master_db", None)
        p["target_lufs"] = args.target_lufs
    if args.seed is not None:
        p["seed"] = args.seed
    out = args.output
    if out.suffix.lower() != ".wav":
        raise ValueError("choose a new WAV path")
    meta = out.with_suffix(".json")
    stem_dir = out.with_suffix(".stems")
    for path in [out, meta] + ([stem_dir] if args.stems else []):
        if path.exists() or path.is_symlink():
            raise FileExistsError(path)
    if args.mono:
        p["mono"] = True
    mix, parts = render(p, args.library, stems=args.stems)
    encoded = json.dumps(p, indent=2, allow_nan=False) + chr(10)
    created = []
    made_dir = False
    try:
        write_wav(out, RATE, mix)
        created.append(out)
        with meta.open("x", encoding="utf-8") as file:
            created.append(meta)
            file.write(encoded)
        if parts:
            stem_dir.mkdir()
            made_dir = True
        for name, x in parts.items():
            path = stem_dir / (name + ".wav")
            write_wav(path, RATE, x)
            created.append(path)
    except Exception:
        for path in created:
            path.unlink(missing_ok=True)
        if made_dir:
            stem_dir.rmdir()
        raise
    print(f"{out}: {len(mix)} frames at {RATE} Hz, {len(parts)} stems")
