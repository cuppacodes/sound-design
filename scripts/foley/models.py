"""Source models. All controls run against the same sample clock."""

import math

import numpy as np
from scipy import signal

from .dsp import check
from .expressive import discharge, drag_joint, hardware, mallard
from .organic import bearing, cylinder_bank, field_report, waterfowl
from .physical import blast, combustion, horn, pivot, reed


def texture(c, **settings):
    from .texture import texture as synthesize

    return synthesize(c, **settings)


def tone(c, hz, partials=(1,), vibrato_hz=0, vibrato_cents=0, fm_hz=0, fm_depth=0):
    """Additive partials with vibrato in cents and linear FM in Hz."""
    f = c.curve(hz, 1, 0.44 * c.rate, "hz")
    vib = check(vibrato_cents, 0, 1200, "vibrato_cents")
    f *= 2 ** (np.sin(c.phase(check(vibrato_hz, 0, 80, "vibrato_hz"))) * vib / 1200)
    f += c.curve(fm_depth, 0, 8000, "fm_depth") * np.sin(c.phase(check(fm_hz, 0, 8000, "fm_hz")))
    if f.min() <= 0 or f.max() >= 0.45 * c.rate or not 1 <= len(partials) <= 48:
        raise ValueError("check modulated frequency and supply 1 to 48 partials")
    p = c.phase(f)
    # Fade partials as they approach Nyquist, avoiding an abrupt harmonic cutoff.
    y = np.zeros(c.n)
    for k, gain in enumerate(partials, 1):
        window = np.clip((0.47 - k * f / c.rate) / 0.04, 0, 1)
        y += check(gain, -8, 8, "partial") * window * np.sin(k * p)
    return y


def noise(c, low=70, high=12000, gust_hz=0, depth=0.7):
    """Filtered noise with irregular gust modulation."""
    x = c.noise(low, high)
    if check(gust_hz, 0, 500, "gust_hz"):
        x *= 1 + check(depth, 0, 1, "depth") * c.drift(gust_hz)
    return x


def impact(c, modes, hardness=0.8, hits=None):
    """Irregular short impacts exciting a body with independent decay times."""
    hard = check(hardness, 0, 1, "hardness")
    hits = [[0.01, 1]] if hits is None else hits
    if not 1 <= len(hits) <= 512:
        raise ValueError("supply 1 to 512 [time, strength] hits")
    force = np.zeros(c.n)
    for at, level in hits:
        i = round(check(at, 0, 1, "hit time") * (c.n - 1))
        n = min(c.n - i, int((0.00013 + 0.004 * (1 - hard) ** 2) * c.rate))
        force[i : i + n] += (
            np.hanning(n) * check(level, 0, 4, "strength") * (1 + c.rng.normal(0, 0.35, n))
        )
    return c.modes(force, modes) + hard * force


def hinge(c, angle, wear=0.48, width=0.078, roughness=0.85, scale=1):
    """Angle determines the stiff spot. Speed controls slip rate and friction."""
    position = c.curve(angle, name="angle")
    speed = np.clip(abs(np.gradient(position)) * c.rate / 1.6, 0, 1)
    w = check(width, 0.01, 0.5, "width")
    stress = np.exp(-0.5 * ((position - check(wear, 0, 1, "wear")) / w) ** 2)
    s = check(scale, 0.4, 2.5, "scale")
    rough = check(roughness, 0, 1, "roughness")
    active = speed > 0.003
    rate = (8 + 42 * speed + 285 * stress) * (1 + 0.077 * c.drift(21))
    hits = c.pulses(rate, rough * (0.62 - 0.606 * stress), active)
    slip = 0.36 + 0.64 * stress + 0.19 * c.drift(11)
    hits *= slip * (0.4 + 0.6 * speed) * (1 + 0.54 * c.drift(23))
    pin = c.modes(
        hits,
        [
            (692 * s, 0.048, 0.53),
            (1375 * s, 0.039, 0.71),
            (2080 * s, 0.028, 0.29),
            (3277 * s, 0.018, 0.14),
            (4280 * s, 0.012, 0.08),
        ],
    )
    body = c.modes(hits, [(221 * s, 0.115, 0.41), (479 * s, 0.083, 0.32), (957 * s, 0.035, 0.16)])
    rub = c.noise(160, 3700) * np.sqrt(speed) * (0.15 + 0.23 * stress) * (1 + 0.55 * c.drift(37))
    return pin + body + rub


def engine(c, rpm, load, cylinders=8, growl=0.5, exhaust=1):
    """Four-stroke cycle with uneven pulse strengths, engine orders and airflow."""
    if type(cylinders) is not int or not 1 <= cylinders <= 16:
        raise ValueError("cylinders must be an integer from 1 to 16")
    speed = c.curve(rpm, 180, 21000, "rpm")
    power = c.curve(load, name="load")
    rough = check(growl, 0, 1, "growl")
    size = check(exhaust, 0.5, 3, "exhaust")
    shaft = speed / 60 * (1 + (0.007 + 0.028 * rough) * c.drift(13) + 0.004 * c.drift(64))
    cycle = np.cumsum(shaft) / (2 * c.rate)
    phase = cycle * cylinders
    index = np.floor(phase).astype(int)
    # A finite-width exhaust pressure pulse, integrated over a continuous cycle.
    strength = c.rng.uniform(1 - 0.55 * rough, 1 + 0.55 * rough, cylinders)[index % cylinders]
    if cylinders == 8:
        # Each bank of a cross-plane V8 has unequal firing intervals. Simulate
        # one tailpipe with a quieter contribution from the opposite bank.
        strength *= np.array([1, 0.32, 0.32, 1, 0.32, 1, 1, 0.32])[index % 8]
    strength *= 1 + (0.08 + 0.25 * rough) * c.drift(92)
    pulse = np.exp(-(((phase - index - 0.22) / (0.065 + 0.03 * power)) ** 2)) * strength
    pipe = c.band(pulse, 44, 1700 * size)
    reflected = np.zeros(c.n)
    for ms, level in [(3.1, 0.64), (6.6, -0.41), (11.4, 0.28)]:
        k = round(0.001 * ms * c.rate / size)
        reflected[k:] += level * pipe[:-k]
    order = np.sin(math.tau * phase) + 0.4 * np.sin(math.tau * cycle * 2)
    air = (0.32 + pulse) * (c.noise(65, 630) * 0.95 + c.noise(680, 6400) * 0.56)
    rumble = c.band(pipe + air * 0.3, 54 * size, 185 * size)
    exhaust_note = (
        pipe
        + reflected * 0.64
        + (0.095 - 0.06 * rough) * order
        + air * (0.29 + 1.25 * power)
        + rumble * rough * 1.7
    )
    return np.tanh((1.55 + power) * exhaust_note) * (0.19 + 0.81 * power)


def voice(c, pitch, formants, breath=0.15, rasp=0.12, vibrato=0, opening=None):
    """Voiced excitation and breath filtered through parallel formants."""
    f = c.curve(pitch, 35, 1600, "pitch")
    air = check(breath, 0, 1, "breath")
    grit = check(rasp, 0, 1, "rasp")
    f *= (
        1
        + 0.011 * c.drift(19)
        + 0.09 * grit * c.drift(139)
        + check(vibrato, 0, 0.15, "vibrato") * np.sin(c.phase(5.3))
    )
    p = c.phase(f)
    if opening is not None:
        return phonate(c, p, formants, air, grit, opening)
    source = np.exp((np.cos(p) - 1) * (4 + 24 * grit)) * (1 + 0.52 * grit * np.cos(0.5 * p))
    source *= 1 + 0.55 * grit * c.drift(96)
    source += air * c.noise(250, 8500)
    if not 1 <= len(formants) <= 12:
        raise ValueError("use 1 to 12 [center Hz, bandwidth Hz, gain] formants")
    voice = np.zeros(c.n)
    for center, width, gain in formants:
        check(center, 50, 14000, "formant")
        b, a = signal.iirpeak(center, center / check(width, 10, 3000, "width"), fs=c.rate)
        voice += check(gain, 0, 10, "formant gain") * signal.lfilter(b, a, source)
    return voice


def phonate(c, phase, formants, air, grit, opening):
    """Asymmetric glottal pulse with moving vocal-tract resonances and aspiration."""
    jaw = c.curve(opening, name="opening")
    u = (phase / (2 * np.pi)) % 1
    up = 0.49 + 0.038 * c.drift(9)
    down = 0.13 + 0.072 * (1 - jaw) + 0.011 * c.drift(16)
    flow = np.where(
        u < up,
        0.5 - 0.5 * np.cos(np.pi * u / up),
        np.cos(np.pi / 2 * np.minimum(1, (u - up) / down)),
    )
    # Radiation at the lips emphasizes changes in airflow.
    voiced = np.gradient(flow) * c.rate / 1200
    breath = c.noise(210, 8500) * (0.2 + 0.8 * flow) * air * (2.5 - 2 * jaw)
    src = voiced * (0.3 + 0.7 * jaw) * (1 + grit * c.drift(94)) + breath
    result = np.zeros(c.n)
    if not 1 <= len(formants) <= 12:
        raise ValueError("use 1 to 12 moving formants")
    for closed, opened, width, gain in formants:
        check(closed, 50, 14000, "closed Hz")
        check(opened, 50, 14000, "open Hz")
        hz = closed + (opened - closed) * jaw
        # Mix down to baseband before filtering so the resonator follows a
        # continuous pitch trajectory without resetting on a frame boundary.
        carrier = np.exp(1j * c.phase(hz))
        pole = np.exp(-np.pi * check(width, 10, 3000, "width") / c.rate)
        band = signal.lfilter([1 - pole], [1, -pole], src * carrier.conj())
        result += check(gain, 0, 10, "gain") * (band * carrier).real
    return result


def report(c, weight=1, space=0.52):
    """Single fast broadband transient, body and a short scatter of reflections."""
    s = check(space, 0, 1, "space")
    wt = check(weight, 0.3, 2, "weight")
    t = np.maximum(0, c.t - 0.015)
    onset = 1 - np.exp(-t / 0.00008)
    crack = 1.7 * c.noise(1400, 14900) * np.exp(-t / 0.006) + 1.1 * c.noise(220, 3200) * np.exp(
        -t / 0.019
    )
    body = (0.48 * c.noise(58, 340) + 0.2 * np.sin(math.tau * 97 * t)) * np.exp(-t / 0.033)
    direct = np.tanh(2.4 * (crack + wt * body) * onset)
    tail = c.noise(100, 2100) * np.exp(-t / (0.039 + 0.14 * s)) * onset * 0.68
    for delay, gain in [(0.031, 0.28), (0.074, 0.19), (0.119, 0.12), (0.173, 0.055)]:
        k = int(delay * c.rate * (0.55 + s))
        tail[k:] += gain * direct[:-k]
    return direct + s * tail


def rain(c, density=130, roof=0.3):
    """Diffuse water hiss with many independently timed drop resonances."""
    count = c.rng.poisson(check(density, 1, 800, "density") * c.n / c.rate)
    bed = c.noise(320, 12400) + 0.45 * c.noise(80, 650)
    drops = np.zeros(c.n)
    for i in c.rng.integers(0, c.n, count):
        t = c.t[: min(c.n - i, int(0.04 * c.rate))]
        freq = c.rng.uniform(900, 5900)
        ring = np.sin(math.tau * freq * t * (1 + 19 * t))
        drops[i : i + len(t)] += ring * np.exp(-t * c.rng.uniform(165, 650)) * c.rng.random() ** 3
    return (bed + (0.13 + check(roof, 0, 1, "roof")) * drops) * (1 + 0.16 * c.drift(1.7))


SOURCES = {
    f.__name__: f
    for f in (
        tone,
        noise,
        impact,
        hinge,
        engine,
        voice,
        report,
        rain,
        texture,
        combustion,
        reed,
        pivot,
        horn,
        blast,
        bearing,
        waterfowl,
        cylinder_bank,
        field_report,
        discharge,
        drag_joint,
        hardware,
        mallard,
    )
}
