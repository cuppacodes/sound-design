"""V7 needs no model or external library for these tests."""

import copy
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
import wave
from importlib.util import find_spec
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from foley.ambience import SURFACES
from foley.audition import inspect, shortlist
from foley.environments import (
    PLACES,
    RATE,
    export,
    integrated,
    peak,
    perspective,
    render,
    source_path,
)
from foley.render import write_wav
from foley.scene import MODEL, REVISION
from library import catalog


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.scene = {
            "version": 7,
            "seed": 747,
            "seconds": 1,
            "place": "room",
            "layers": {"bed": {"source": "rumble", "gain_db": -10}},
        }

    def test_loop_seed_seam_mono_and_stems(self):
        p = dict(self.scene, loop=True)
        a, parts = render(p, self.root, stems=True)
        b, _ = render(p, self.root)
        self.assertEqual(a.shape, (RATE, 2))
        np.testing.assert_array_equal(a, b)
        np.testing.assert_allclose(a, sum(parts.values()), atol=1e-12)
        self.assertLess(abs(a[0] - a[-1]).max(), 4 * np.std(np.diff(a, axis=0)))
        self.assertTrue(abs(a[:100]).max() > 0.01)
        mono, _ = render(p, self.root, mono=True)
        np.testing.assert_allclose(a.mean(axis=1), mono, atol=1e-12)
        changed, _ = render(dict(p, seed=748), self.root)
        self.assertFalse(np.allclose(a, changed))

    def test_k_weighting_peak_and_gain(self):
        tone = np.sin(np.arange(RATE) * (2 * np.pi * 1000 / RATE))
        self.assertAlmostEqual(integrated(tone), -3.0, delta=0.1)
        full, _ = render(dict(self.scene, target_lufs=-26), self.root)
        self.assertAlmostEqual(integrated(full), -26, delta=0.05)
        loud, _ = render(dict(self.scene, master_db=42), self.root)
        self.assertLessEqual(peak(loud), 10 ** (-1.5 / 20) + 1e-8)
        self.assertLess(np.max(abs(loud[0])), 1e-9)
        self.assertLess(np.max(abs(loud[-1])), 1e-9)

    def test_wall_and_range(self):
        pressure = np.random.default_rng(1).normal(size=RATE)
        near, n_room = perspective(pressure, 2, False)
        far, f_room = perspective(pressure, 180, False)
        walled, _ = perspective(pressure, 2, True)
        self.assertLess(np.std(far), np.std(near) / 3)
        self.assertGreater(np.std(f_room) / np.std(far), np.std(n_room) / np.std(near))

        def top(x):
            f, p = signal.welch(x, RATE, nperseg=2048)
            return p[f > 3000].sum() / p.sum()

        self.assertLess(top(walled), top(near) / 20)
        self.assertLess(top(far), top(near))

    def test_driver_order_and_documented_example(self):
        guide = (ROOT / "references/environments.md").read_text(encoding="utf-8")
        p = json.loads(guide.split("```json")[1].split("```")[0])
        p["layers"]["growl"] = {"source": "throat", "follow": "feet", "gain_db": -14}
        y, parts = render(p, self.root, stems=True)
        self.assertAlmostEqual(integrated(y), -25, delta=0.1)
        self.assertFalse(parts["growl"][:6000].any())
        self.assertGreater(abs(parts["growl"]).max(), 0.001)
        p["layers"]["growl"]["follow"] = "missing"
        with self.assertRaisesRegex(ValueError, "must follow"):
            render(p, self.root)

    def test_timeline_and_sources(self):
        path = source_path(self.root, "test_take")
        x = np.sin(np.arange(RATE) * 0.1) * 0.4
        write_wav(path, RATE, x)
        spec = {
            "model": MODEL,
            "revision": REVISION,
            "prompt": "test",
            "seconds": 1,
            "seed": 1,
            "steps": 1,
            "guidance": 4,
            "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        p = dict(
            self.scene,
            takes={"test_take": spec},
            layers={
                "event": {
                    "source": "test_take",
                    "trim": 0.1,
                    "at": 0.2,
                    "duration": 0.5,
                    "semitones": 3,
                    "pan": -0.9,
                }
            },
        )
        a, parts = render(p, self.root, stems=True)
        self.assertFalse(a[: int(RATE * 0.2)].any())
        self.assertGreater(np.std(a[:, 0]), np.std(a[:, 1]))
        self.assertGreater(np.std(parts["room_return"][-12000:]), 1e-6)
        np.testing.assert_allclose(a, sum(parts.values()), atol=1e-12)
        with self.assertRaises(ValueError):
            render(dict(p, loop=True), self.root)
        p["layers"]["event"]["trim"] = 0.7
        with self.assertRaisesRegex(ValueError, "shorten"):
            render(p, self.root)
        spec["source_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "source mismatch"):
            render(p, self.root)

    def test_controls_and_surface(self):
        controls = {
            "cylinder_bank": {"rpm": [[0, 900], [1, 2000]], "load": 0.55},
            "drag_joint": {"motion": [[0, 0], [1, 1]]},
            "rain": {},
            "rotor": {},
            "turbine": {},
            "bridge": {},
        }
        for source, params in controls.items():
            settings = {"source": source, "controls": params}
            if source == "rotor":
                settings["travel"] = {"speed": -18, "offset": 15}
            a, _ = render(dict(self.scene, layers={"event": settings}), self.root)
            self.assertTrue(np.isfinite(a).all() and abs(a).max() > 0.05)
        for material in SURFACES:
            p = dict(
                self.scene,
                layers={
                    "hit": {
                        "source": "contact",
                        "controls": {"material": material, "hits": [[0.13, 1], [0.59, 0.65]]},
                    }
                },
            )
            a, _ = render(p, self.root)
            self.assertLess(abs(a[:4800]).max(), 1e-9)
            self.assertGreater(abs(a[6000:7680]).max(), 0.05)

    def test_presets_and_dangerous_fields(self):
        for path in (ROOT / "scenes").glob("*.json"):
            p = json.loads(path.read_text(encoding="utf-8"))
            self.assertIn(p["version"], (7, 8))
            self.assertTrue(path.stem.endswith(f"_v{p['version']}"))
            self.assertIn(p["place"], PLACES)
            if not p.get("takes"):
                self.assertEqual(len(render(p, self.root)[0]), round(p["seconds"] * RATE))
        for bad in [
            {"typo": 1},
            {"target_lufs": -24, "master_db": 0},
            {"seed": -1},
            {"loop": "yes"},
            {"seconds": float("nan")},
            {"place": "void"},
        ]:
            with self.assertRaises(ValueError):
                render(dict(self.scene, **bad), self.root)
        for bad in [{"at": 0.9, "duration": 0.4}, {"wall": 1}, {"pan": 2}, {"fade": 1}]:
            p = copy.deepcopy(self.scene)
            p["layers"]["bed"].update(bad)
            with self.assertRaises(ValueError):
                render(p, self.root)
        with self.assertRaises(ValueError):
            source_path(self.root, "../other")

    def test_screening(self):
        self.assertEqual(inspect(np.zeros(RATE))["score"], 0)
        self.assertIn("flat peak", inspect(np.ones(RATE))["flags"])
        paths = [self.root / f"{i}.wav" for i in range(2)]
        for i, path in enumerate(paths):
            x = np.sin((0.07 + i) * np.arange(RATE)) * np.hanning(RATE)
            write_wav(path, RATE, 0.8 * x)
        self.assertEqual(shortlist(paths, paths[1])[0]["path"], str(paths[1]))

    def test_export_recovery_and_mono_replay(self):
        source = self.root / "example.json"
        source.write_text(json.dumps(self.scene))
        out = self.root / "fold.wav"
        args = SimpleNamespace(
            recipe=str(source),
            library=self.root,
            output=out,
            seed=None,
            target_lufs=None,
            mono=True,
            stems=True,
        )
        write = wave.Wave_write.writeframes

        def fail_on_stem(handle, data):
            if out.with_suffix(".stems").exists():
                raise OSError("disk full")
            return write(handle, data)

        with (
            patch.object(wave.Wave_write, "writeframes", fail_on_stem),
            self.assertRaisesRegex(OSError, "disk full"),
        ):
            export(args)
        self.assertEqual(list(self.root.iterdir()), [source])
        export(args)
        saved = json.loads(out.with_suffix(".json").read_text())
        self.assertTrue(saved["mono"])
        mono, _ = render(saved, self.root)
        expected = out.read_bytes()
        self.assertEqual(mono.ndim, 1)
        self.assertEqual(np.rint(mono * 32767).astype("<i2").tobytes(), expected[44:])
        with self.assertRaises(FileExistsError):
            export(args)
        self.assertEqual(out.read_bytes(), expected)

    def test_sub_pcm_gain(self):
        self.scene["layers"]["bed"]["gain_db"] = -96
        self.scene["master_db"] = -60
        with self.assertRaisesRegex(ValueError, "PCM16"):
            render(self.scene, self.root)

    @unittest.skipUnless(shutil.which("ffmpeg") or find_spec("imageio_ffmpeg"), "needs FFmpeg")
    def test_mono_scene_catalog_and_integrity(self):
        source = source_path(self.root, "brakes")
        x = np.sin(np.arange(RATE) * 0.1) * np.hanning(RATE) * 0.4
        write_wav(source, RATE, x)
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        p = self.scene
        p["takes"] = {
            "brakes": {
                "model": MODEL,
                "revision": REVISION,
                "prompt": "test",
                "seconds": 1,
                "seed": 3,
                "steps": 1,
                "guidance": 4,
                "source_sha256": digest,
            }
        }
        p["mono"] = True
        p["layers"]["train"] = {"source": "brakes", "wall": True}
        y, _ = render(p, self.root)
        tracks = {"procedural": {}, "studio": {}, "scenes": {"platform": "Train"}}
        (self.root / "tracks.json").write_text(json.dumps(tracks))
        recipe = self.root / "scenes/platform.json"
        recipe.write_text(json.dumps(p))
        write_wav(recipe.with_suffix(".wav"), RATE, y)
        catalog(self.root, encode=True)
        row = json.loads((self.root / "catalog.json").read_text(encoding="utf-8"))[0]
        self.assertEqual(row["channels"], 1)
        self.assertEqual(row["sources"]["brakes"]["sha256"], digest)
        self.assertTrue(row["sources"]["brakes"]["wav"].endswith("/scenes/brakes.source.wav"))
        p["mono"] = False
        recipe.write_text(json.dumps(p))
        with self.assertRaisesRegex(ValueError, "format mismatch"):
            catalog(self.root)
        source.write_bytes(source.read_bytes()[:-2] + bytes([1, 1]))
        with self.assertRaisesRegex(ValueError, "source mismatch"):
            catalog(self.root)
