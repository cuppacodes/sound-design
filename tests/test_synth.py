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
from foley.analysis import analyze
from foley.dsp import Clock
from foley.fivem import pack
from foley.render import render, write_wav
from foley.texture import load_profile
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

    def test_scratch_guard(self):
        forbidden = self.cli("render", "hinge", "--scratch", "-o", "bad.wav", success=False)
        self.assertIn("scratch mode", forbidden.stderr)
        self.assertFalse((self.root / "bad.wav").exists())
        for layer in (
            {"source": "texture", "profile": "absent"},
            {"source": "tone", "character": {"mix": 0}},
        ):
            with self.assertRaisesRegex(ValueError, "scratch mode"):
                render({"duration": 1, "scratch": True, "layers": {"illegal": layer}})
        self.cli("render", "rain", "--scratch", "-o", "rain.wav")
        self.assertTrue(load_patch(str(self.root / "rain.json"))["scratch"])

    def test_moving_echo(self):
        from foley.physical import horn

        def take(amount):
            c = Clock(48000, 48000, np.random.default_rng(44))
            return horn(c, speed=37, reflection=amount)

        dry = take(0)
        lag = round(0.074 * 48000)
        np.testing.assert_allclose((take(0.25) - dry)[lag:], dry[:-lag] * 0.25, atol=1e-10)

    def test_scratch_replay(self):
        from compare import EFFECTS, REVISED

        legacy = [f"{effect}_v{version}" for effect in EFFECTS for version in (3, 4)]
        for stem in legacy + [f"{effect}_v5" for effect in REVISED]:
            p = load_patch(stem)
            self.assertTrue(p["scratch"])
            p.update(rate=44100, stereo=True)
            with patch("foley.texture.load_profile", side_effect=AssertionError):
                y = render(p)[1]
                np.testing.assert_array_equal(y, render(p)[1])
                self.assertFalse(np.array_equal(y, render(dict(p, seed=8))[1]))

    def test_v5_pin_and_hardware(self):
        from foley.expressive import drag_joint, hardware

        c = Clock(48000, 96000, np.random.default_rng(42))
        self.assertFalse(drag_joint(c, motion=0.4).any())
        y = drag_joint(c, [[0, 0], [0.25, 0.78], [0.75, 0.78], [1, 0.02]])
        self.assertLess(np.max(abs(y[42000:62000])), 1e-8)
        self.assertGreater(np.std(y[:24000]), 0.01)
        self.assertGreater(np.std(y[-24000:]), 0.01)
        with self.assertRaises(ValueError):
            hardware(c, closing=1)
        p = load_patch("hinge_v5")
        _, _, parts = render(p, stems=True)
        self.assertEqual(parts.keys(), {"latch", "pin", "stop"})
        self.assertLess(np.max(abs(parts["stop"][:48000])), 1e-10)

    def test_v5_separate_gestures(self):
        from foley.expressive import discharge, mallard

        def clock():
            return Clock(48000, 48000, np.random.default_rng(77))

        base = mallard(clock())
        for edit in ({"turn": 0.63}, {"closure": 0.52}, {"size": 1.2}):
            self.assertGreater(np.std(base - mallard(clock(), **edit)), 0.01)
        with self.assertRaises(ValueError):
            mallard(clock(), turn=0.19)
        shot = discharge(clock(), echo=0)
        wet = discharge(clock(), echo=0.8)
        np.testing.assert_allclose(shot[:400], wet[:400], atol=1e-10)
        self.assertGreater(np.std(wet[12000:]), np.std(shot[12000:]) * 5)

    def test_v5_contact_and_return_timing(self):
        from foley.expressive import discharge, drag_joint

        def clock():
            return Clock(48000, 48000, np.random.default_rng(42))

        def contact(bind):
            x = drag_joint(clock(), [[0, 0], [1, 1]], bind=bind)
            energy = x**2
            return np.average(np.linspace(0, 1, len(x)), weights=energy)

        self.assertGreater(contact(0.76) - contact(0.24), 0.25)
        dry = discharge(clock(), echo=0)

        def first_echo(distance):
            delta = discharge(clock(), distance=distance) - dry
            return np.flatnonzero(abs(delta) > 1e-6)[0]

        self.assertAlmostEqual(first_echo(1.5) - first_echo(0.5), 0.0037 * 48000, delta=2)

    def test_physical_path(self):
        from foley.space import travel_path

        rate = 48000
        x = np.sin(2 * np.pi * 640 * np.arange(rate * 3) / rate)
        moving, pan = travel_path(x, rate, 36, 9, ground=0)
        reversed_y, opposite = travel_path(x, rate, -36, 9, ground=0)
        np.testing.assert_array_equal(moving, reversed_y)
        np.testing.assert_array_equal(pan, -opposite)
        crossing = 1.5 + (9 - np.hypot(9, 36 * 1.5)) / 343
        self.assertAlmostEqual(np.argmin(abs(pan)) / rate, crossing, places=4)

        # Count positive-going zero crossings well away from closest approach.
        def pitch(at):
            part = moving[int(rate * at) : int(rate * (at + 0.25))]
            return 4 * np.count_nonzero((part[1:] > 0) & (part[:-1] <= 0))

        self.assertGreater(pitch(0.2), 690)
        self.assertLess(pitch(2.4), 600)
        np.testing.assert_array_equal(travel_path(x, rate, 0, 9)[0], x)
        for change in ({"pan": 0}, {"speed": 30}, {"travel": None}):
            p = load_patch("siren_v4")
            p["layers"]["wail"].update(change)
            with self.assertRaisesRegex(ValueError, "travel"):
                render(p)

    def test_direction_and_ground(self):
        from foley.space import travel_path

        rate = 48000
        x = np.sin(2 * np.pi * 4300 * np.arange(rate * 2) / rate)
        front, _ = travel_path(x, rate, 32, 8, focus=1, ground=0)
        rear, _ = travel_path(x, rate, 32, 8, focus=-1, ground=0)
        self.assertGreater(np.std(front[:12000]), np.std(rear[:12000]))
        self.assertLess(np.std(front[-12000:]), np.std(rear[-12000:]))
        x[:] = 0
        x[0] = 1
        dry, _ = travel_path(x, rate, 32, 8, ground=0)
        wet, _ = travel_path(x, rate, 32, 8, ground=0.5)
        distance = np.hypot(8, 32 * (len(x) - 1) / rate / 2)
        delay = (np.hypot(distance, 2.4) - distance) * rate / 343
        self.assertAlmostEqual(np.flatnonzero(wet - dry)[0], np.ceil(delay))

    def test_firing_count(self):
        from foley.organic import cylinder_bank

        for bike, expected in [(False, 120), (True, 60)]:
            c = Clock(48000, 48000, np.random.default_rng(42))
            with (
                patch.object(c, "drift", return_value=np.zeros(c.n)),
                patch.object(c, "modes", wraps=c.modes) as modes,
            ):
                cylinder_bank(c, 1800, 0.5, bike=bike)
            # The intake force is the merged train before the body resonance.
            impulses = modes.call_args_list[-3].args[0]
            events = np.count_nonzero(np.diff((impulses > 0).astype(int), prepend=0) == 1)
            self.assertEqual(events, expected)

    def test_contact_and_breath(self):
        from foley.organic import bearing, waterfowl

        c = Clock(48000, 96000, np.random.default_rng(4))
        y = bearing(c, [[0, 0], [0.25, 0.48], [0.75, 0.48], [1, 0]])
        self.assertLess(abs(y[42000:62000]).max(), 1e-8)
        self.assertGreater(np.std(y[:24000]), 0.01)
        self.assertGreater(np.std(y[-24000:]), 0.01)
        self.assertFalse(waterfowl(c, pressure=0, hz=260, gape=0.5).any())
        with self.assertRaises(ValueError):
            bearing(c, 0, grain=0)

    def test_excess_path(self):
        from foley.organic import field_report

        def shot(path):
            return field_report(Clock(48000, 48000, np.random.default_rng(42)), path=path)

        delta = shot(34.3) - shot(68.6)
        self.assertLess(np.max(abs(delta[:4900])), 1e-10)
        self.assertGreater(np.std(delta[5200:9400]), 0.001)

    @unittest.skipUnless(shutil.which("ffmpeg") or find_spec("imageio_ffmpeg"), "needs FFmpeg")
    def test_blind_pairs(self):
        from compare import EFFECTS, compare

        dest = self.root / "blind"
        compare(dest, seed=19)
        rows = (dest / "key.txt").read_text().splitlines()
        self.assertEqual(len(rows), 2 * len(EFFECTS))
        self.assertEqual(sum("_v4" in row for row in rows[::2]), 3)
        for i, name in enumerate(EFFECTS):
            a, b = (line.split() for line in rows[i * 2 : i * 2 + 2])
            self.assertEqual({a[1], b[1]}, {name + "_v3", name + "_v4"})
            self.assertLessEqual(abs(float(a[2]) - float(b[2])), 0.301)
        with wave.open(str(dest / "pairs.wav")) as audio:
            self.assertEqual(audio.getparams()[:3], (2, 2, 48000))
        with self.assertRaises(FileExistsError):
            compare(dest)

    @unittest.skipUnless(shutil.which("ffmpeg") or find_spec("imageio_ffmpeg"), "needs FFmpeg")
    def test_v5_pairs(self):
        from compare import compare

        dest = self.root / "short"
        compare(dest, seed=89, v5=True)
        rows = (dest / "key.txt").read_text().splitlines()
        self.assertEqual(len(rows), 6)
        self.assertIn(sum("_v5" in row for row in rows[::2]), (1, 2))
        for i, name in enumerate(("hinge", "duck", "gunshot")):
            a, b = (line.split() for line in rows[i * 2 : i * 2 + 2])
            self.assertEqual({a[1], b[1]}, {name + "_v4", name + "_v5"})
            self.assertLessEqual(abs(float(a[2]) - float(b[2])), 0.301)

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

    def test_stereo_playback(self):
        for path in sorted((ROOT / "presets").glob("*.json")):
            with self.subTest(preset=path.stem):
                p = load_patch(path.stem)
                sr, y, stems = render(dict(p, stereo=True), stems=True)
                self.assertEqual(y.shape, (round(sr * p["duration"]), 2))
                np.testing.assert_allclose(sum(stems.values()), y, atol=1.0e-12)
                self.assertGreater(np.std(y[:, 0] - y[:, 1]), 0.001)
                self.assertGreater(np.std(y.mean(axis=1)), np.std(y) * 0.6)
                if p.get("loop"):
                    self.assertLess(np.max(abs(y[0] - y[-1])), 6 * np.std(np.diff(y, axis=0)))
                else:
                    self.assertFalse(y[[0, -1]].any())

    def test_approach_and_departure(self):
        p = load_patch("motorbike")
        _, y, _ = render(dict(p, stereo=True))
        left, right = np.std(y[: len(y) // 3], axis=0)
        self.assertGreater(left, 1.2 * right)
        left, right = np.std(y[-len(y) // 3 :], axis=0)
        self.assertGreater(right, 1.2 * left)

    def test_profile_measurement_and_replay(self):
        reference = self.root / "test.wav"
        rate = 44100
        x = 0.54 * np.sin(np.arange(rate) * 2 * np.pi * 440 / rate)
        write_wav(reference, rate, x)
        profile = analyze(reference, "pure", "siren", self.root)
        self.assertTrue(profile.exists())
        with self.assertRaises(FileExistsError):
            analyze(reference, "pure", "siren", self.root)
        with self.assertRaises(ValueError):
            analyze(reference, "../bad", "siren", self.root)
        with patch("foley.texture.PROFILES", self.root):
            load_profile.cache_clear()
            self.addCleanup(load_profile.cache_clear)
            # A local resynthesis needs neither the input WAV nor its original phase.
            reference.unlink()
            layer = {"source": "texture", "profile": "pure", "drift": 0, "noise_db": -26}
            p = {"duration": 0.84, "seed": 32, "layers": {"signal": layer}}
            sr, y, _ = render(p)
            np.testing.assert_array_equal(y, render(p)[1])
            self.assertFalse(np.array_equal(y, render(dict(p, seed=10))[1]))
            for duration, shift in ((0.5, 0), (1.6, 12)):
                p["duration"] = duration
                layer["bend"] = shift
                sr, y, _ = render(p)
                peak = np.argmax(abs(np.fft.rfft(y))) * sr / len(y)
                self.assertAlmostEqual(peak, 440 * 2 ** (shift / 12), delta=4)

    def test_profile_hinge_reversal(self):
        p = load_patch("hinge")
        pivot = p["layers"]["pivot"]
        pivot["angle"] = [[0, 0], [0.26, 0.78], [0.66, 0.78], [1, 0]]
        pivot.pop("amp")
        p["layers"] = {"pivot": pivot}
        p["duration"] = 2
        sr, y, _ = render(p)
        self.assertGreater(np.std(y[: sr // 2]), 0.02)
        self.assertLess(abs(y[sr : sr + sr // 4]).max(), 1.0e-5)
        self.assertGreater(np.std(y[-sr // 2 :]), 0.02)
        pivot["character"]["mix"] = 0
        physical = render(p)[1]
        pivot.pop("character")
        np.testing.assert_array_equal(physical, render(p)[1])

    def test_stereo_cli_and_builder_guard(self):
        self.cli("render", "duck", "-o", "duck.wav", "--stereo", "--set", "reed.character.bend=2")
        with wave.open(str(self.root / "duck.wav")) as audio:
            self.assertEqual(audio.getnchannels(), 2)
        self.cli("render", "duck.json", "-o", "wrong.wav", "--fivem", "demo", success=False)
        self.assertFalse((self.root / "wrong.wav").exists())
        self.cli("render", "duck.json", "-o", "mono.wav", "--mono")
        with wave.open(str(self.root / "mono.wav")) as audio:
            self.assertEqual(audio.getnchannels(), 1)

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
