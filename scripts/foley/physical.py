"""Event-driven V3 sources. Inputs are controls, a clock and seeded randomness."""

import numpy as np
from scipy import signal

from .dsp import check


def delay(c, x, seconds):
    return np.interp(c.t - seconds, c.t, x, left=0, right=0)


def passby(c, x, speed, offset, closest):
    """Solve reception time as a function of emission time for a straight pass."""
    check(speed, -100, 100, "speed")
    check(offset, 1, 100, "offset")
    check(closest, 0, 1, "closest")
    d = np.hypot(offset, speed * (c.t - closest * c.t[-1]))
    near = offset / d
    x = near**0.8 * (near * x + (1 - near) * c.band(x, 35, 3200))
    arrival = c.t + (d - d[0]) / 343
    fade = np.clip((arrival[-1] - c.t) / 0.04, 0, 1)
    return np.interp(c.t, arrival, x, right=0) * fade


def combustion(c, rpm, load, bike=False, speed=0, offset=8, closest=0.5):
    """Four-stroke cycle with independent exhaust paths and throttle transients."""
    if type(bike) is not bool:
        raise ValueError("bike must be boolean")
    throttle = c.curve(load)
    rev = c.curve(rpm, 450, 16000, "rpm") / 60
    rev *= 1 + 0.012 * c.drift(9) + 0.004 * c.drift(37)
    turns = np.cumsum(rev) / c.rate
    # Uneven bank order on a cross-plane V8, short equal headers on an inline four.
    order = [0, 1, 0, 1] if bike else [0, 1, 1, 0, 1, 0, 0, 1]
    count = len(order)
    events = np.arange(0, turns[-1], 2 / count)
    index = np.arange(len(events)) % count
    banks = np.take(order, index)
    when = np.interp(events, turns, c.t)
    when += c.rng.normal(0, 0.000045 if bike else 0.00014, len(index))
    power = np.take(c.rng.uniform(0.8, 1.2, count), index) * c.rng.uniform(0.84, 1.16, len(index))
    out = np.zeros(c.n)
    for bank in (0, 1):
        fires = np.zeros(c.n)
        samples = (when[banks == bank] + bank * (0.00032 if bike else 0.00184)) * c.rate
        i = np.floor(samples).astype(int)
        frac = samples - i
        for pos, weight in [(i, 1 - frac), (i + 1, frac)]:
            ok = (pos >= 0) & (pos < c.n)
            np.add.at(fires, pos[ok], (weight * power[banks == bank])[ok])
        pipe = (0.00163 if bike else 0.0047) * (1 + 0.065 * bank)
        pulse = fires - 0.56 * delay(c, fires, pipe) + 0.27 * delay(c, fires, 2 * pipe)
        scale = 2.35 if bike else 1
        modes = [
            [94 * scale, 0.046, 1],
            [176 * scale, 0.024, 0.72],
            [322 * scale, 0.016, 0.43],
            [534 * scale, 0.012, 0.27],
            [1023 * scale, 0.006, 0.18],
            [1931 * scale, 0.003, 0.075],
        ]
        body = c.modes(pulse, modes)
        gas = signal.lfilter([1], [1, -np.exp(-1 / (0.002 * c.rate))], fires)
        out += body + gas * (c.noise(100, 3200) * 1.8 + c.noise(950, 7500) * 0.62)
    phase = 2 * np.pi * turns
    air = c.noise(90, 1150) + 0.29 * c.noise(1200, 6000)
    intake = air * (0.7 + 0.3 * np.sin(phase * count / 2))
    whine = np.sin(phase * (5 if bike else 2)) + 0.42 * np.sin(phase * (9 if bike else 6))
    engine = np.tanh(out * (0.44 + 0.64 * throttle)) + 0.092 * whine + 0.36 * intake
    engine *= 0.27 + 0.73 * throttle
    # Unburned charges light irregularly on a closed throttle.
    missed = (throttle < 0.13) & (rev > 30) & (c.rng.random(c.n) < 10 / c.rate)
    decay = signal.lfilter([1], [1, -np.exp(-1 / (0.019 * c.rate))], missed.astype(float))
    engine += decay * (0.38 * c.noise(90, 1450) + 0.16 * c.noise(800, 5200))
    road = (0.08 * c.noise(240, 3900) + 0.12 * c.noise(45, 235)) * (rev / rev.max())
    return passby(c, engine + road, speed, offset, closest)


def reed(c, hz=330, pressure=1, roughness=0.32):
    """One breath. Oscillation breaks up as the reed loses pressure."""
    check(roughness, 0, 1, "roughness")
    breath = c.curve(pressure)
    contour = c.curve(hz, 95, 850, "hz")
    wobble = c.drift(49)
    pitch = contour * (1 + 0.035 * wobble + 0.014 * c.drift(136))
    phase = c.phase(pitch)
    gate = breath * (1 + 0.12 * wobble)
    valve = np.tanh((np.sin(phase) + 0.12 * np.sin(0.5 * phase) + 0.39 - 0.21 * breath) * 3.1)
    rasp = c.noise(450, 4800)
    drive = valve * (1 + roughness * (1.8 * rasp + c.drift(94))) + 0.56 * rasp
    drive *= gate
    throat = c.band(drive, 480, 940)
    bill = c.band(drive, 1030, 1450) + 0.68 * c.band(drive, 1970, 2580)
    return throat * 0.64 + bill * (0.48 + breath) + 0.23 * c.band(drive, 3100, 5200)


def pivot(c, motion, wear=0.7):
    """Moving pin. Local rubbing speed drives slip rate and bearing instability."""
    check(wear, 0, 1, "wear")
    angle = c.curve(motion)
    speed = np.abs(np.gradient(angle)) * c.rate
    speed = signal.sosfilt(signal.butter(2, 18, fs=c.rate, output="sos"), speed)
    slide = np.clip(speed, 0, 2)
    grain = np.interp(angle, np.linspace(0, 1, 301), c.rng.random(301))
    pressure = np.interp(
        angle,
        [0, 0.08, 0.23, 0.36, 0.48, 0.54, 0.79, 0.92, 1],
        [0.3, 1, 0.65, 0.12, 0.87, 0.29, 1, 0.34, 0.05],
    )
    grip = (0.42 + grain) * pressure
    active = slide > 0.006
    hz = (14 + 69 * slide**0.64) * (1 + 0.25 * c.drift(16) + 0.09 * c.drift(52))
    slips = c.pulses(hz, 0.14 + 0.32 * grain, active) * grip
    wood = c.modes(
        slips,
        [
            [109, 0.115, 0.47],
            [204, 0.072, 0.46],
            [338, 0.038, 0.39],
            [670, 0.026, 0.29],
            [1520, 0.016, 0.17],
        ],
    )
    rub = c.noise(420, 4200) * slide
    pitch = (1110 + 143 * slide + 98 * pressure) * (1 + 0.009 * c.drift(70) + 0.004 * c.drift(253))
    phase = c.phase(pitch)
    squeal = np.sin(phase) + 0.35 * np.sin(2 * phase) + 0.19 * np.sin(3 * phase)
    lock = np.clip((grip - 0.38) * 3, 0, 1) * np.minimum(slide * 5, 1)
    iron = c.modes(slips, [[873, 0.052, 0.33], [1790, 0.024, 0.24], [3210, 0.019, 0.13]])
    return wood + 0.18 * rub + wear * (iron + lock**2 * (0.45 * squeal + 0.18 * rub))


def horn(c, period=3.4, base=575, span=870, speed=0, offset=9, closest=0.5, reflection=0.106):
    """Swept driver, horn coloration, a delayed building reflection."""
    check(period, 0.12, 12, "period")
    check(base, 220, 1100, "base")
    check(span, 60, 1300, "span")
    cycle = c.t / period
    sweep = 0.5 - 0.5 * np.cos(2 * np.pi * (cycle + 0.047 * np.sin(2 * np.pi * cycle)))
    phase = c.phase((base + span * sweep) * (1 + 0.0017 * c.drift(28)))
    wave = sum(
        np.sin(i * phase + 0.3 * i) * a
        for i, a in enumerate((0, 1, 0.43, 0.27, 0.12, 0.085, 0.044, 0.035))
    )
    direct = 0.64 * wave + 0.75 * c.band(wave, 950, 2700) + 0.025 * c.noise(1000, 7000)
    moving = passby(c, direct, speed, offset, closest)
    return moving + check(reflection, 0, 1, "reflection") * delay(c, moving, 0.074)


def blast(c, scale=1, reflections=0.55):
    """Asymmetric pressure front, turbulent expansion and scattered outdoor returns."""
    check(scale, 0.55, 2, "scale")
    check(reflections, 0, 1, "reflections")
    # Leave space for the layer's attack taper before the pressure front arrives.
    t = np.maximum(c.t - 0.004, 0) / scale
    x = t / 0.00142
    front = (1 - x) * np.exp(-x)
    crack = c.noise(1300, 14500) * np.exp(-t / 0.006)
    boom = c.noise(49, 245) * np.exp(-t / 0.064)
    debris = c.noise(190, 2700) * np.exp(-t / 0.029)
    dry = np.tanh(2.3 * front + 3.9 * crack + 1.34 * boom + 2.5 * debris) * (c.t >= 0.004)
    ir = np.zeros(c.n)
    for sec, level in [
        (0.008, 0.53),
        (0.031, -0.34),
        (0.069, 0.31),
        (0.117, 0.19),
        (0.204, 0.13),
        (0.377, 0.08),
        (0.54, 0.045),
    ]:
        arrivals = (c.rate * (sec + c.rng.exponential(0.004 + sec * 0.033, 25))).astype(int)
        np.add.at(ir, arrivals[arrivals < c.n], level * c.rng.normal(0, 0.23, 25)[arrivals < c.n])
    ir += (
        c.rng.normal(size=c.n)
        * 0.022
        * np.exp(-c.t / 0.236)
        * (c.t > 0.041)
        * np.sqrt(48000 / c.rate)
    )
    tail = signal.fftconvolve(c.band(dry, 71, 3700), ir)[: c.n]
    return dry + reflections * tail * 0.52
