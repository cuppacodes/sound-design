"""Scratch sources for changing contacts, breaths, engine cycles and outdoor arrivals."""

import numpy as np
from scipy import signal

from .dsp import check
from .physical import delay


def smooth(c, x, hz):
    return signal.sosfilt(signal.butter(2, hz, fs=c.rate, output="sos"), x)


def bearing(c, motion, bind=0.43, wear=0.7, pitch=910, grain=95):
    """One hinge. Slips follow distances along the pin, with a tighter patch near bind."""
    check(bind, 0, 1, "bind")
    check(wear, 0, 1, "wear")
    check(pitch, 240, 2400, "pitch")
    check(grain, 20, 800, "grain")
    angle = c.curve(motion)
    # A surface map is fixed in angle. A return stroke crosses the same landmarks.
    tight = np.exp(-0.5 * ((angle - bind) / 0.102) ** 2)
    burr = np.interp(angle, np.linspace(0, 1, 77), c.rng.uniform(0.25, 1, 77))
    drag = (0.17 + 0.83 * tight) * (0.19 + 0.81 * burr)
    step = np.diff(angle, prepend=angle[0])
    velocity = np.clip(smooth(c, abs(step) * c.rate, 39), 0, 3)
    # A change in track index releases stored strain. No clock ticks on a stop.
    marks = np.cumsum(c.rng.lognormal(0, 0.35, int(grain * 3))) / grain
    track = np.searchsorted(marks, angle)
    crossings = np.diff(track, prepend=track[0])
    force = np.sign(crossings) * drag * (0.5 + 0.7 * burr) * np.minimum(1, abs(step) * c.rate * 6)
    panel = c.modes(
        force,
        [
            [113, 0.112, 0.44],
            [208, 0.065, 0.63],
            [371, 0.059, 0.4],
            [491, 0.034, 0.26],
            [826, 0.021, 0.18],
        ],
    )
    pin = c.modes(
        force,
        [
            [pitch * 0.88, 0.041, 0.44],
            [pitch * 1.83, 0.025, 0.258],
            [pitch * 3.06, 0.021, 0.18],
            [5144, 0.009, 0.092],
        ],
    )
    # Squeal takes time to establish. Rough impacts interrupt its regularity.
    catch = np.clip(smooth(c, abs(force) * c.rate, 58) * 0.006, 0, 0.7)
    moving = np.minimum(1, velocity * 6)
    grip = np.clip(smooth(c, (drag - 0.36) * 2.8 * moving, 46), 0, 1)
    frequency = pitch * (
        0.91 + 0.095 * tight + 0.082 * velocity + 0.034 * c.drift(22) + 0.04 * catch
    )
    phase = c.phase(frequency)
    ring = np.sin(phase) + 0.37 * np.sin(2 * phase + 0.3) + 0.24 * np.sin(3 * phase)
    scrape = (c.noise(175, 1600) + 0.49 * c.noise(1900, 6800)) * drag * np.sqrt(velocity)
    return 0.64 * panel + 0.48 * scrape + wear * (pin + 0.31 * ring * grip * (1 - catch))


def waterfowl(c, pressure, hz, gape, rasp=0.35):
    """One call. Independent breath and opening gestures reshape the noisy pulse train."""
    check(rasp, 0, 1, "rasp")
    air = c.curve(pressure)
    opening = c.curve(gape)
    f = c.curve(hz, 95, 750, "hz")
    jitter = c.drift(163)
    phase = c.phase(f * (1 + 0.024 * c.drift(37) + rasp * 0.15 * jitter))
    # Smooth pressure pulses with a stronger closing edge at the attack.
    valve = np.maximum(0, np.sin(phase) + 0.055 * np.sin(phase * 0.5 + 0.7)) ** (2.4 + 5 * air)
    source = np.diff(valve, prepend=0) * c.rate / 2000
    flutter = 1 + rasp * (c.drift(106) + 0.39 * np.sin(phase * 0.5))
    turbulence = c.noise(230, 6300) * (0.38 + valve)
    drive = air * (source * flutter + rasp * (2.15 * turbulence + 0.45 * c.noise(550, 3400)))
    # Broad overlapping resonances move the emphasis without resetting filters.
    closed = c.band(drive, 530, 880) + 0.86 * c.band(drive, 1220, 1520)
    open_bill = (
        c.band(drive, 915, 1360)
        + 0.81 * c.band(drive, 2010, 2680)
        + 0.32 * c.band(drive, 2950, 4300)
    )
    return (
        closed * (1 - 0.72 * opening) + open_bill * (0.15 + opening) + 0.28 * air**0.5 * turbulence
    )


def cylinder_bank(c, rpm, load, bike=False, road=0, pipe=1):
    """A four-stroke bank with per-cylinder timing, runner returns and valve noise."""
    if type(bike) is not bool:
        raise ValueError("bike must be boolean")
    check(pipe, 0.55, 1.8, "pipe")
    throttle = c.curve(load)
    turns_per_s = c.curve(rpm, 450, 16000, "rpm") / 60
    turns_per_s *= 1 + 0.008 * c.drift(11) + 0.004 * c.drift(41)
    turns = np.cumsum(turns_per_s) / c.rate
    order = [0, 0, 0, 0] if bike else [0, 1, 1, 0, 1, 0, 0, 1]
    count = len(order)
    when = np.arange(0, turns[-1], 2 / count)
    cyl = np.arange(len(when)) % count
    banks = np.take(order, cyl)
    event = np.interp(when, turns, c.t)
    gas = np.interp(event, c.t, throttle)
    event += c.rng.normal(size=len(event)) * (0.000048 if bike else 0.00016) * (1.12 - 0.76 * gas)
    # Valve discharge through unequal primaries. Keep both banks distinct.
    event += pipe * c.rng.uniform(0.0006, 0.00116 if bike else 0.0024, count)[cyl]
    strength = c.rng.uniform(0.76, 1.16, count)[cyl] * (
        1 + c.rng.normal(size=len(event)) * (0.176 - 0.114 * gas)
    )
    strength *= 0.32 + 0.68 * gas
    out = np.zeros(c.n)
    pulses = np.zeros(c.n)
    for bank in sorted(set(order)):
        p = np.zeros(c.n)
        samples = event[banks == bank] * c.rate
        i = np.floor(samples).astype(int)
        frac = samples - i
        for pos, weight in [(i, 1 - frac), (i + 1, frac)]:
            ok = (pos >= 0) & (pos < c.n)
            np.add.at(p, pos[ok], (weight * strength[banks == bank])[ok])
        pulses += p
        transit = (0.00212 if bike else 0.00496) * (1 + 0.084 * bank) * pipe
        # Each successive pipe return is darker and weaker.
        wave = p
        bounce = p
        for k in range(3):
            bounce = -0.59 * delay(c, smooth(c, bounce, 4100), transit)
            wave = wave + bounce
        scale = (2.18 if bike else 1) / pipe
        ringing = c.modes(
            wave,
            [
                [89 * scale, 0.049, 1],
                [147 * scale, 0.032, 0.88],
                [269 * scale, 0.018, 0.5],
                [461 * scale, 0.012, 0.33],
                [817 * scale, 0.009, 0.23],
                [1670 * scale, 0.004, 0.12],
            ],
        )
        out += ringing + 0.33 * c.band(ringing, 420, 5500)
    valve = signal.lfilter([1], [1, -np.exp(-1 / (0.0024 * c.rate))], pulses)
    air = valve * (1.14 * c.noise(180, 2300) + 0.55 * c.noise(1450, 8400))
    intake = c.modes(
        pulses, [[325, 0.023, 0.34], [607, 0.014, 0.19], [1320, 0.008, 0.15], [3410, 0.004, 0.094]]
    )
    block = c.modes(
        pulses, [[583, 0.026, 0.26], [1230, 0.012, 0.24], [2840, 0.01, 0.16], [4840, 0.006, 0.12]]
    )
    motor = np.tanh(0.76 * out + 0.56 * air) + 0.21 * block + 0.45 * throttle * intake
    # Extra discharge only on closed-throttle events with a recent lift.
    excess = np.maximum(0, smooth(c, throttle, 1.8) - throttle)
    pops = np.where(
        (pulses > 0.04)
        & (turns_per_s > 28)
        & (throttle < 0.2)
        & (c.rng.random(c.n) < 0.26 * excess),
        1.0,
        0.0,
    )
    motor += 0.42 * c.modes(pops, [[133, 0.145, 0.84], [335, 0.072, 0.46], [1950, 0.027, 0.29]])
    road_noise = c.curve(road) * (
        0.54 * c.noise(70, 380) + 0.32 * c.noise(550, 3400) + 0.12 * c.noise(3100, 8800)
    )
    return motor + road_noise


def field_report(c, scale=1, returns=0.6, path=28):
    """Single report with a ground bounce and three banks of diffuse returns."""
    check(scale, 0.55, 2, "scale")
    check(returns, 0, 1, "returns")
    check(path, 6, 130, "path")
    t = np.maximum(c.t - 0.004, 0) / scale
    x = t / 0.00085
    shock = (1 - x) * np.exp(-x)
    turbulence = (2.4 * c.noise(125, 1150) + 1.08 * c.noise(50, 193)) * np.exp(-t / 0.038)
    crack = (4 * c.noise(2900, 15100) + 2.8 * c.noise(750, 4200)) * np.exp(-t / 0.0054)
    dry = np.tanh(2.6 * shock + turbulence + crack) * (c.t >= 0.004)
    early = 0.45 * delay(c, smooth(c, dry, 5600), 0.0029)
    ir = np.zeros(c.n)
    for multiple, level in [(1, 0.38), (1.72, 0.23), (3.8, 0.11)]:
        dt = c.t - multiple * path / 343
        scatter = (
            c.rng.normal(size=c.n) * np.exp(-np.maximum(0, dt) / (0.082 * multiple)) * (dt >= 0)
        )
        # Keep the return energy independent of sample rate and clip length.
        ir += level * scatter / np.sqrt(0.041 * multiple * c.rate)
    tail = signal.oaconvolve(c.band(dry, 96, 2600), ir)[: c.n]
    return dry + returns * (early + tail)
