"""Dry voice timing is independent of the optional Praat binding."""

import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from cry_probe import bursts, measure, median, read_voice, supported_pitch
from foley.render import write_wav


class CryProbeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.wav = Path(tmp.name) / "dry.wav"

    def test_burst_limits(self):
        rate = 16000
        # A separate 50 ms transient, then two peaks with a 60 ms gap and a 70 ms gap.
        x = np.zeros(rate)
        for start, stop in ((0, 5), (15, 25), (31, 43), (50, 56)):
            x[start * 160 : stop * 160] = 0.5
        self.assertEqual(bursts(x, rate, -20), [(0.15, 0.43), (0.50, 0.56)])
        self.assertEqual(bursts(x * 0.1, rate, -20), bursts(x, rate, -20))

    def test_silence_and_format(self):
        write_wav(self.wav, 44100, np.ones(44100) * 0.01)
        self.assertEqual(measure(self.wav), [])
        with self.assertRaises(ValueError):
            measure(self.wav, float("nan"))
        stereo = self.wav.with_name("mix.wav")
        write_wav(stereo, 48000, np.zeros((4800, 2)))
        with self.assertRaisesRegex(ValueError, "mono PCM16"):
            read_voice(stereo)

    def test_doubtful_frames(self):
        self.assertIsNone(median(np.array([400.0, 400.0, 400.0])))
        self.assertIsNone(median(np.r_[np.full(5, np.nan), np.full(4, 440.0)]))
        self.assertEqual(median(np.r_[np.full(4, np.nan), np.full(4, 440.0)]), 440)

    def test_submultiple_needs_spectral_support(self):
        x = np.sin(2 * np.pi * 750 * np.arange(16000) / 16000)
        hits = supported_pitch(x, 16000, [0.25, 0.50, 0.75], np.array([750.0, 375.0, 125.0]))
        self.assertEqual(hits[0], 750)
        self.assertTrue(np.all(np.isnan(hits[1:])))

    @unittest.skipUnless(find_spec("parselmouth"), "optional praat-parselmouth")
    def test_known_pitches_and_noise(self):
        for rate, hz in ((8000, 155), (16000, 346), (44100, 1120), (48000, 1850)):
            t = np.arange(rate // 2) / rate
            x = 0.35 * np.sin(2 * np.pi * hz * t) + 0.55 * np.sin(4 * np.pi * hz * t)
            path = self.wav.with_name(f"test{hz}.wav")
            write_wav(path, rate, x)
            (row,) = measure(path)
            self.assertAlmostEqual(row["median_hz"], hz, delta=3)
            self.assertGreater(row["supported_pct"], 90)
            self.assertEqual(row["span_s"], 0.5)
        write_wav(self.wav, 16000, np.random.default_rng(42).uniform(-0.5, 0.5, 8000))
        self.assertIsNone(measure(self.wav)[0]["median_hz"])
