"""Short early reflections and diffuse decay for close sources or outdoor passes."""

import numpy as np
from scipy import signal

from .dsp import Clock, check, db


def response(rate, decay, distance, rng):
    n = round(decay * rate)
    t = np.arange(n) / rate
    # Sparse wall returns followed by a diffuse tail. High frequencies decay fastest.
    low = signal.sosfilt(signal.butter(1, 2700, fs=rate, output="sos"), rng.standard_normal(n))
    bright = rng.standard_normal(n)
    ir = (low * 2 + bright * np.exp(-7 * t / decay) * 0.43) * np.exp(-6.91 * t / decay)
    ir *= np.minimum(1, t / (0.036 * decay + 0.003)) ** 2
    ir /= max(np.linalg.norm(ir), 1e-8)
    for k, g in [(0, 0.83), (0.046, -0.52), (0.094, 0.44), (0.151, 0.29)]:
        ir[int((k + rng.uniform(0, 0.009)) * n)] += g
    return np.pad(ir, (round(distance * 0.001 * rate), 0))


def travel_path(x, rate, speed, offset, closest=0.5, focus=0, ground=0.24):
    """Direct and image paths, returned on the receiver clock. Trim initial flight time."""
    check(speed, -100, 100, "speed")
    check(offset, 1, 100, "offset")
    check(closest, 0, 1, "closest")
    check(focus, -1, 1, "focus")
    check(ground, 0, 1, "ground")
    if speed == 0:
        return x, np.zeros(len(x))
    t = np.arange(len(x)) / rate
    along = speed * (t - closest * t[-1])
    d = np.hypot(offset, along)
    bearing = along / d
    forward = -np.sign(speed) * bearing
    # Directionality and distance affect the bright part most.
    low = signal.sosfilt(signal.butter(2, 1750, fs=rate, output="sos"), x)
    near = offset / d
    directivity = 1 - 0.46 * (abs(focus) - focus * forward)
    colour = low + (x - low) * (0.33 + 0.67 * near) * directivity
    emitted = colour * (0.72 + 0.28 * directivity) * near**0.86
    arrival = t + (d - d[0]) / 343

    def receive(samples, times):
        y = np.interp(t, times, samples, left=0, right=0)
        return y * np.clip((times[-1] - t) / 0.025, 0, 1)

    y = receive(emitted, arrival)
    if ground:
        # Approximate combined height above the reflecting plane, in metres.
        image = np.hypot(d, 2.4)
        reflected = signal.sosfilt(signal.butter(1, 3600, fs=rate, output="sos"), emitted)
        y += ground * receive(reflected * d / image, t + (image - d[0]) / 343)
    return y, 0.85 * np.interp(t, arrival, bearing)


def spatialize(x, rate, seed, stereo, overlap, pan=0, wet_db=-80, decay=0.42, delay_ms=14):
    """Apply identical linear room processing to each stem, including any loop pre-roll."""
    check(decay, 0.04, 2, "decay")
    check(delay_ms, 1, 160, "delay_ms")
    check(wet_db, -80, -4, "wet_db")
    rng = np.random.default_rng([seed, 7951])
    c = Clock(rate, len(x), rng)
    pos = pan if isinstance(pan, np.ndarray) else c.curve(pan, -1, 1, "pan")
    if stereo:
        # The far ear gets a darker, later signal. Do not pan the room with the source.
        muffled = signal.sosfilt(signal.butter(1, 2100, fs=rate, output="sos"), x)
        index = np.arange(len(x))

        def ear(side):
            far = np.maximum(0, -side * pos)
            direct = x * (1 - 0.59 * far) + muffled * (0.59 * far)
            delayed = np.interp(index - far * 0.00052 * rate, index, direct, left=0)
            return delayed * np.sqrt(1 + 0.85 * side * pos)

        out = np.column_stack([ear(-1), ear(1)])
    else:
        out = x[:, None]
    if wet_db > -80:
        for channel in out.T:
            ir = response(rate, decay, delay_ms, rng)
            if overlap:
                excitation = np.pad(x, (len(ir), 0), mode="wrap")
                echo = signal.oaconvolve(excitation, ir)[len(ir) : len(ir) + len(x)]
            else:
                echo = signal.oaconvolve(x, ir)[: len(x)]
            channel += db(wet_db) * echo
    return out if stereo else out[:, 0]
