"""Offline checks for independent voice controls, no model or external audio."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from foley.dsp import Clock
from foley.environments import render
from foley.vocal import larynx, perform

RATE = 48000


def clock(n=24000):
    return Clock(RATE, n, np.random.default_rng(42))


def dominant(x):
    return np.argmax(abs(np.fft.rfft(x * np.hanning(len(x))))) * RATE / len(x)


class VocalTests(unittest.TestCase):
    def test_timing_and_bypass(self):
        for n in (2400, 2881, 48000):
            c = clock(n)
            x = np.sin(2 * np.pi * 540 * c.t)
            np.testing.assert_array_equal(x, perform(c, x, {}))
            for shift in (-7, 3, 7):
                y = perform(c, x, {"pitch_st": shift})
                self.assertEqual(len(y), len(x))
                self.assertTrue(np.all(np.isfinite(y)))
                self.assertAlmostEqual(dominant(y), 540 * 2 ** (shift / 12), delta=max(6, RATE / n))

    def test_envelope_and_gaps(self):
        c = clock()
        x = np.sin(2 * np.pi * 400 * c.t)
        shifted = perform(c, x, {"resonance": 1.25})
        self.assertAlmostEqual(dominant(shifted), 400, delta=2)
        self.assertFalse(np.allclose(shifted, x))
        gap = [[0, 0], [0.35, 0], [0.4, 1], [0.6, 1], [0.65, 0], [1, 0]]
        dry = perform(c, x, {"breaks": gap})
        np.testing.assert_array_equal(dry[:7800], x[:7800])
        self.assertEqual(abs(dry[9800:14100]).max(), 0)
        wet = perform(clock(), x, {"breaks": gap, "airflow": 0.23})
        self.assertGreater(wet[9800:14100].std(), 0.04)
        np.testing.assert_array_equal(wet, perform(clock(), x, {"breaks": gap, "airflow": 0.23}))

    def test_gesture_position(self):
        c = clock()
        x = np.sin(2 * np.pi * 480 * c.t) * np.exp(-(((c.t - 0.28) / 0.023) ** 2))
        y = perform(c, x, {"pitch_st": [[0, -6], [0.51, 2], [1, 5]], "resonance": 0.91})
        self.assertAlmostEqual(np.average(c.t, weights=y * y), 0.28, delta=0.014)

    def test_lips_close_and_reopen(self):
        c = clock()
        hum = np.sin(2 * np.pi * 270 * c.t)
        upper = np.sin(2 * np.pi * 3700 * c.t)
        x = hum + upper
        np.testing.assert_array_equal(x, perform(c, x, {"lips_closed": 0}))
        lips = [[0, 0], [0.2, 0], [0.3, 1], [0.7, 1], [0.8, 0]]
        y = perform(c, x, {"lips_closed": lips})
        np.testing.assert_array_equal(y[:4500], x[:4500])
        np.testing.assert_array_equal(y[-4500:], x[-4500:])
        middle = slice(9600, 14400)
        self.assertAlmostEqual(dominant(y[middle]), 270, delta=1)
        self.assertGreater(y[middle].std(), hum[middle].std())
        self.assertLess(abs(perform(c, upper, {"lips_closed": 1})[middle]).max(), 0.025)
        muted = perform(c, x, {"lips_closed": lips, "breaks": 1})
        np.testing.assert_array_equal(muted, np.zeros_like(x))
        breath = {"airflow": 0.3, "breaks": 1}
        open_air = perform(clock(), x, breath)
        closed_air = perform(clock(), x, {**breath, "lips_closed": 1})
        self.assertGreater(closed_air.std(), 0)
        self.assertLess(closed_air.std(), open_air.std())

    def test_source_controls(self):
        clean = larynx(clock(), airflow=0)
        for settings in (
            {"opening": 0.3},
            {"pitch_hz": 640},
            {"resonance": 0.81},
            {"closure": 0.89},
            {"instability": 0.66},
            {"breaks": 0.85},
        ):
            self.assertFalse(np.allclose(clean, larynx(clock(), airflow=0, **settings)))
        self.assertEqual(abs(larynx(clock(), breaks=1, airflow=0)).max(), 0)
        self.assertGreater(larynx(clock(), breaks=1, airflow=0.15).std(), 0.01)

    def test_generator_scene(self):
        controls = {
            "pitch_hz": [[0, 300], [0.6, 787], [1, 522]],
            "airflow": [[0, 0.21], [1, 0.09]],
            "breaks": [[0.39, 0], [0.415, 0.85], [0.49, 0]],
        }
        p = {
            "version": 7,
            "seed": 78,
            "place": "room",
            "seconds": 1.2,
            "target_lufs": -23,
            "layers": {"shout": {"source": "larynx", "duration": 0.77, "controls": controls}},
        }
        x, s = render(p, None, stems=True)
        self.assertEqual(x.shape, (57600, 2))
        np.testing.assert_allclose(x, sum(s.values()), atol=1.0e-11)
        np.testing.assert_array_equal(x, render(p, None)[0])

    def test_bad_controls(self):
        for settings in (
            {"pitch_st": 8},
            {"resonance": 0},
            {"airflow": [[0, 0], [1]]},
            {"breaks": True},
            {"lips_closed": 1.01},
            {"lips_closed": [[0.4, 0], [0.4, 1]]},
            {"unknown": 1},
            None,
        ):
            with self.assertRaises(ValueError):
                perform(clock(), np.ones(24000), settings)
        for settings in (
            {"pitch_hz": 0},
            {"closure": 1.001},
            {"instability": float("nan")},
            {"resonance": [[0.4, 1], [0.3, 0.96]]},
            {"opening": "ah"},
        ):
            with self.assertRaises(ValueError):
                larynx(clock(), **settings)
