"""Scratch one-shots with distinct excitation, resonance and release stages."""

import numpy as np
from scipy import signal

from .dsp import check
from .physical import delay


def moving_band(c, x, center, width):
    """Shift a resonance continuously by demodulating into its rotating frame."""
    carrier = np.exp(1j * c.phase(center))
    radius = np.exp(-np.pi * width / c.rate)
    z = signal.lfilter([1 - radius], [1, -radius], x * carrier.conj())
    return 2 * (carrier * z).real


def mallard(c, pitch=200, rasp=0.42, size=1, effort=1, turn=0.4, closure=0.77):
    """One pressure gesture with a short opening transient and a noisy falling release."""
    check(pitch, 90, 430, "pitch")
    check(rasp, 0, 1, "rasp")
    check(size, 0.72, 1.35, "size")
    check(effort, 0.25, 1.2, "effort")
    check(turn, 0.25, 0.66, "turn")
    check(closure, 0.52, 0.9, "closure")
    air = c.curve(
        [
            [0, 0],
            [0.042, 0.17],
            [0.09, 0.58],
            [0.18, 0.98],
            [0.28, 1],
            [0.58, 0.85],
            [0.77, 0.67],
            [0.86, 0.43],
            [0.925, 0.11],
            [1, 0],
        ]
    )
    gape = c.curve(
        [[0, 0], [0.1, 0.12], [0.2, 0.89], [0.32, 1], [closure, 0.55], [0.925, 0.1], [1, 0.04]]
    )
    gape *= min(1, 0.34 + 0.66 * effort)
    pressure = air * effort * (1 + 0.11 * c.drift(42))
    contour = c.curve(
        [
            [0, 0.68],
            [0.065, 0.97],
            [0.16, 1.44],
            [turn, 1.12],
            [turn + 0.15, 0.79],
            [0.855, 0.58],
            [1, 0.56],
        ],
        0,
        2,
    )
    # Jitter in each cycle, alternating strength as the air supply falls.
    phase = c.phase(pitch * contour * (1 + 0.04 * c.drift(22) + 0.12 * rasp * c.drift(232)))
    phase += 0.15 * rasp * np.sin(phase * 0.49)
    valve = np.maximum(0, np.sin(phase) + 0.055 * np.sin(0.5 * phase)) ** (2 + 7 * pressure)
    airjet = c.noise(420, 8300)
    drive = np.diff(valve, prepend=0) * c.rate / 1700
    drive *= 1 + rasp * (c.drift(140) + 0.52 * np.sin(phase * 0.5))
    drive += rasp * airjet * (1.9 + 5 * valve)
    drive *= pressure**0.8
    chest = moving_band(c, drive, (480 + 265 * gape) / size, 122)
    beak = moving_band(c, drive, (785 + 230 * gape) / size, 190)
    edge = moving_band(c, drive, (1560 + 435 * gape) / size, 285)
    throat = (
        chest * 0.56
        + beak
        + edge * (0.75 + gape)
        + (0.22 + 0.51 * gape) * c.band(drive, 2600, 3510)
    )
    # A short constricted puff precedes the call. During closure the tone stalls.
    burst = c.curve(
        [
            [0, 0],
            [0.025, 0.24],
            [0.052, 1],
            [0.08, 0.38],
            [0.13, 0],
            [0.812, 0],
            [0.888, 0.26],
            [0.94, 0.075],
            [1, 0],
        ]
    )
    hiss = c.band(airjet, 950, 5200)
    release = c.curve(
        [
            [0, 0.08],
            [0.055, 0.46],
            [0.104, 0.87],
            [0.225, 1],
            [0.54, 0.9],
            [0.79, 0.71],
            [0.859, 0.56],
            [0.893, 0.32],
            [0.935, 0],
            [1, 0],
        ]
    )
    onset = c.curve([[0, 0], [0.072, 1], [0.143, 0.79], [0.32, 0.08], [0.7, 0], [1, 0]])
    low = moving_band(c, drive, (492 + 391 * gape) / size, 175)
    return (
        release * (throat + 1.19 * low * onset)
        + 0.54 * hiss * burst
        + 0.15 * airjet * air * (1 - gape)
    )


def drag_joint(c, motion, bind=0.51, roughness=0.46, tension=1):
    """Irregular slip trains entering and leaving a resonant patch on the pin."""
    check(bind, 0, 1, "bind")
    check(roughness, 0, 1, "roughness")
    check(tension, 0.52, 1.9, "tension")
    angle = c.curve(motion)
    shift = np.diff(angle, prepend=angle[0]) * c.rate
    speed = np.minimum(2.6, abs(shift))

    def smooth(x, hz):
        return signal.sosfilt(signal.butter(2, hz, fs=c.rate, output="sos"), x)

    v = np.clip(smooth(speed, 20), 0, 2.4)
    patch = np.exp(-0.5 * ((angle - bind) / 0.207) ** 2)
    burr = np.interp(angle, np.linspace(0, 1, 125), c.rng.uniform(0.25, 1, 125))
    weight = (0.095 + 0.905 * patch) * (0.28 + 0.72 * burr)
    # Stick for longer on coarse sections. The rate rises into a short sustained whine.
    lock = np.clip(smooth((weight - 0.29) * 2.5, 31), 0, 1)
    rate = (518 + 97 * v**0.6 + 59 * lock + 93 * np.sin(angle * 5.7)) * tension
    rate *= 1 + 0.022 * c.drift(24) + 0.012 * c.drift(87) + 0.04 * c.drift(7)
    jitter = np.clip(roughness * (1 - 0.985 * lock) + 0.007, 0, 0.8)
    force = c.pulses(rate, jitter, speed > 0.001)
    force *= weight * lock**1.5 * (0.25 + 0.8 * burr) * np.minimum(1, speed * 1.6) ** 0.72
    groan = (
        c.pulses(5 + 35 * v, 0.32 + 0.33 * (1 - burr), speed > 0.001)
        * (0.15 + 0.33 * (1 - patch) + 0.4 * burr)
        * burr**1.25
        * np.minimum(1, speed * 2) ** 0.78
    )
    # Short rubbing bursts are noisy even between audible clicks.
    swish = signal.lfilter([1], [1, -np.exp(-1 / (0.0012 * c.rate))], force)
    fine = c.noise(550, 8300) * swish
    box = c.modes(
        groan,
        [
            [97, 0.093, 0.3],
            [176, 0.066, 0.36],
            [268, 0.052, 0.44],
            [509, 0.058, 0.24],
            [587, 0.041, 0.19],
            [866, 0.038, 0.12],
        ],
    )
    metal = c.modes(
        force,
        [
            [743, 0.049, 0.4],
            [1242, 0.029, 0.22],
            [1621, 0.024, 0.18],
            [2267, 0.027, 0.12],
            [3370, 0.02, 0.1],
            [4222, 0.013, 0.043],
        ],
    )
    grain = weight * np.sqrt(v) * (c.noise(142, 1750) + 0.4 * c.noise(1300, 3850))
    return 0.29 * box + 0.44 * metal + 0.39 * fine + 0.25 * grain


def hardware(c, closing=False):
    """Brief spring/bolt impacts transmitted through a timber frame."""
    if type(closing) is not bool:
        raise ValueError("closing must be boolean")
    levels = (
        [(0.009, 0.98), (0.019, 0.37), (0.042, 0.19)]
        if closing
        else [(0.008, 0.33), (0.032, 0.21), (0.063, 0.84), (0.069, 0.46), (0.093, 0.18)]
    )
    clicks = np.zeros(c.n)
    hits = np.zeros(c.n)
    for at, amp in levels:
        start = round(c.rate * (at + c.rng.uniform(-0.001, 0.001)))
        if start >= c.n:
            continue
        length = min(int(0.009 * c.rate), c.n - start)
        t = c.t[:length]
        clicks[start : start + length] += amp * c.rng.standard_normal(length) * np.exp(-t * 630)
        hits[start] += amp
    bright = c.modes(
        clicks, [[1176, 0.025, 0.53], [2470, 0.011, 0.44], [4391, 0.009, 0.29], [6302, 0.006, 0.15]]
    )
    rattle = c.band(clicks, 1350, 9700)
    body = c.modes(
        hits,
        [
            [104, 0.166, 0.9],
            [192, 0.094, 0.72],
            [286, 0.084, 0.51],
            [477, 0.057, 0.39],
            [745, 0.044, 0.21],
            [1360, 0.023, 0.19],
        ],
    )
    # A stop sends a brief broadband shudder through the panel.
    contact = signal.lfilter([1], [1, -np.exp(-1 / (0.012 * c.rate))], hits)
    thud = contact * (1.55 * c.noise(65, 480) + 0.62 * c.noise(320, 2700))
    if closing:
        return 0.43 * body + 0.073 * bright + 0.36 * rattle + 1.86 * thud
    return 0.43 * body + 0.24 * bright + 0.69 * rattle + 0.63 * thud


def discharge(c, weight=1, echo=0.62, distance=1):
    """One sharp report with clustered early reflections and receding terrain echoes."""
    check(weight, 0.5, 1.8, "weight")
    check(echo, 0, 1.5, "echo")
    check(distance, 0.45, 1.6, "distance")
    t = np.maximum(0, c.t - 0.006)
    # The initial transient lasts fractions of a millisecond. Keep the low pressure
    # lobe separate from the rapidly decaying high-frequency turbulence.
    u = t / (0.00059 * weight)
    front = 1.94 * (1 - u) * np.exp(-u)
    snap = c.noise(2200, 16800) * np.exp(-t / 0.0054)
    rip = (0.83 * c.noise(530, 6000) + 0.48 * c.noise(1600, 9700)) * np.exp(-t / 0.016)
    body = (c.noise(70, 490) + 0.64 * c.noise(310, 1200)) * np.exp(-t / (0.044 * weight))
    pulse = np.sin(2 * np.pi * (79 * t + 1.6 * (1 - np.exp(-t / 0.017))) / weight) * np.exp(
        -t / (0.030 * weight)
    )
    blast = front + 4.4 * snap + 1.62 * rip + weight * (1.05 * body + 0.29 * pulse)
    dry = (0.86 * np.tanh(1.63 * blast) + 0.14 * blast) * (c.t >= 0.006)
    if not echo:
        return dry
    # Hard early scatter followed by independent, progressively darker returns.
    early = np.zeros(c.n)
    for at, amp in [
        (0.0037, 0.48),
        (0.0116, -0.25),
        (0.020, 0.17),
        (0.029, 0.22),
        (0.051, -0.14),
        (0.063, 0.11),
    ]:
        early += amp * delay(c, dry, at * distance + c.rng.uniform(-0.0009, 0.0009))
    tail = np.zeros(c.n)
    for start, decay, level, high in [
        (0.009, 0.065, 0.63, 8900),
        (0.089, 0.136, 0.48, 3800),
        (0.182, 0.24, 0.51, 1900),
        (0.383, 0.28, 0.29, 1310),
        (0.711, 0.32, 0.14, 970),
    ]:
        time = c.t - start * distance
        envelope = np.exp(-np.maximum(time, 0) / decay) * np.clip(time / 0.007, 0, 1)
        scattered = c.rng.standard_normal(c.n) * envelope * (1 + 0.69 * c.drift(28))
        ir = scattered * level * np.sqrt(2 / (decay * c.rate))
        tail += signal.oaconvolve(c.band(dry, 81, high), ir)[: c.n]
    # The first wavefront stays clear of the more diffuse echo bed.
    return dry + echo * (early + 0.84 * tail)
