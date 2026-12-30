"""Small time-domain building blocks for pressure, motion and resonant bodies."""

import math
from dataclasses import dataclass

import numpy as np
from scipy import signal


def check(value, lo, hi, name):
    if type(value) not in (int, float) or not lo <= value <= hi:
        raise ValueError(f"{name} must be a number in [{lo}, {hi}]")
    return value


def unit(x):
    return x / max(float(np.max(np.abs(x))), 1e-12)


def db(gain):
    return 10 ** (gain / 20)


@dataclass
class Clock:
    rate: int
    n: int
    rng: np.random.Generator

    def __post_init__(self):
        self.t = np.arange(self.n) / self.rate
        self.u = np.linspace(0, 1, self.n)

    def curve(self, points, lo=0, hi=1, name="curve"):
        """Normalized time, constant endpoints. Scalars are DC controls."""
        if not isinstance(points, list):
            return np.full(self.n, check(points, lo, hi, name), dtype=float)
        last = -1
        if not 2 <= len(points) <= 1024:
            raise ValueError(f"{name} needs 2 to 1024 [time, value] pairs")
        for t, v in points:
            if check(t, 0, 1, "time") <= last:
                raise ValueError(f"{name} times must increase")
            check(v, lo, hi, name)
            last = t
        return np.interp(self.u, *zip(*points))

    def phase(self, hz):
        """Integrate instantaneous frequency once, including glides."""
        return math.tau * np.cumsum(np.broadcast_to(hz, self.n)) / self.rate

    def drift(self, hz):
        k = max(2, round(self.n * hz / self.rate) + 1)
        return np.interp(self.u, np.linspace(0, 1, k), self.rng.uniform(-1, 1, k))

    def band(self, x, low, high, order=2):
        check(low, 1, self.rate * 0.48, "low Hz")
        check(high, low + 1, self.rate * 0.49, "high Hz")
        sos = signal.butter(order, [low, high], btype="bandpass", fs=self.rate, output="sos")
        return signal.sosfilt(sos, x)

    def noise(self, low, high):
        return unit(self.band(self.rng.standard_normal(self.n), low, high))

    def modes(self, force, modes):
        """Convolve the force with damped sinusoidal impulse responses via IIR."""
        if not 1 <= len(modes) <= 32:
            raise ValueError("use 1 to 32 [Hz, decay seconds to -60 dB, gain] modes")
        out = np.zeros(self.n)
        for hz, t60, gain in modes:
            angle = math.tau * check(hz, 10, 0.45 * self.rate, "mode Hz") / self.rate
            r = 0.001 ** (1 / (self.rate * check(t60, 0.001, 30, "decay")))
            b = [0, check(gain, -8, 8, "gain") * r * math.sin(angle)]
            out += signal.lfilter(b, [1, -2 * r * math.cos(angle), r * r], force)
        return out

    def pulses(self, rate, jitter, active):
        """Jitter each interval in cycle space. Never carry phase over a stop."""
        pulses = np.zeros(self.n)
        edges = np.flatnonzero(np.diff(active.astype(int), prepend=0, append=0))
        for start, stop in edges.reshape(-1, 2):
            cycles = np.cumsum(rate[start:stop]) / self.rate
            threshold = 0.05
            while threshold < cycles[-1]:
                i = start + np.searchsorted(cycles, threshold)
                j = jitter[i]
                pulses[i] = 1 + self.rng.uniform(-j, j)
                threshold += 1 + self.rng.uniform(-j, j)
        return pulses
