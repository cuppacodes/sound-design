"""Build the cuppacodes audio library index locally. No upload or Git operations."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

REPO = "cuppacodes/audio-library"
BASE = f"https://raw.githubusercontent.com/{REPO}/main"
CC = "https://creativecommons.org/licenses/by/4.0/"
HEADER = "<!-- Generated from tracks.json by sound-design/scripts/library.py -->"
SOURCE = {
    "scenes": "V7 environments and events",
    "neural": "Local neural synthesis and scene processing",
    "procedural": "Procedural engine",
    "studio": "Sound plugin and editing",
}


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if not exe:
        try:
            from imageio_ffmpeg import get_ffmpeg_exe
        except ImportError as e:
            raise ValueError("install FFmpeg or imageio-ffmpeg to check previews") from e
        exe = get_ffmpeg_exe()
    return exe


def preview(wav, path):
    subprocess.run(
        [
            ffmpeg(),
            "-loglevel",
            "error",
            "-n",
            "-i",
            str(wav),
            "-map_metadata",
            "-1",
            "-codec:a",
            "libmp3lame",
            "-q:a",
            "2",
            str(path),
        ],
        check=True,
    )


def check_files(root, tracks):
    if not {"procedural", "studio"} <= tracks.keys() <= SOURCE.keys():
        raise ValueError("unexpected track groups")
    field_sources = set()
    for group in SOURCE:
        items = tracks.get(group, {})
        expected = set()
        for slug in items:
            if not re.fullmatch("[a-z][a-z0-9_]{0,31}", slug):
                raise ValueError(f"invalid library name: {slug}")
            expected.update([slug + ".wav", slug + ".mp3"])
            if group == "scenes":
                from foley.environments import source_path

                expected.add(slug + ".json")
                path = root / group / (slug + ".json")
                if path.is_symlink() or path.parent.is_symlink():
                    raise ValueError("linked scene recipe")
                p = json.loads(path.read_text(encoding="utf-8-sig"))
                for name in p.get("takes", {}):
                    source = source_path(root, name, p["version"])
                    if source.parent == root / group:
                        expected.add(source.name)
                    elif source.parent == root / "field":
                        field_sources.add(source.name)
                    elif name not in tracks.get("neural", {}):
                        raise ValueError("unknown V6 source")
            elif group == "procedural":
                expected.add(slug + ".json")
            elif group == "neural":
                expected.update((slug + ".json", slug + ".source.wav"))
        folder = root / group
        if folder.is_symlink():
            raise ValueError(f"linked track folder: {group}")
        if folder.exists():
            for f in folder.iterdir():
                if f.name not in expected or f.is_symlink() or not f.is_file():
                    raise ValueError(f"unlisted or linked file: {group}/{f.name}")
    folder = root / "field"
    if folder.is_symlink():
        raise ValueError("linked field folder")
    if folder.exists():
        for f in folder.iterdir():
            if f.is_symlink() or not f.is_file() or f.name not in field_sources | {"README.md"}:
                raise ValueError(f"unlisted or linked field source: {f.name}")


def check_preview(mp3, pcm, channels, rate):
    import numpy as np

    result = subprocess.run(
        [
            ffmpeg(),
            "-v",
            "error",
            "-xerror",
            "-f",
            "mp3",
            "-i",
            str(mp3),
            "-ar",
            str(rate),
            "-ac",
            str(channels),
            "-f",
            "f32le",
            "-",
        ],
        capture_output=True,
        check=False,
    )
    decoded = np.frombuffer(result.stdout, dtype="<f4")
    if (
        result.returncode
        or len(decoded) != len(pcm)
        or not np.isfinite(decoded).all()
        or not np.any(decoded)
        or not np.corrcoef(pcm, decoded)[0, 1] >= 0.9
    ):
        raise ValueError(f"unreadable or mismatched preview: {mp3.name}")


def catalog(root, encode=False):
    import numpy as np
    from foley.render import render

    tracks = json.loads((root / "tracks.json").read_text(encoding="utf-8-sig"))
    check_files(root, tracks)
    entries = []
    lines = [
        HEADER,
        "# Audio library",
        "",
        (
            "Download the WAV for editing or play the MP3. "
            "Use WAV for loops. "
            "Use the [JSON catalog](catalog.json) for direct URLs, format, duration and credit."
        ),
        "",
        "## Credit",
        "",
        (
            f"Audio and its accompanying recipes are offered under [CC BY 4.0]({CC}) "
            "by **cuppacodes** to the extent rights are held. See [LICENSE](LICENSE). "
            "Keep the credit and license link, link the original where practical, "
            "and describe any changes. Here is a sample credit for an edited clip."
        ),
        "",
        (
            f"> Door hinge by [cuppacodes](https://github.com/{REPO}/blob/main/studio/hinge.wav), "
            f"[CC BY 4.0]({CC}). Trimmed and pitch-shifted."
        ),
        "",
        (
            "The [synthesizer and sound-design skill](https://github.com/cuppacodes/sound-design) "
            "are available separately under GPLv3. The [FiveM builder]"
            "(https://github.com/cuppacodes/fivem-audiobuild) can package mono one-shots."
        ),
    ]
    for group, source in SOURCE.items():
        if group not in tracks:
            continue
        header = "V8 and V7 environments and events" if group == "scenes" else source
        lines.extend(["", f"## {header}", ""])
        if group == "scenes":
            lines.append(
                "Includes sudden gunfire, raised voices, screams and creature sounds. "
                "Start low. Download the library to [remix the scenes on CPU]"
                "(https://github.com/cuppacodes/sound-design/blob/main/references/environments.md). "
                "The recipes name each procedural layer and saved local MOSS source. "
                "[V8](https://github.com/cuppacodes/sound-design/blob/main/references/v8.md) "
                "also supports optional [CC0 recordings](field). Those sources remain CC0. "
                "CC BY applies to our original contributions. "
                "The catalog lists the source links and checksums. Loop the WAV, not the MP3."
            )
        elif group == "neural":
            lines.append(
                "V6 starts with a local [MOSS-SoundEffect v2](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0) "
                "generation from text. Download the JSON and its source WAV together. "
                "Recreate or edit the mix on CPU with the [V6 replay guide](https://github.com/cuppacodes/sound-design/blob/main/references/neural.md)."
            )
        elif group == "procedural":
            lines.append(
                "Render a recipe with `python scripts/synth.py render file.json -o take.wav` "
                "in the skill folder. For a moving FiveM emitter, remove each layer's `travel` "
                "(V3 uses `speed`, set it to zero) and render with `--mono`. "
                "V3 through V5 enforce scratch mode and need no profiles. The V2 car, bike, duck, "
                "hinge, gunshot and siren use spectral measurements of the corresponding "
                "[studio clips](studio) by cuppacodes. The engine synthesizes the tones and "
                "noise locally, then adds a physical model and spatial processing. "
                "Earlier mono recipes remain available below."
            )
        else:
            lines.append(
                "These earlier clips were generated with Sound, then edited. "
                "They are separate from the procedural renders."
            )
        lines.extend(
            [
                "",
                "| Sound | Duration | Channels | Listen | Download | Recipe |",
                "| --- | ---: | --- | --- | --- | --- |",
            ]
        )
        for slug, title in sorted(
            tracks[group].items(),
            key=lambda item: (
                not item[0].endswith("_v8"),
                not item[0].endswith("_v5"),
                not item[0].endswith("_v4"),
                not item[0].endswith("_v3"),
                not item[0].endswith("_v2"),
                item[0],
            ),
        ):
            base = f"{group}/{slug}"
            wav, mp3, recipe = [root / (base + ext) for ext in (".wav", ".mp3", ".json")]
            with wave.open(str(wav)) as w:
                rate, channels, frames = w.getframerate(), w.getnchannels(), w.getnframes()
                if (
                    not frames
                    or channels not in (1, 2)
                    or w.getsampwidth() != 2
                    or len(w.readframes(frames)) != 2 * channels * frames
                ):
                    raise ValueError(f"invalid audio in {wav}")
            raw = wav.read_bytes()
            if (
                len(raw) != 44 + frames * channels * 2
                or raw[12:16] != b"fmt "
                or raw[36:40] != b"data"
            ):
                raise ValueError(f"export a plain PCM WAV without metadata: {wav}")
            pcm = np.frombuffer(raw, dtype="<i2", offset=44)
            if not np.any(pcm):
                raise ValueError(f"empty audio: {wav}")
            row = {
                "id": base,
                "title": title,
                "source": source,
                "frames": frames,
                "rate": rate,
                "seconds": round(frames / rate, 6),
                "channels": channels,
                "wav": f"{BASE}/{base}.wav",
                "mp3": f"{BASE}/{base}.mp3",
                "sha256": hashlib.sha256(raw).hexdigest(),
                "license": CC,
                "credit": f"{title} by cuppacodes, CC BY 4.0 ({CC}) "
                f"https://github.com/{REPO}/blob/main/{base}.wav",
            }
            patch_link = "—"
            if group == "scenes":
                from foley.environments import RATE, source_path
                from foley.environments import render as scene
                from foley.field import CREDIT, LICENSE, origin

                p = json.loads(recipe.read_text(encoding="utf-8-sig"))
                mix, _ = scene(p, root)
                if rate != RATE or mix.shape != ((frames,) if channels == 1 else (frames, 2)):
                    raise ValueError(f"scene format mismatch: {recipe}")
                if np.max(np.abs(np.rint(mix.ravel() * 32767) - pcm)) > 1:
                    raise ValueError(f"scene recipe does not reproduce WAV: {recipe}")
                row.update(
                    recipe=f"{BASE}/{base}.json",
                    loop=p.get("loop", False),
                    sources={
                        name: {
                            "wav": f"{BASE}/{source_path(root, name, p['version']).relative_to(root).as_posix()}",
                            "sha256": info["source_sha256"],
                        }
                        for name, info in p.get("takes", {}).items()
                    },
                )
                if p["version"] == 8:
                    row["source"] = "V8 procedural scene"
                    for name, info in p.get("takes", {}).items():
                        if name.startswith("cc0_"):
                            row["sources"][name].update(
                                origin=origin(info["track"]),
                                license=info["license"],
                                credit=CREDIT,
                                original_sha256=info["original_sha256"],
                                start_frame=info["start_frame"],
                                frames=info["frames"],
                            )
                    if any(name.startswith("cc0_") for name in row["sources"]):
                        row["source"] = "V8 hybrid with CC0 field recordings"
                        row["credit"] = (
                            f"{title}. Original mix by cuppacodes, CC BY 4.0 ({CC}) "
                            f"https://github.com/{REPO}/blob/main/{base}.wav "
                            f"Field recordings from {CREDIT}, CC0 1.0 ({LICENSE})."
                        )
                    elif p.get("takes"):
                        row["source"] = "V8 layered scene with saved sources"
                patch_link = f"[JSON]({base}.json)"
            elif group == "procedural":
                p = json.loads(recipe.read_text(encoding="utf-8-sig"))
                if (
                    p.get("rate", 48000) != rate
                    or round(rate * p["duration"]) != frames
                    or channels != (2 if p.get("stereo") else 1)
                ):
                    raise ValueError(f"recipe does not match WAV format: {recipe}")
                # Permit a single PCM quantization step between different math libraries.
                _, mix, _ = render(p)
                if np.max(np.abs(np.rint(mix.ravel() * 32767) - pcm)) > 1:
                    raise ValueError(f"recipe does not reproduce WAV: {recipe}")
                row.update(recipe=f"{BASE}/{base}.json", loop=p.get("loop", False))
                if p.get("scratch"):
                    row["scratch"] = True
                references = set()
                for layer in p["layers"].values():
                    if "character" in layer:
                        references.add(layer["character"]["profile"])
                    if layer["source"] == "texture":
                        references.add(layer["profile"])
                if references:
                    if not references.issubset(tracks["studio"]):
                        raise ValueError(f"unlisted reference in {recipe.name}")
                    row["references"] = [f"studio/{name}" for name in sorted(references)]
                patch_link = f"[JSON]({base}.json)"
            elif group == "neural":
                from foley.neural import RATE, replay

                p = json.loads(recipe.read_text(encoding="utf-8-sig"))
                mix = replay(p, root / (base + ".source.wav"))
                if rate != RATE or len(mix) != frames or channels != (2 if mix.ndim == 2 else 1):
                    raise ValueError(f"V6 format mismatch: {recipe}")
                if np.max(np.abs(np.rint(mix.ravel() * 32767) - pcm)) > 1:
                    raise ValueError(f"V6 recipe does not reproduce WAV: {recipe}")
                row.update(
                    recipe=f"{BASE}/{base}.json",
                    source_wav=f"{BASE}/{base}.source.wav",
                    source_sha256=p["source_sha256"],
                    model=p["model"],
                    revision=p["revision"],
                    loop=False,
                )
                patch_link = f"[JSON]({base}.json) / [source]({row['source_wav']})"
            if encode and not mp3.exists():
                with tempfile.TemporaryDirectory(dir=root) as tmp:
                    temp = Path(tmp) / mp3.name
                    preview(wav, temp)
                    check_preview(temp, pcm, channels, rate)
                    temp.rename(mp3)
            else:
                if not mp3.is_file():
                    raise FileNotFoundError(f"missing preview: {mp3}")
                check_preview(mp3, pcm, channels, rate)
            loop = " · loop" if row.get("loop") else ""
            layout = "Mono" if channels == 1 else "Stereo"
            lines.append(
                f"| {title}{loop} | {frames / rate:.2f} s | {layout} | "
                f"[MP3]({row['mp3']}) | [WAV]({row['wav']}) | {patch_link} |"
            )
            entries.append(row)
    readme = root / "README.md"
    if readme.exists() and not readme.read_text(encoding="utf-8").startswith(HEADER):
        raise ValueError("README.md was not generated by this tool")
    readme.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (root / "catalog.json").write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    print(f"Indexed {len(entries)} tracks in {root}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--previews", action="store_true", help="encode missing MP3 files locally"
    )
    args = parser.parse_args()
    try:
        catalog(args.folder, args.previews)
    except ModuleNotFoundError as e:
        parser.error(f"missing {e.name}. Install requirements.txt in this Python environment")
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        EOFError,
        wave.Error,
        subprocess.SubprocessError,
    ) as e:
        parser.error(str(e))
