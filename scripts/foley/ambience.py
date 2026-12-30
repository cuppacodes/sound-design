"""V7 continuous beds and moving machinery. One random stream per layer."""

import numpy as np
from scipy import signal

from .dsp import check, unit
from .expressive import drag_joint, moving_band
from .models import impact, rain, voice
from .organic import cylinder_bank
from .vocal import larynx


def rumble(c):
    # Some shared modulation binds the bands. A little independent motion keeps
    # the whole spectrum from sounding like one filter being opened and shut.
    pressure = 0.81 + 0.27 * c.drift(0.39) + 0.08 * c.drift(2.1)
    ground = c.noise(29, 68) + 0.33 * c.noise(67, 117)
    bloom = unit(c.modes(c.noise(43, 225), [(58, 0.67, 1), (93, 0.46, 1), (146, 0.35, 0.9)]))
    # Small speakers need a correlate above the fundamental.
    hair = c.band(np.tanh(ground * 3.8) - ground * 2.5, 120, 415)
    grit = c.noise(175, 620) * (0.06 + 0.039 * c.drift(1.7))
    return pressure * (ground + 0.42 * bloom + 0.24 * hair + grit)


def air(c):
    gust = 0.72 + 0.22 * c.drift(0.5) + 0.1 * c.drift(1.7)
    return gust * (c.noise(85, 480) + 0.37 * c.noise(420, 1900)) + 0.11 * c.noise(1500, 6900)


def bridge(c):
    """Pairs of wheelsets excite a slow span and much faster rail resonances."""
    strikes = np.zeros(c.n)
    car = 0.91 + 0.23 * c.rng.random()
    for start in np.arange(0.03, c.t[-1], car):
        for offset in (0, 0.116, 0.674, 0.79):
            i = round((start + car * offset + c.rng.random() * 0.004) * c.rate)
            if i < c.n:
                strikes[i] = 0.57 + 0.43 * c.rng.random()
    roll = c.noise(32, 235)
    deck = c.modes(strikes + 0.049 * roll, [(47, 0.53, 1), (76, 0.39, 0.84), (133, 0.26, 0.6)])
    rail = c.modes(
        strikes, [(241, 0.12, 1), (378, 0.086, 0.7), (926, 0.06, 0.63), (2401, 0.044, 0.38)]
    )
    contact = signal.lfilter([1], [1, -0.9988], strikes) * c.noise(550, 8950)
    # Short ringing flange friction rises above the joint clicks.
    rub = np.maximum(0, c.drift(1.7) + 0.12 * c.drift(28))
    whine = moving_band(c, c.noise(1100, 4100), 1780 + 92 * c.drift(2.4), 61)
    return (
        unit(deck)
        + 0.38 * unit(rail)
        + 0.48 * unit(contact)
        + 0.31 * roll
        + 0.145 * unit(whine) * rub
    )


def rotor(c):
    # A slow load shared by harmonic blade pressure and turbulent pulses.
    phase = c.phase(16.7 + 0.13 * c.drift(1.3) + 0.09 * c.drift(5))
    load = 0.83 + 0.13 * c.drift(1.5) + 0.08 * c.drift(14)
    pulse = np.exp(5.1 * (np.cos(phase) - 1)) * (0.83 + 0.15 * np.cos(phase / 2))
    pressure = c.band(np.sin(phase * 3) * pulse, 32, 190)
    slap = c.noise(89, 675) + 0.18 * c.noise(790, 4400)
    tail = np.sin(c.phase(183 + 1.5 * c.drift(1.9)))
    whir = np.sin(c.phase(855 + 8.5 * c.drift(2.1))) * (0.58 + 0.38 * c.drift(2.8))
    return load * (0.82 * pressure + slap * (1.3 * pulse + 0.24)) + tail * 0.05 + whir * 0.012


def turbine(c):
    rpm = 1.0 + 0.009 * c.drift(0.9) + 0.002 * c.drift(8)
    spool = np.sin(c.phase(1844 * rpm)) + 0.33 * np.sin(c.phase(3725 * rpm))
    plume = c.noise(48, 295) + 0.62 * c.noise(206, 1660)
    turbulent = c.noise(550, 9700) * (0.4 + 0.17 * c.drift(28))
    return 0.72 * np.tanh(plume * 2.7) + turbulent + 0.049 * spool


def throat(c, pitch=73, opening=0.65, size=1.3, rasp=0.68):
    """A pair of irregular folds and a resonant airway for a creature's body."""
    jaw = c.curve(opening)
    size = check(size, 0.7, 2.2, "size")
    grit = check(rasp, 0, 1, "rasp")
    rate = c.curve(pitch, 23, 370, "pitch")
    phase = c.phase(rate * (1 + 0.055 * c.drift(13) + 0.22 * grit * c.drift(107)))
    folds = np.maximum(0, np.cos(phase + 0.34 * np.sin(phase * 0.47))) ** 5
    irregular = 1 + grit * (0.55 * np.sin(phase * 0.5) + 0.65 * c.drift(73))
    jet = c.noise(140, 6620) * (0.19 + folds) * (0.54 + 1.4 * grit)
    drive = (np.gradient(folds) * 28 + jet) * irregular
    body = moving_band(c, drive, (245 + 420 * jaw) / size, 116)
    mouth = moving_band(c, drive, (670 + 615 * jaw) / size, 220)
    rasping = moving_band(c, drive, (1950 + 420 * jaw) / size, 510)
    return np.tanh(3.2 * (body + 0.73 * mouth + jaw * rasping)) + 0.29 * (folds - 0.17)


# Designed resonances (Hz, decay seconds, strength), not material measurements.
SURFACES = {
    "wood": (0.53, [(113, 0.19, 1), (270, 0.12, 0.8), (419, 0.09, 0.6), (906, 0.04, 0.43)]),
    "metal": (0.94, [(281, 0.31, 1), (514, 0.38, 0.7), (1347, 0.6, 0.54), (2341, 0.42, 0.24)]),
    "glass": (0.98, [(837, 0.34, 0.47), (1631, 0.44, 1), (3132, 0.51, 0.39), (4880, 0.23, 0.3)]),
    "rubber": (0.24, [(120, 0.06, 1), (296, 0.05, 0.42), (518, 0.03, 0.22)]),
    "concrete": (0.79, [(89, 0.1, 1), (176, 0.052, 0.65), (274, 0.038, 0.45), (606, 0.024, 0.41)]),
    "fabric": (0.13, [(94, 0.028, 0.52), (181, 0.018, 0.34), (326, 0.01, 0.18)]),
}


def contact(c, material, hits, scuff=0.15):
    """Keep the contact schedule while exchanging the material under it."""
    hard, modes = SURFACES[material]
    body = impact(c, modes, hard, hits)
    friction = np.zeros(c.n)
    for when, level in hits:
        i = round(when * (c.n - 1))
        friction[i] += level
    rough = signal.lfilter([1], [1, -0.9993], friction)
    scrape = c.noise(390, 1900 + 6300 * hard) * rough
    return unit(body) + check(scuff, 0, 2, "scuff") * unit(scrape)


GENERATORS = {
    f.__name__: f
    for f in (
        rumble,
        air,
        bridge,
        rotor,
        turbine,
        contact,
        rain,
        cylinder_bank,
        drag_joint,
        throat,
        voice,
        larynx,
    )
}
