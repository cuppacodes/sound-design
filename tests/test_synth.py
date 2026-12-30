"""Black-box CLI and signal tests. Run with python -m unittest discover -s tests."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "synth.py"
sys.path.insert(0, str(SCRIPT.parent))
from foley.dsp import Clock
from foley.fivem import pack
from foley.render import render, write_wav
from library import catalog
from synth import load_patch


class SynthTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0 if success else 2, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result

    def test_all_presets(self):
        for file in sorted((ROOT / "presets").glob("*.json")):
            with self.subTest(preset=file.stem):
                p = load_patch(file.stem)
                sr, mix, stems = render(p, stems=True)
                self.assertEqual(len(mix), round(p["duration"] * sr))
                self.assertTrue(np.all(np.isfinite(mix)))
                self.assertAlmostEqual(20 * np.log10(abs(mix).max()), p["peak_db"])
                self.assertGreater(np.std(mix), 0.003)
                np.testing.assert_allclose(sum(stems.values()), mix, atol=1e-12)
                if p["loop"]:
                    self.assertLess(abs(mix[0] - mix[-1]), 6 * np.std(np.diff(mix)))
                    self.assertGreater(np.std(mix[: sr // 20]), 0.005)
                else:
                    self.assertEqual((mix[0], mix[-1]), (0, 0))
                out = self.root / file.with_suffix(".wav").name
                write_wav(out, sr, mix)
                b = out.read_bytes()
                self.assertEqual(b[12:20], b"fmt \x10\x00\x00\x00")
                self.assertEqual(b[36:40], b"data")
                self.assertEqual(len(b), len(mix) * 2 + 44)
                with wave.open(str(out)) as w:
                    self.assertEqual(w.getparams()[:4], (1, 2, sr, len(mix)))

    def test_editable_take(self):
        self.cli(
            "render",
            "hinge",
            "-o",
            "take.wav",
            "--stems",
            "--set",
            "pivot.wear=0.25",
            "--duration",
            "1.5",
            "--seed",
            "73",
            "--rate",
            "44100",
        )
        self.cli("render", "take.json", "-o", "copy.wav")
        self.assertEqual(
            (self.root / "copy.wav").read_bytes(), (self.root / "take.wav").read_bytes()
        )
        self.assertEqual(len(list((self.root / "take_stems").glob("*.wav"))), 2)
        p = json.loads((self.root / "take.json").read_text())
        self.assertEqual(p["layers"]["pivot"]["wear"], 0.25)
        self.assertEqual(render(p)[1].shape, (66150,))
        p["seed"] += 1
        self.assertFalse(np.array_equal(render(p)[1], render(dict(p, seed=73))[1]))

    @unittest.skipUnless(shutil.which("ffmpeg") or find_spec("imageio_ffmpeg"), "needs FFmpeg")
    def test_library_links_and_recipe_checks(self):
        clip = self.root / "procedural"
        clip.mkdir()
        (self.root / "tracks.json").write_text(
            json.dumps({"procedural": {"tap": "Tap"}, "studio": {}}), encoding="utf-8"
        )
        p = load_patch("metal")
        rate, y, _ = render(p)
        write_wav(clip / "tap.wav", rate, y)
        recipe = clip / "tap.json"
        recipe.write_text(json.dumps(p), encoding="utf-8")
        with self.assertRaises(FileNotFoundError):
            catalog(self.root)
        private = clip / "private_take.wav"
        private.write_bytes(b"unlisted")
        with self.assertRaisesRegex(ValueError, "unlisted"):
            catalog(self.root)
        private.unlink()
        mp3 = clip / "tap.mp3"
        mp3.write_bytes(b"broken")
        with self.assertRaisesRegex(ValueError, "preview"):
            catalog(self.root, encode=True)
        mp3.unlink()
        catalog(self.root, encode=True)
        index = json.loads((self.root / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(len(index), 1)
        self.assertEqual(index[0]["frames"], len(y))
        self.assertIn("CC BY 4.0", index[0]["credit"])
        self.assertTrue(index[0]["recipe"].endswith("/procedural/tap.json"))
        recipe.write_text(json.dumps(dict(p, seed=2)), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "recipe"):
            catalog(self.root)
        wav = clip / "tap.wav"
        wav.write_bytes(wav.read_bytes() + b"metadata")
        with self.assertRaisesRegex(ValueError, "metadata"):
            catalog(self.root)

    def test_library_cli_error(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT.with_name("library.py")), str(self.root)],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("tracks.json", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_no_overwrites(self):
        out = self.root / "keep.wav"
        out.write_bytes(b"existing")
        self.cli("render", "hinge", "-o", out, success=False)
        self.assertEqual(out.read_bytes(), b"existing")

    def test_pitch_and_modulation(self):
        tone = {
            "source": "tone",
            "hz": [[0, 300], [0.4, 300], [0.6, 900], [1, 900]],
            "am_hz": 12,
            "am_depth": 0.6,
        }
        sr, y, _ = render({"duration": 1, "layers": {"osc": tone}})

        def dominant(segment):
            return np.argmax(abs(np.fft.rfft(segment))) * sr / len(segment)

        self.assertAlmostEqual(dominant(y[: sr // 3]), 300, delta=3)
        self.assertAlmostEqual(dominant(y[-sr // 3 :]), 900, delta=3)
        tone.update(hz=420, fm_hz=110, fm_depth=75)
        z = render({"duration": 1, "layers": {"osc": tone}})[1]
        spectrum = abs(np.fft.rfft(z))
        self.assertGreater(spectrum[530], spectrum[420] * 0.1)
        self.assertGreater(spectrum[432], spectrum[420] * 0.1)

    def test_stopped_hinge(self):
        angle = [[0, 0], [0.28, 0.6], [0.7, 0.6], [1, 0]]
        p = {"duration": 2, "layers": {"pivot": {"source": "hinge", "angle": angle}}}
        sr, y, _ = render(p)
        self.assertGreater(abs(y[: sr // 2]).max(), 0.1)
        self.assertGreater(abs(y[-sr // 2 :]).max(), 0.1)
        self.assertLess(abs(y[sr : sr + sr // 4]).max(), 1.0e-5)

    def test_resonance(self):
        c = Clock(48000, 48000, np.random.default_rng(1))
        pulse = np.zeros(c.n)
        pulse[0] = 1
        response = c.modes(pulse, [(500, 0.3, 1)])
        self.assertAlmostEqual(response[14424] / response[24], 0.001, places=7)

    def test_invalid_inputs(self):
        for setting in (
            {"duration": float("inf")},
            {"rate": 8000},
            {"seed": -1},
            {"layers": {"lead": {"source": "tone", "hz": [[0.4, 440], [0.2, 330]]}}},
            {"layers": {"../bad": {"source": "tone", "hz": 440}}},
            {"layers": {"a": {"source": "hinge", "angle": 0}}},
            {"layers": {"a": {"source": "noise", "high": 999999}}},
            {"layers": {"a": {"source": "noise", "typo": 1}}},
        ):
            with self.assertRaises(ValueError):
                render(dict(load_patch("hinge"), **setting))
        self.cli("render", "rain", "-o", "bad.wav", "--fivem", "pack", success=False)
        self.cli("render", "hinge", "-o", "bad.wav", "--fivem", "Bad-name", success=False)
        self.cli(
            "render",
            "hinge",
            "-o",
            "bad.wav",
            "--fivem",
            "pack",
            "--builder",
            "absent.dll",
            success=False,
        )
        self.assertFalse((self.root / "bad.wav").exists())

    def test_failed_build_does_not_publish(self):
        file = self.root / "door.wav"
        write_wav(file, 48000, render(load_patch("hinge"))[1])
        fail = subprocess.CompletedProcess([], 1, stderr="simulated builder failure")
        with (
            patch("foley.fivem.subprocess.run", return_value=fail),
            self.assertRaisesRegex(ValueError, "simulated"),
        ):
            pack(self.root / "demo", [file], sys.executable)
        self.assertEqual(list(self.root.iterdir()), [file])

    @unittest.skipUnless(
        os.environ.get("FIVEM_AUDIOBUILD"), "set FIVEM_AUDIOBUILD for binary round trip"
    )
    def test_fivem(self):
        self.cli("render", "hinge", "-o", "door.wav", "--fivem", "doors")
        self.cli("render", "duck", "-o", "call.wav", "--rate", "44100")
        self.cli("pack", "sounds", "door.wav", "call.wav")
        self.assertTrue((self.root / "sounds/sfx/dlc_sounds/sounds.awc").is_file())
        self.assertTrue((self.root / "sounds/audio/sounds_sounds.dat54.rel").is_file())
        manifest = (self.root / "sounds/fxmanifest.lua").read_text()
        self.assertIn("'audio/sounds_sounds.dat'", manifest)
        self.cli("pack", "sounds", "call.wav", success=False)
        self.cli("pack", "twice", "door.wav", "door.wav", success=False)
        self.cli("pack", "bad-name", "door.wav", success=False)
        self.assertFalse((self.root / "bad-name").exists())


if __name__ == "__main__":
    unittest.main()
