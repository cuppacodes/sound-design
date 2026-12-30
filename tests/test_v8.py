"""Offline path, event, attribution and backwards compatibility tests."""

import copy
import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from field_import import fetch
from foley.dsp import Clock
from foley.environments import RATE, peak, render
from foley.field import CREDIT, LICENSE, origin, prepare
from foley.paths8 import barrier, passby, stationary
from foley.probe import measure
from foley.render import write_wav
from library import catalog, check_files


def clock(seconds=1):
    return Clock(RATE, int(RATE * seconds), np.random.default_rng(42))


def recipe(source, **options):
    return {
        "version": 8,
        "seed": 3,
        "seconds": 1,
        "place": "forest",
        "layers": {"voice": {"source": source, **options}},
    }


class V8Tests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_distance_and_transmission(self):
        c = clock()
        x = c.rng.standard_normal(c.n)
        near, dry = stationary(c, x, 1, False)
        far, wet = stationary(c, x, 160, False)
        self.assertLess(np.std(far), np.std(near) / 8)
        lift = 20 * np.log10(np.std(wet) / np.std(far) * np.std(near) / np.std(dry))
        self.assertTrue(12 < lift < 14)
        self.assertLess(np.std(np.diff(far)) / np.std(far), np.std(np.diff(near)) / np.std(near))
        np.testing.assert_array_equal(x, barrier(c, x, opening=1))
        wall = barrier(c, x, "concrete")
        self.assertLess(np.std(wall), np.std(barrier(c, x, "door")))
        swing = barrier(c, x, opening=[[0, 0], [0.4, 0], [0.7, 1], [1, 1]])
        self.assertLess(np.std(swing[:10000]), np.std(swing[-10000:]) * 0.1)
        with self.assertRaises(ValueError):
            render(recipe("air", wall=True, barrier={}), self.root)

    def test_passby_pitch_and_position(self):
        c = clock(3)
        tone = np.sin(c.phase(750))
        moving, _, pan = passby(c, tone, 65, 20, 6, ground=0)
        self.assertLess(abs(pan[c.n // 2]), 0.001)
        self.assertTrue(pan[0] < -0.5 and pan[-1] > 0.5)
        for start, expected in ((0.4, 913), (2.35, 638)):
            frame = moving[int(start * RATE) : int((start + 0.2) * RATE)]
            hz = np.argmax(abs(np.fft.rfft(frame))) * RATE / len(frame)
            self.assertAlmostEqual(hz, expected, delta=16)
        other, _, reverse = passby(c, tone, -65, 20, 6, ground=0.4)
        np.testing.assert_allclose(reverse, -pan)
        self.assertGreater(np.std(other - moving), 0.01)

    def test_guardrails_and_legacy(self):
        for opts in ({"pan": 0}, {"travel": {}}, {"distance_m": 0}, {"wall": False}):
            with self.assertRaises(ValueError):
                render(
                    recipe(
                        "flight",
                        controls={"kind": "jet"},
                        passby={"speed": 120, "height": 40, "offset": 16},
                        **opts,
                    ),
                    self.root,
                )
        for p in (
            recipe("respiration", controls={"jaw": 1.1, "pressure": 0.8}),
            recipe("pack", controls={"count": 17}),
            recipe("murmur", controls={"phrases": [[0.4, 0.2]]}),
            recipe("debris", controls={"steps": [[2, 1]]}),
            recipe("discharge", controls={"edge": -0.1}),
            recipe("flight", controls={"kind": "glider"}),
            dict(recipe("discharge"), version=7),
            dict(recipe("rumble", barrier={}), version=7),
        ):
            with self.assertRaises(ValueError):
                render(p, self.root)

    def test_determinism_rest_and_stems(self):
        p = recipe(
            "respiration",
            controls={
                "pressure": [[0, -0.8], [0.2, 0], [0.43, 0], [0.61, 0.94], [1, 0]],
                "voicing": 0.95,
                "jaw": 0.71,
                "wet": 0.3,
            },
        )
        p["layers"]["step"] = {"source": "debris", "controls": {"steps": [[0.4, 1]]}}
        a, stems = render(p, self.root, stems=True)
        self.assertLessEqual(peak(a), 10 ** (-1.5 / 20) + 1e-8)
        np.testing.assert_allclose(a, sum(stems.values()), atol=1e-12)
        np.testing.assert_array_equal(a, render(p, self.root)[0])
        self.assertFalse(np.array_equal(a, render(dict(p, seed=44), self.root)[0]))
        self.assertLess(abs(stems["voice"][16000:20000]).max(), 1e-5)
        self.assertGreater(abs(stems["voice"][25000:34000]).max(), 0.05)
        # With enough headroom neither export engages the independent peak ceiling.
        quiet = dict(p, master_db=-18)
        fold = render(quiet, self.root)[0].mean(axis=1)
        np.testing.assert_allclose(fold, render(quiet, self.root, mono=True)[0], atol=1e-12)

    def test_reference_windows_and_silence(self):
        x = np.zeros((RATE, 2))
        x[480:2880] = [1, -1]
        x[5280:14880] = [0.1, -0.1]
        stats = measure(x, RATE)
        self.assertEqual(stats["onset_ms"], 10)
        self.assertEqual(stats["relative_db_100_300"], -20)
        self.assertIsNone(measure(x[:5000], RATE)["relative_db_300_800"])
        with self.assertRaises(ValueError):
            measure(x * 0, RATE)

    def test_cc0_edit_validation_and_replay(self):
        buf = io.BytesIO()
        x = np.zeros((96000, 2), dtype=np.int16)
        x[9600:19200] = 17000
        wavfile.write(buf, 96000, x)
        raw = buf.getvalue()
        with patch("field_import.urlopen", return_value=io.BytesIO(raw)):
            info = fetch("Master Tracks/1911/A_41.wav", self.root, "cc0_sample", length=0.5)
        self.assertEqual(info["license"], LICENSE)
        self.assertEqual(info["original_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertAlmostEqual(info["start_frame"] / RATE, 0.088, delta=0.001)
        self.assertEqual(info["frames"], 24000)
        with self.assertRaises(FileExistsError):
            fetch(info["track"], self.root, "cc0_sample")
        p = recipe("cc0_sample", duration=0.48)
        p["takes"] = {"cc0_sample": info}
        with patch("field_import.urlopen", side_effect=AssertionError("network during render")):
            y, _ = render(p, self.root)
        self.assertGreater(peak(y), 0.01)
        for key, bad in (
            ("license", "CC BY"),
            ("frames", -5),
            ("source_sha256", "a" * 64),
            ("track", "arbitrary web asset"),
            ("original_sha256", ""),
        ):
            modified = copy.deepcopy(p)
            modified["takes"]["cc0_sample"][key] = bad
            with self.assertRaises(ValueError):
                render(modified, self.root)
        with self.assertRaises(ValueError):
            check_files(self.root, {"studio": {}, "procedural": {}})
        for track in ("Master Tracks/../A_1.wav", "https://example.com/s.wav", "A_2.wav"):
            with self.assertRaises(ValueError):
                origin(track)
        with self.assertRaises(ValueError):
            prepare(raw, 1.9, 0.1)

    @unittest.skipUnless(shutil.which("ffmpeg") or find_spec("imageio_ffmpeg"), "needs FFmpeg")
    def test_hybrid_credit(self):
        buf = io.BytesIO()
        wavfile.write(
            buf, RATE, np.random.default_rng(16).integers(-3200, 3200, RATE, dtype=np.int16)
        )
        with patch("field_import.urlopen", return_value=io.BytesIO(buf.getvalue())):
            info = fetch("Master Tracks/1911/A_41.wav", self.root, "cc0_example")
        p = recipe("cc0_example", duration=0.7)
        p["takes"] = {"cc0_example": info}
        y, _ = render(p, self.root)
        file = self.root / "scenes" / "example.wav"
        write_wav(file, RATE, y)
        file.with_suffix(".json").write_text(json.dumps(p))
        tracks = {"procedural": {}, "studio": {}, "scenes": {"example": "Example"}}
        (self.root / "tracks.json").write_text(json.dumps(tracks))
        catalog(self.root, encode=True)
        record = json.loads((self.root / "catalog.json").read_text())[0]
        self.assertIn("hybrid", record["source"])
        self.assertIn(CREDIT, record["credit"])
        self.assertIn(LICENSE, record["credit"])
        self.assertEqual(LICENSE, record["sources"]["cc0_example"]["license"])
        self.assertIn("by/4.0", record["license"])

    def test_fixed_joint_and_moving_air(self):
        p = json.loads((ROOT / "scenes" / "steel_span_v8.json").read_text())
        self.assertIsInstance(p["layers"]["trucks"]["pan"], (float, int))
        self.assertIsInstance(p["layers"]["roll"]["pan"], list)
        p = json.loads((ROOT / "scenes" / "through_door_v8.json").read_text())
        self.assertEqual(p["layers"]["answer"]["barrier"], p["layers"]["low"]["barrier"])
        self.assertEqual(p["layers"]["low"]["barrier"]["material"], "door")

    def test_every_example_has_the_right_source_class(self):
        from foley.field import validate_field

        for path in (ROOT / "scenes").glob("*_v8.json"):
            p = json.loads(path.read_text())
            self.assertEqual(p["version"], 8)
            names = {l["source"] for l in p["layers"].values() if l["source"].startswith("cc0_")}
            self.assertEqual(names, set(p.get("takes", {})))
            for name in names:
                validate_field(name, p["takes"][name])


if __name__ == "__main__":
    unittest.main()
