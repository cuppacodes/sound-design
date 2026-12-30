"""V8 dry events. Geometry, obstruction and shared room response live downstream."""

import numpy as np
from scipy import signal

from .dsp import check, unit
from .expressive import moving_band
from .organic import waterfowl
from .physical import horn
from .voices8 import murmur, pack, respiration


def discharge(c, weight=0.5, edge=0.65, mechanism=0.25):
    """Single near-field pressure event. No embedded outdoor tail."""
    check(weight, 0, 1, "weight")
    check(edge, 0, 1, "edge")
    check(mechanism, 0, 1, "mechanism")
    t = c.t - 0.012
    s = np.maximum(0, t)
    # A short bipolar front, then turbulent flow with several decay constants.
    tau = (0.00032 + 0.00105 * weight) * c.rng.uniform(0.86, 1.16)
    front = (1 - s / tau) * np.exp(-s / tau) * (t >= 0)
    body = c.noise(58, 490 - 230 * weight)
    throat = c.noise(390, 2680)
    crack = c.noise(2200, 14700)
    gas = body * (0.51 + 0.42 * weight) * np.exp(-s / (0.025 + 0.022 * weight))
    gas += throat * 2.6 * np.exp(-s / 0.019) + crack * (1.3 + 2.8 * edge) * np.exp(-s / 0.011)
    gas += c.noise(630, 1390) * (1.1 + 0.47 * weight) * np.exp(-s / 0.037)
    gas *= np.clip(t / 0.00055, 0, 1) * (1 + 0.34 * c.drift(357))
    action = np.zeros(c.n)
    for when, gain in ((0.016, 1), (0.033, 0.48), (0.057, 0.67), (0.066, 0.23)):
        dt = t - when * c.rng.uniform(0.91, 1.09)
        action += gain * (dt >= 0) * np.exp(-np.maximum(dt, 0) / 0.0025)
    ring = c.modes(action * crack, [(590, 0.052, 1), (2153, 0.045, 0.8), (3701, 0.036, 0.6)])
    return np.tanh((0.61 + edge) * front + gas) + mechanism * (0.26 * unit(ring) + action * crack)


def debris(c, steps, softness=0.4):
    """Heel and roll excite many small irregular leaf, gravel or grit contacts."""
    check(softness, 0, 1, "softness")
    if not isinstance(steps, list) or not 1 <= len(steps) <= 120:
        raise ValueError("use 1 to 120 [heard seconds, force] steps")
    contacts = np.zeros(c.n)
    foot = np.zeros(c.n)
    for stamp, force in steps:
        check(stamp, 0, c.t[-1], "step time")
        check(force, 0, 1, "step force")
        for dt, level in [(0, 1), (c.rng.uniform(0.078, 0.173), 0.65)]:
            i = round((stamp + dt) * c.rate)
            if i >= c.n:
                continue
            foot[i] = level * force
            offsets = c.rng.exponential(0.034 + softness * 0.028, 95)
            idx = i + np.round(offsets * c.rate).astype(int)
            idx = idx[idx < c.n]
            np.add.at(contacts, idx, force * level * c.rng.random(len(idx)) ** 3)
    crunch = signal.lfilter([1], [1, -np.exp(-1 / (0.003 * c.rate))], contacts)
    grit = c.noise(1050, 10400 - softness * 5900) + 0.62 * c.noise(320, 1340)
    shoe = signal.lfilter([1], [1, -0.99946], foot) * c.noise(62, 480)
    return 0.72 * unit(crunch * grit) + (0.58 + softness * 0.49) * unit(shoe)


def wheelsets(c, speed=19, spacing=18.6, axle=2.55, deck=0.7):
    """Rolling bed and paired contact impulses at a fixed bridge joint."""
    check(speed, 5, 65, "speed")
    check(spacing, 11, 31, "spacing")
    check(axle, 1, spacing * 0.2, "axle")
    check(deck, 0, 1, "deck")
    strikes = np.zeros(c.n)
    for start in np.arange(0.018, c.t[-1], spacing / speed):
        for d in (0, axle, 0.68 * spacing, 0.68 * spacing + axle):
            i = round((start + d / speed + c.rng.uniform(-0.002, 0.002)) * c.rate)
            if i < c.n:
                strikes[i] = c.rng.uniform(0.55, 1.0)
    # Friction continues between joint hits. Each wheel pair loads the deck.
    contact = signal.lfilter([1], [1, -np.exp(-1 / (c.rate * 0.022))], strikes)
    rumble = c.noise(42, 402) * (0.68 + 0.3 * c.drift(9))
    floor = c.modes(strikes + 0.012 * rumble, [(43, 0.62, 1), (96, 0.37, 0.8), (153, 0.26, 0.5)])
    metal = c.modes(strikes, [(278, 0.088, 0.7), (595, 0.12, 0.77), (1140, 0.09, 0.46)])
    ring = moving_band(c, c.noise(900, 4700), 1730 + 196 * c.drift(2.5), 56)
    hiss = c.noise(480, 7300) * (0.19 + contact + 0.09 * c.drift(27))
    return (
        0.85 * rumble
        + deck * unit(floor)
        + 0.4 * unit(metal)
        + 0.94 * hiss
        + 0.41 * unit(ring) * np.maximum(0, c.drift(1.7)) ** 2
    )


def flight(c, kind, load=0.8):
    """Stationary emission with evolving load and independent turbulent excitation."""
    gas = c.curve(load, 0.05, 1, "load")
    if kind == "rotor":
        rev = c.phase(5.36 + 0.04 * c.drift(1.6) + 0.08 * gas)
        blade = 3 * rev + 0.04 * np.sin(rev)
        slap = np.exp(5.8 * (np.cos(blade) - 1)) * (0.78 + 0.22 * np.sin(rev))
        slap *= (1 + 0.21 * c.drift(17)) * gas
        pressure = c.band(np.sin(2.4 * np.sin(blade)) * slap, 31, 270)
        wash = c.noise(57, 580) * (0.41 + 1.74 * slap)
        tail = c.noise(320, 1850) * (0.18 + 0.11 * np.sin(21 * rev))
        turbines = 0.052 * np.sin(rev * 34) + 0.013 * np.sin(c.phase(988 + 16 * gas))
        rotor = 0.5 * pressure + wash + tail + turbines + 0.85 * slap * c.noise(810, 4310)
        return np.tanh(1.69 * rotor) + 0.21 * c.noise(215, 2100) * gas
    if kind != "jet":
        raise ValueError("choose rotor or jet")
    rumble = c.noise(40, 350) + 0.57 * c.noise(290, 1300)
    exhaust = c.noise(890, 11020) * (0.44 + 0.22 * c.drift(53))
    spool = c.phase((1370 + 320 * gas) * (1 + 0.004 * c.drift(9)))
    whine = np.sin(spool) + 0.24 * np.sin(spool * 2.013) + 0.51 * np.sin(spool * 0.39)
    return gas * (np.tanh(1.84 * rumble) + exhaust) + 0.045 * whine


def emergency(c, period=3.6, base=565, span=895):
    """Dry siren for a single shared vehicle trajectory."""
    return horn(c, period=period, base=base, span=span, speed=0, reflection=0)


GENERATORS = {
    f.__name__: f
    for f in (
        respiration,
        murmur,
        pack,
        debris,
        discharge,
        wheelsets,
        flight,
        emergency,
        waterfowl,
    )
}
