"""Dry voice controls for V7. All edits stay on the listener's timeline."""

import numpy as np
from scipy import ndimage, signal


def _curve(c, value, low, high, name):
    if isinstance(value, list) and any(not isinstance(p, list) or len(p) != 2 for p in value):
        raise ValueError(f"{name} needs [time, value] pairs")
    return c.curve(value, low, high, name)


def _glottis(c, pitch, closure, instability):
    """Asymmetric flow derivative. Keep a continuous clock even across voicing gaps."""
    hz = _curve(c, pitch, 75, 1800, "pitch_hz")
    contact = _curve(c, closure, 0, 1, "closure")
    grit = _curve(c, instability, 0, 1, "instability")
    hz *= 1 + 0.012 * c.drift(21) + grit * (0.072 * c.drift(120) + 0.031 * c.drift(320))
    phase = c.phase(hz)
    u = (phase / (2 * np.pi)) % 1
    # The return gets shorter with firmer contact. Limit the fastest closure
    # so the pulse still occupies several samples even in a high register.
    rise = 0.48 - 0.095 * contact
    fall = np.maximum(0.36 - 0.26 * contact, 5 * hz / c.rate)
    flow = np.where(
        u < rise,
        0.5 - 0.5 * np.cos(np.pi * u / rise),
        0.5 + 0.5 * np.cos(np.pi * np.clip((u - rise) / fall, 0, 1)),
    )
    pulse = np.gradient(flow) * c.rate / hz
    pulse *= (1 + 0.67 * grit * c.drift(118)) * (1 + 0.53 * grit * np.cos(0.5 * phase))
    return pulse, flow


def _tract(c, x, scale, jaw):
    """Move the oral resonances without resetting the source phase."""
    out = 0.12 * x
    for closed, opened, width, gain in (
        (405, 890, 125, 1.0),
        (1490, 1190, 155, 0.87),
        (2250, 2670, 235, 0.66),
        (3240, 3510, 320, 0.43),
        (4140, 4320, 455, 0.28),
    ):
        hz = scale * (closed + (opened - closed) * jaw)
        carrier = np.exp(1j * c.phase(hz))
        r = np.exp(-np.pi * width / c.rate)
        band = signal.lfilter([1 - r], [1, -r], x * carrier.conj())
        out += 6 * gain * (band * carrier).real
    return out


def larynx(
    c,
    pitch_hz=390,
    closure=0.46,
    instability=0.23,
    resonance=1,
    opening=0.84,
    airflow=0.14,
    breaks=0,
):
    """Independent excitation, tract, turbulence and interruption. No sample needed."""
    scale = _curve(c, resonance, 0.7, 1.4, "resonance")
    jaw = _curve(c, opening, 0, 1, "opening")
    air = _curve(c, airflow, 0, 1, "airflow")
    gap = _curve(c, breaks, 0, 1, "breaks")
    source, flow = _glottis(c, pitch_hz, closure, instability)
    hiss = c.band(c.rng.standard_normal(c.n), 240, 9900)
    voice = source * (1 - gap) * (0.29 + 0.71 * jaw)
    air *= 0.52 + flow * (1 - gap) + 0.8 * gap
    return _tract(c, voice + hiss * air * 2.7, scale, jaw)


def _shift(x, ratio, rate):
    """Resample, then align overlapping grains at their original heard times."""
    if np.all(ratio == 1):
        return x
    # Pre-filter upward shifts. Integrating sample intervals keeps glides continuous.
    if ratio.max() > 1:
        x = signal.sosfilt(signal.butter(6, 0.9 / ratio.max(), output="sos"), x)
    positions = np.cumsum(1 / ratio) - 1 / ratio[0]
    grid = np.arange(int(np.ceil(positions[-1])) + 1)
    pitched = np.interp(grid, positions, x)
    # positions is in stretched coordinates. Read from the input at increasing
    # source speed to create the requested pitch before restoring event timing.
    hop = round(0.010 * rate)
    search = round(0.006 * rate)
    padded = np.pad(pitched, hop + search)
    result = np.zeros(len(x) + 2 * hop)
    fade = np.sin(np.linspace(0, np.pi / 2, hop)) ** 2
    for i in range(0, len(x), hop):
        center = round(positions[i])
        block = padded[center : center + 2 * (hop + search)]
        if i:
            prev = result[i : i + hop]
            corr = np.correlate(block[: hop + 2 * search], prev, "valid")
            power = np.cumsum(np.r_[0.0, block[: hop + 2 * search] ** 2])
            norm = np.sqrt(np.maximum(0, power[hop:] - power[:-hop]) * np.dot(prev, prev))
            score = corr / (norm + 1e-10)
            shift = np.argmax(score - 0.065 * np.linspace(-1, 1, len(score)) ** 2)
        else:
            shift = search
        chunk = block[shift : shift + 2 * hop]
        result[i : i + hop] = result[i : i + hop] * (1 - fade) + chunk[:hop] * fade
        result[i + hop : i + 2 * hop] = chunk[hop:]
    return result[hop : hop + len(x)]


def _envelope(x, ratio, scale):
    """Warp a broad spectral envelope while leaving voiced harmonic spacing in place."""
    if np.array_equal(scale, ratio):
        return x
    size, hop = 2048, 512
    window = np.hanning(size)
    padded = np.pad(x, size // 2)
    result = np.zeros_like(padded)
    weight = np.zeros_like(padded)
    bins = np.arange(size // 2 + 1)
    for i in range(0, len(x) + 1, hop):
        j = min(i, len(x) - 1)
        frame = np.fft.rfft(padded[i : i + size] * window)
        # Smooth over about 425 Hz at 48 kHz. A bounded gain prevents narrow
        # whistles or near-empty bands from driving an excessive boost.
        smooth = ndimage.gaussian_filter1d(np.log(np.abs(frame) + 1e-6), 18)
        target = np.interp(bins * ratio[j] / scale[j], bins, smooth)
        gain = np.exp(np.clip(target - smooth, -1.25, 1.25))
        result[i : i + size] += window * np.fft.irfft(frame * gain)
        weight[i : i + size] += window**2
    return (result / np.maximum(weight, 1e-8))[size // 2 : size // 2 + len(x)]


def _close_lips(x, amount, rate):
    """Blend into a nasal murmur without delaying the onset or adding a pitch."""
    if not np.any(amount):
        return x

    def filtered(kind, hz):
        sos = signal.butter(2, hz, btype=kind, fs=rate, output="sos")
        return signal.sosfiltfilt(sos, x)

    # Keep a little upper texture and a broad low hum. Parallel, zero-phase
    # filters keep the low end in phase as the mouth opens during an effort.
    closed = 0.84 * filtered("lowpass", 445) + 0.16 * filtered("lowpass", 1850)
    closed += 0.46 * filtered("bandpass", (185, 390))
    return (1 - amount) * x + amount * closed


def perform(c, x, settings):
    """Shape a saved nonverbal performance on its original timeline."""
    allowed = {"pitch_st", "resonance", "airflow", "breaks", "lips_closed"}
    if not isinstance(settings, dict) or settings.keys() - allowed:
        raise ValueError("vocal accepts pitch_st, resonance, airflow, breaks and lips_closed")
    pitch = _curve(c, settings.get("pitch_st", 0), -7, 7, "pitch_st")
    scale = _curve(c, settings.get("resonance", 1), 0.7, 1.4, "resonance")
    air = _curve(c, settings.get("airflow", 0), 0, 1, "airflow")
    gap = _curve(c, settings.get("breaks", 0), 0, 1, "breaks")
    lips = _curve(c, settings.get("lips_closed", 0), 0, 1, "lips_closed")
    ratio = 2 ** (pitch / 12)
    voice = _envelope(_shift(x, ratio, c.rate), ratio, scale)
    voice = _close_lips(voice, lips, c.rate)
    if np.any(air):
        rms = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(x * x, round(0.022 * c.rate))))
        noise = c.band(c.rng.standard_normal(c.n), 320, 9100)
        breath = _tract(c, noise, scale, 0.65)
        breath /= np.sqrt(np.mean(breath**2)) + 1e-12
        breath = _close_lips(breath, lips, c.rate)
        return voice * (1 - gap) + air * breath * rms * (0.62 + 0.38 * gap)
    return voice * (1 - gap)
