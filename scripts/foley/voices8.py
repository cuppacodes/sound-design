"""Wordless breathing and pulsed calls. All motions use the layer clock."""

import numpy as np

from .dsp import check, unit
from .expressive import moving_band


def _bubbles(c, flow):
    """Sparse secondary contacts, correlated with breath, never a continuous oscillator."""
    grains = np.zeros(c.n)
    for _ in range(c.rng.poisson(c.t[-1] * 38)):
        i = c.rng.integers(c.n)
        n = min(c.n - i, round(c.rate * c.rng.uniform(0.002, 0.018)))
        t = c.t[:n]
        f = c.rng.uniform(570, 3350)
        sweep = f * (t + c.rng.uniform(-12, 27) * t**2)
        grains[i : i + n] += np.sin(2 * np.pi * sweep) * np.hanning(n) * c.rng.random() ** 2
    return grains * flow


def respiration(c, pressure, jaw, pitch=130, voicing=0, strain=0.25, size=1, wet=0, tongue=0.4):
    """Signed pressure, moving formants, variable roughness and partial closure.

    Exhalation is positive. Intake shifts the airway and cuts phonation.
    Pitch, jaw, tongue and tissue instability share time but move independently.
    """
    check(size, 0.62, 2.4, "size")
    check(wet, 0, 1, "wet")
    pressure = c.curve(pressure, -1, 1, "pressure")
    mouth = c.curve(jaw, name="jaw")
    grit = c.curve(strain, name="strain")
    vowel = c.curve(tongue, name="tongue")
    intake = np.clip(-8 * pressure, 0, 1)
    flow = abs(pressure) * (1 + 0.095 * c.drift(9) + 0.06 * c.drift(41))
    voice = c.curve(voicing, name="voicing") * np.clip(pressure * 9, 0, 1)

    # Cycle jitter, partial period doubling and turbulent closures.
    hz = c.curve(pitch, 35, 1250, "pitch")
    hz *= 1 + 0.026 * c.drift(11) + grit**2 * (0.25 * c.drift(119) + 0.16 * c.drift(314))
    phase = c.phase(hz) / (2 * np.pi)
    u = phase % 1
    rise = 0.47 - 0.11 * grit
    fall = np.maximum(6 * hz / c.rate, 0.35 - 0.21 * grit)
    fold = 0.5 - 0.5 * np.cos(np.pi * np.minimum(1, u / rise))
    fold *= 0.5 + 0.5 * np.cos(np.pi * np.clip((u - rise) / fall, 0, 1))
    alternate = np.cos(np.pi * phase) * (0.58 + 0.37 * c.drift(7))
    pulse = np.gradient(fold) * c.rate / hz
    pulse *= 1 + grit * (alternate + 0.5 * c.drift(91))
    # Local, uneven constrictions. Pressure can continue across a voiced break.
    tremor = c.phase(68 + 36 * c.drift(9))
    rough = 1 + grit * (0.24 * np.cos(tremor) + 0.41 * c.drift(75))
    turbulence = c.band(c.rng.standard_normal(c.n), 115, 10700)
    turbulence *= (1.1 + 0.8 * intake + 2.9 * grit**2) * (1 - 0.59 * voice)
    drive = flow * rough * (0.29 * pulse * voice + turbulence * (1 + 1.8 * voice * fold))
    throat = (265 + 565 * mouth + 90 * intake) / size
    oral = (710 + 945 * vowel + 230 * mouth + 335 * intake) / size
    result = 0.038 * drive
    for freq, width, gain in (
        (throat, 103, 1.55),
        (oral, 153, 0.92),
        ((2070 + 490 * vowel + 270 * mouth) / size, 245, 0.61),
        ((3310 + 600 * mouth) / size, 395, 0.36),
    ):
        result += gain * moving_band(c, drive, freq, width * (1 + 0.3 / size))
    # Low, mouth-closed murmur and brighter edge of inhalation.
    nasal = moving_band(c, drive, 265 / size, 91)
    result = result * (0.22 + 0.78 * mouth) + (1 - mouth) ** 2 * nasal
    result += c.noise(2650, 9800) * flow * mouth * (0.04 + 0.20 * intake)
    if wet:
        result += wet * _bubbles(c, flow) * 0.45
    return np.tanh(1.38 * result)


def murmur(c, phrases, pitch=130, size=1, pace=5.1):
    """Unscripted alternating vowels, stops and turbulent consonant-like edges."""
    check(pitch, 82, 280, "pitch")
    check(pace, 2, 9, "pace")
    if not isinstance(phrases, list) or not 1 <= len(phrases) <= 24:
        raise ValueError("specify [start, end] in seconds for each phrase")
    # Accumulate articulation curves for the whole turn before filtering.
    times, air, jaw, tongue, note, voiced = [[0.0] for _ in range(6)]
    note[0] = pitch
    for start, stop in phrases:
        check(start, times[-1], c.t[-1], "phrase start")
        check(stop, start + 0.12, c.t[-1], "phrase end")
        count = max(1, round((stop - start) * pace))
        lengths = c.rng.uniform(0.52, 1.48, count)
        lengths *= (stop - start) / lengths.sum()
        offset = start
        if start > times[-1]:
            times.append(start)
            for row in (air, jaw, tongue, note, voiced):
                row.append(row[-1])
        for i, dt in enumerate(lengths):
            final = i == count - 1
            accent = c.rng.uniform(0.27, 0.98)
            f = pitch * c.rng.uniform(0.89, 1.18) * (1.17 - 0.26 * i / count)
            articulation = c.rng.uniform(0.17, 0.95)
            join = not final and c.rng.random() < 0.47
            times.extend(
                [
                    offset + dt * 0.1,
                    offset + dt * 0.27,
                    offset + dt * 0.65,
                    stop if final else offset + dt,
                ]
            )
            air.extend(
                [
                    0.23 if i else 0.07,
                    accent,
                    c.rng.uniform(0.43, 0.96) * accent,
                    accent * 0.54 if join else 0,
                ]
            )
            jaw.extend([0.25, articulation, articulation * 0.78, 0.37 if join else 0.04])
            tongue.extend([0.7, c.rng.uniform(0.1, 0.93), c.rng.uniform(0.1, 0.85), 0.61])
            note.extend([f * 0.95, f, f * (0.82 if final else 1.04), f * 0.89])
            voiced.extend([c.rng.uniform(0.01, 0.65), 0.95, 0.81, 0.85 if join else 0.16])
            offset += dt

    def knots(values):
        return [[float(t / c.t[-1]), float(v)] for t, v in zip(times, values)]

    y = respiration(
        c,
        knots(air),
        knots(jaw),
        knots(note),
        knots(voiced),
        strain=0.17,
        size=size,
        tongue=knots(tongue),
    )
    # Keep consonant texture legible when the panel removes the high frequencies.
    return 0.63 * y + 0.86 * c.band(y, 490, 5300)


def pack(c, count=7, agitation=0.45, size=1.28):
    """Independent breath clocks. One near voice can be staged separately."""
    if type(count) is not int or not 1 <= count <= 16:
        raise ValueError("use 1 to 16 callers")
    check(agitation, 0, 1, "agitation")
    check(size, 0.8, 1.9, "size")
    crowd = np.zeros(c.n)
    for _ in range(count):
        weight = c.rng.uniform(0.3, 1)
        scale = size * c.rng.uniform(0.82, 1.19)
        onset = c.rng.uniform(-0.2, min(0.15, c.t[-1] * 0.4))
        while onset < c.t[-1]:
            dur = c.rng.uniform(0.68, 2.25) * (1.15 - agitation * 0.48)
            n = round(dur * c.rate)
            sub = type(c)(c.rate, n, c.rng)
            root = c.rng.uniform(82, 210) / scale
            voice = respiration(
                sub,
                [[0, 0], [0.09, -0.3], [0.16, 0], [0.35, 0.93], [0.69, 0.6], [1, 0]],
                [[0, 0.2], [0.25, 0.36], [0.53, 0.82], [1, 0.13]],
                [[0, root], [0.37, root * c.rng.uniform(1.23, 2.6)], [1, root * 0.98]],
                voicing=0.9,
                strain=0.43 + agitation * 0.48,
                size=scale,
                tongue=c.rng.uniform(0.12, 0.73),
            )
            i = round(onset * c.rate)
            j = min(c.n, i + n)
            crowd[max(i, 0) : j] += weight * unit(voice)[max(0, -i) : j - i]
            onset += dur + c.rng.uniform(0.15, 2.6) * (1.1 - agitation * 0.86)
    return crowd
