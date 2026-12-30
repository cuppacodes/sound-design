"""Exercise the V6 interface on CPU. No audio files, models or network required."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "synth.py"
sys.path.insert(0, str(SCRIPT.parent))
from foley import neural
from foley.scene import RATE, air_modulation, validate
from library import catalog


def mock_infer(jobs, folder):
    for i, job in enumerate(jobs):
        t = np.arange(round(job["seconds"] * RATE)) / RATE
        np.save(folder / f"{i}.npy", np.sin(2 * np.pi * (231 + 5 * i) * t) * np.exp(-5 * t))


class NeuralTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.args = Namespace(
            recipe=None,
            prompt="A dull knock",
            seed=3,
            seconds=0.6,
            takes=1,
            stereo=None,
            source=None,
            output=self.root / "tap.wav",
        )
        with patch.object(neural, "infer", mock_infer):
            neural.export(self.args)
        self.source = self.root / "tap.source.wav"
        self.path = self.root / "tap.json"
        self.p = json.loads(self.path.read_text())

    def test_batch_and_preflight(self):
        with patch.object(neural, "infer") as worker:
            with self.assertRaises(FileExistsError):
                neural.export(self.args)
            worker.assert_not_called()
        self.args.takes = 2
        with patch.object(neural, "infer", mock_infer):
            neural.export(self.args)
        for i in [1, 2]:
            p = json.loads((self.root / f"tap_{i:02}.json").read_text())
            self.assertEqual(p["seed"], 2 + i)
            self.assertFalse(p["stereo"])
        self.args.seed = 2**32 - 1
        with self.assertRaises(ValueError):
            neural.export(self.args)

    def test_replay_cli(self):
        cmd = [
            sys.executable,
            str(SCRIPT),
            "neural",
            "--recipe",
            str(self.path),
            "--source",
            str(self.source),
            "-o",
            str(self.root / "mix.wav"),
        ]
        subprocess.run(cmd, check=True)
        for suffix in [".wav", ".source.wav"]:
            self.assertEqual(
                (self.root / ("mix" + suffix)).read_bytes(),
                (self.root / ("tap" + suffix)).read_bytes(),
            )
        for flags in [["--seed", "3"], ["--takes", "2"], ["--scratch"]]:
            bad = subprocess.run(
                [*cmd[:-1], str(self.root / "denied.wav"), *flags], capture_output=True, check=False
            )
            self.assertEqual(bad.returncode, 2)
            self.assertNotIn(b"Traceback", bad.stderr)
            self.assertFalse((self.root / "denied.wav").exists())

    def test_save_collision_preserves_takes(self):
        self.args.output = self.root / "late.wav"
        collision = self.root / "late.json"

        def late(jobs, folder):
            mock_infer(jobs, folder)
            collision.write_text("existing")

        with patch.object(neural, "infer", late), self.assertRaisesRegex(OSError, "kept in"):
            neural.export(self.args)
        self.assertEqual(collision.read_text(), "existing")
        self.assertFalse((self.root / "late.source.wav").exists())
        self.assertFalse(self.args.output.exists())
        self.assertEqual(len(list(self.root.glob(".v6-*/late.wav"))), 1)

    @unittest.skipUnless(shutil.which("ffmpeg") or find_spec("imageio_ffmpeg"), "needs FFmpeg")
    def test_v6_pairs(self):
        from compare import REVISED, compare

        clips = self.root / "neural"
        clips.mkdir()
        for name in REVISED:
            shutil.copyfile(self.source, clips / f"{name}_v6.source.wav")
            shutil.copyfile(self.path, clips / f"{name}_v6.json")
        folder = self.root / "comparison"
        compare(folder, seed=3, v6=self.root)
        lines = (folder / "key.txt").read_text().splitlines()
        self.assertEqual(len(lines), 2 * len(REVISED))
        for i, name in enumerate(REVISED):
            a, b = (line.split() for line in lines[2 * i : 2 * i + 2])
            self.assertEqual({a[1], b[1]}, {name + "_v5", name + "_v6"})
            self.assertLessEqual(abs(float(a[2]) - float(b[2])), 0.301)

    def test_air_modulation_portable(self):
        # Published gunshot. A fused initial multiply-add changed the Mac replay.
        values = air_modulation(np.random.default_rng(844), 500)
        self.assertEqual(float(values[-1]).hex(), "0x1.7fe9544265c81p-4")

    def test_body_and_paths(self):
        base = dict(self.p, start=0.1, end=0.45, stereo=True, air=0.1, paths=[[3, -10, 4000, 0.6]])
        for name in ("steel", "timber", "shell"):
            p = dict(base, material=name)
            y = neural.replay(p, self.source)
            np.testing.assert_array_equal(y, neural.replay(p, self.source))
            self.assertEqual(y.shape, (16800, 2))
            self.assertTrue(np.all(y[[0, -1]] == 0))
            self.assertGreater(np.std(y[:, 0] - y[:, 1]), 0.001)
            self.assertAlmostEqual(abs(y).max(), 10 ** (-4 / 20))
        self.assertFalse(np.allclose(y, neural.replay(base, self.source)))

    def test_roadside_pass(self):
        motion = {"closest_s": 0.22, "speed_mps": 28, "offset_m": 4, "width": 0.8}
        base = dict(self.p, start=0.1, end=0.55, fade_in_ms=75)
        p = dict(base, stereo=True, pass_by=motion)
        stereo = neural.replay(p, self.source)
        left, right = stereo.T
        self.assertGreater(np.linalg.norm(left[:8000]), np.linalg.norm(right[:8000]))
        self.assertGreater(np.linalg.norm(right[-8000:]), np.linalg.norm(left[-8000:]))
        backward = dict(motion, speed_mps=-28)
        np.testing.assert_array_equal(
            neural.replay(dict(p, pass_by=backward), self.source), stereo[:, ::-1]
        )
        mono = neural.replay(base, self.source)
        np.testing.assert_array_equal(neural.replay(dict(p, stereo=False), self.source), mono)
        # No second Doppler shift or change to the direct signal envelope.
        power = left**2 + right**2
        np.testing.assert_allclose(power / power.max(), (mono / abs(mono).max()) ** 2, atol=1e-12)
        self.assertLess(abs(mono[:240]).max(), abs(mono).max() * 0.03)
        for edit in [{"speed_mps": 0}, {"offset_m": -1}, {"closest_s": 0.5}, {"width": 1.1}]:
            with self.assertRaises(ValueError):
                validate(dict(p, pass_by={**motion, **edit}))

    def test_invalid_inputs(self):
        for edit in (
            {"model": "other"},
            {"seed": True},
            {"steps": 1.2},
            {"guidance": float("nan")},
            {"paths": [[0.02, -4, 600, 0]]},
            {"paths": [None]},
            {"pass_by": {}},
            {"fade_in_ms": -1},
            {"air": 2},
            {"source_sha256": "bad"},
            {"start": 0.7},
            {"seconds": 0.51},
            {"scratch": True},
            {"profile": "a"},
        ):
            with self.assertRaises(ValueError):
                validate(dict(self.p, **edit))
        data = bytearray(self.source.read_bytes())
        data[-1] ^= 1
        self.source.write_bytes(data)
        with self.assertRaisesRegex(ValueError, "does not match"):
            neural.replay(self.p, self.source)
        data[22] = 2
        self.source.write_bytes(data)
        with self.assertRaisesRegex(ValueError, "mono"):
            neural.replay(dict(self.p, source_sha256=hashlib.sha256(data).hexdigest()), self.source)

    def test_bundled_presets(self):
        for slug in (
            "hinge",
            "duck",
            "gunshot",
            "door",
            "mallard",
            "rifle",
            "car",
            "motorbike",
            "siren",
            "car_pass",
            "cruiser",
            "police_pass",
        ):
            p = json.loads((ROOT / "neural" / f"{slug}_v6.json").read_text())
            validate(p)
            self.assertIn("source_sha256", p)

    @unittest.skipUnless(shutil.which("ffmpeg") or find_spec("imageio_ffmpeg"), "needs FFmpeg")
    def test_library_and_tamper(self):
        sub = self.root / "neural"
        sub.mkdir()
        for f in self.root.glob("tap.*"):
            shutil.copyfile(f, sub / f.name)
        index = {"procedural": {}, "studio": {}, "neural": {"tap": "Tap"}}
        (self.root / "tracks.json").write_text(json.dumps(index))
        catalog(self.root, True)
        row = json.loads((self.root / "catalog.json").read_text())[0]
        self.assertEqual(row["source_sha256"], self.p["source_sha256"])
        self.assertTrue(row["source_wav"].endswith("tap.source.wav"))
        (sub / "tap.json").write_text(json.dumps(dict(self.p, peak_db=-10)))
        with self.assertRaisesRegex(ValueError, "does not reproduce"):
            catalog(self.root)
