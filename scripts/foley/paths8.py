"""Close and distant listening positions, flanking sound and two-ray pass-bys."""

import numpy as np
from scipy import signal

from .dsp import check, db


def _low(c, x, hz):
    return signal.sosfilt(signal.butter(2, hz, fs=c.rate, output="sos"), x)


def _air(c, x, distance):
    # Three broad, complementary bands. A mixing approximation for dry air.
    bass = _low(c, x, 1250)
    body = _low(c, x, 4750)
    return bass + (body - bass) * db(-0.013 * distance) + (x - body) * db(-0.052 * distance)


def barrier(c, x, material="door", opening=0, leak_db=-17):
    # Panel transmission and a delayed flanking path through a gap.
    cutoff, loss, delay = {
        "door": (805, -12, 0.0061),
        "partition": (505, -16, 0.0113),
        "concrete": (284, -23, 0.0178),
    }[material]
    open_fraction = c.curve(opening, name="opening")
    leak = db(check(leak_db, -60, -3, "leak_db"))
    panel = _low(c, _low(c, x, cutoff), 1.52 * cutoff)
    side = _low(c, x, 3310)
    n = round(c.rate * delay)
    panel[n:] += leak * side[:-n]
    return (1 - open_fraction) * db(loss) * panel + open_fraction * x


def stationary(c, x, distance, wall, screen=None):
    if screen is not None:
        if wall or not isinstance(screen, dict):
            raise ValueError("use a barrier object or wall, never both")
        x = barrier(c, x, **screen)
    elif wall:
        x = barrier(c, x, "partition")
    return _distance(c, x, distance)


def _distance(c, x, d):
    # Preserve the onset on the timeline. Extra diffuse/direct ratio rises
    # gradually and is capped so a remote listener still hears a discrete event.
    direct = _air(c, x, d) * (1 + d / 8) ** -0.75
    lift = np.minimum(14, 10.5 * np.log10(1 + d / 9))
    return direct, direct * db(lift)


def passby(c, x, speed, height, offset, closest=0.5, width=0.88, ground=0.32, focus=0):
    """Constant velocity. closest is the fraction at which the crossing is heard."""
    check(speed, -245, 245, "speed")
    check(height, 0.15, 700, "height")
    check(offset, 0, 400, "offset")
    check(closest, 0, 1, "closest")
    check(width, 0, 1, "width")
    check(ground, 0, 1, "ground")
    check(focus, -1, 1, "focus")
    nearest = np.hypot(offset, height - 1.6)
    if not speed or nearest < 1:
        raise ValueError("passby needs motion and at least one metre of clearance")
    # Anchor the crossing in receiver time and map emission samples to arrivals.
    # Limit the approaching bandwidth before time compression.
    x = _low(c, x, 0.43 * c.rate * (1 - abs(speed) / 343))
    centre = closest * c.t[-1]
    along = (c.t - centre) * speed
    radius = np.hypot(nearest, along)
    angle = along / radius
    pointing = 1 - 0.44 * (abs(focus) + np.sign(speed) * angle * focus)
    dull = _low(c, x, 790)
    x = (0.73 + 0.27 * pointing) * (dull + (x - dull) * pointing)
    direct, room = _distance(c, x, radius)
    arrival = c.t + (radius - nearest) / 343

    def receive(y, times):
        return np.interp(c.t, times, y, left=0, right=0)

    sound = receive(direct, arrival)
    if ground:
        image = np.hypot(along, np.hypot(offset, height + 1.6))
        path = _low(c, direct, 3750) * (radius / image)
        sound += ground * receive(path, c.t + (image - nearest) / 343)
    # Hold the first bearing during the travel delay so pan never jumps from centre.
    return sound, receive(room, arrival), width * np.interp(c.t, arrival, angle)
