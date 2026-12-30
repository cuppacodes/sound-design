#!/usr/bin/env python3
"""Render, inspect and package procedural sounds from the command line."""

import argparse
import json
import subprocess
import wave
import xml.etree.ElementTree as ET
from pathlib import Path

from foley.fivem import identifier, pack, tool_command

PRESETS = Path(__file__).resolve().parents[1] / "presets"


def load_patch(source):
    path = Path(source) if source.endswith(".json") else PRESETS / (source + ".json")
    if not path.is_file():
        raise ValueError(f"{source!r} is not a preset or JSON patch. Try 'list'")
    patch = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(patch, dict):
        raise TypeError("the patch must be a JSON object")
    return patch


def configure(args):
    patch = load_patch(args.patch)
    if args.scratch:
        patch["scratch"] = True
    for key in ("seed", "duration", "rate", "peak_db", "loop", "stereo"):
        value = getattr(args, key)
        if value is not None:
            patch[key] = value
    for change in args.set:
        key, sep, value = change.partition("=")
        layer, dot, field = key.partition(".")
        layers = patch.get("layers", {})
        if not (
            sep
            and dot
            and field
            and isinstance(layers, dict)
            and isinstance(layers.get(layer), dict)
        ):
            raise ValueError(f"expected existingLayer.parameter=JSON, got {change!r}")
        if field.startswith("character.") and isinstance(layers[layer].get("character"), dict):
            layers[layer]["character"][field.split(".", 1)[1]] = json.loads(value)
        else:
            layers[layer][field] = json.loads(value)
    return patch


def export(args):
    try:
        from foley.render import render, write_wav
    except ModuleNotFoundError as e:
        raise ValueError(
            f"missing {e.name}. Install requirements.txt in this Python environment"
        ) from e
    patch = configure(args)
    out = args.output
    if out.suffix.lower() != ".wav":
        raise ValueError("choose a .wav output path")
    if args.builder and not args.fivem:
        raise ValueError("--builder needs --fivem on a render")
    if args.fivem and patch.get("loop"):
        raise ValueError("FiveM export builds one-shots. Render a WAV loop separately")
    if args.fivem:
        if patch.get("stereo"):
            raise ValueError("use --mono to render a native FiveM one-shot")
        identifier(args.fivem.absolute().name)
        identifier(out.stem)
        tool_command(args.builder)
    sidecar = out.with_suffix(".json")
    stemdir = out.parent / (out.stem + "_stems")
    for path in [out, sidecar, stemdir if args.stems else None, args.fivem]:
        if path and path.exists():
            raise FileExistsError(f"choose a new path: {path}")
    rate, y, stems = render(patch, args.stems)
    write_wav(out, rate, y)
    with sidecar.open("x", encoding="utf-8") as f:
        json.dump(patch, f, indent=2, allow_nan=False)
        f.write("\n")
    for name, part in stems.items():
        write_wav(stemdir / (name + ".wav"), rate, part)
    layout = "mono" if y.ndim == 1 else "stereo"
    print(f"{out}: {len(y)} frames at {rate} Hz, {layout} PCM16. Recipe: {sidecar}")
    if args.fivem:
        pack(args.fivem, [out], args.builder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="show built-in presets")
    scene = commands.add_parser("scene", help="mix a V7 or V8 soundscape locally")
    scene.add_argument("recipe", help="preset or scene JSON")
    scene.add_argument("--library", type=Path, default=Path.home() / "audio-library")
    scene.add_argument("-o", "--output", type=Path, required=True)
    scene.add_argument("--seed", type=int)
    scene.add_argument("--target-lufs", type=float)
    scene.add_argument("--mono", action="store_true")
    scene.add_argument("--stems", action="store_true")
    probe = commands.add_parser("probe", help="measure WAV onsets, tails and activity as JSON")
    probe.add_argument("wavs", nargs="+", type=Path)
    rank = commands.add_parser("shortlist", help="screen dry takes for technical issues")
    rank.add_argument("takes", nargs="+", type=Path)
    rank.add_argument("--like", type=Path, help="favourite dry WAV of the same kind")
    neural = commands.add_parser(
        "neural", help="V6 local text-to-effect or replay of a saved dry take"
    )
    choice = neural.add_mutually_exclusive_group(required=True)
    choice.add_argument("--prompt", help="describe an original sound effect")
    choice.add_argument("--recipe", help="V6 preset or recipe JSON")
    neural.add_argument("-o", "--output", type=Path, required=True)
    neural.add_argument("--source", type=Path, help="replay a saved V6 source WAV without a GPU")
    neural.add_argument("--seed", type=int)
    neural.add_argument("--seconds", type=float)
    neural.add_argument("--takes", type=int, default=1)
    channels = neural.add_mutually_exclusive_group()
    channels.add_argument("--stereo", action="store_true", default=None)
    channels.add_argument("--mono", action="store_false", dest="stereo", default=None)
    analyze_cmd = commands.add_parser(
        "analyze", help="measure a permitted local effect for resynthesis"
    )
    analyze_cmd.add_argument("wav", type=Path)
    analyze_cmd.add_argument("name", help="new local profile identifier")
    analyze_cmd.add_argument(
        "--model",
        default="hinge",
        help="analysis settings from hinge, duck, car, motorbike, siren or gunshot",
    )
    show = commands.add_parser("show", help="print a preset or patch as JSON")
    show.add_argument("patch")
    render = commands.add_parser("render", help="write a WAV and replayable JSON recipe")
    render.add_argument(
        "--scratch", action="store_true", help="reject reference-dependent layers"
    )
    render.add_argument("patch", help="preset or .json file")
    render.add_argument("-o", "--output", required=True, type=Path)
    render.add_argument("--seed", type=int)
    render.add_argument("--duration", type=float, help="length in seconds, 0.05 to 60")
    render.add_argument("--rate", type=int, choices=[44100, 48000])
    render.add_argument("--peak-db", type=float, help="sample peak in dBFS")
    render.add_argument("--loop", action=argparse.BooleanOptionalAction, default=None)
    layout = render.add_mutually_exclusive_group()
    layout.add_argument(
        "--stereo", action="store_true", default=None, help="two-channel listening mix"
    )
    layout.add_argument(
        "--mono",
        action="store_false",
        dest="stereo",
        default=None,
        help="mono master for spatial playback",
    )
    render.add_argument("--set", action="append", default=[], metavar="LAYER.PARAM=JSON")
    render.add_argument("--stems", action="store_true", help="also save individual layer WAVs")
    render.add_argument("--fivem", type=Path, help="also build a new one-shot resource folder")
    build = commands.add_parser("pack", help="pack one or more mono WAVs into a FiveM resource")
    build.add_argument("folder", type=Path)
    build.add_argument("wavs", type=Path, nargs="+")
    for command in [render, build]:
        command.add_argument("--builder", help="trusted fivem-audiobuild executable or DLL")
    args = parser.parse_args()
    try:
        if args.action == "list":
            for p in sorted(PRESETS.glob("*.json")):
                data = load_patch(p.stem)
                print(
                    f"{p.stem:12} {data['duration']:5.2f}s  "
                    f"{'loop' if data.get('loop') else 'shot'}  {', '.join(data['layers'])}"
                )
            for path in sorted((PRESETS.parent / "neural").glob("*.json")):
                print(f"{path.stem:12} V6    neural --recipe {path.stem}")
            for path in sorted((PRESETS.parent / "scenes").glob("*.json")):
                version = json.loads(path.read_text(encoding="utf-8-sig"))["version"]
                print(f"{path.stem:20} V{version}    scene {path.stem}")
        elif args.action == "scene":
            from foley.environments import export as export_scene

            export_scene(args)
        elif args.action == "probe":
            from foley.probe import read

            print(json.dumps({str(path): read(path) for path in args.wavs}, indent=2))
        elif args.action == "shortlist":
            from foley.audition import shortlist

            print(json.dumps(shortlist(args.takes, args.like), indent=2))
        elif args.action == "neural":
            from foley.neural import export as export_neural

            export_neural(args)
        elif args.action == "analyze":
            try:
                from foley.analysis import analyze
                from foley.texture import PROFILES
            except ModuleNotFoundError as e:
                raise ValueError(f"missing {e.name}. Install requirements.txt") from e
            print(analyze(args.wav, args.name, args.model, PROFILES))
        elif args.action == "show":
            print(json.dumps(load_patch(args.patch), indent=2))
        elif args.action == "render":
            export(args)
        else:
            pack(args.folder, args.wavs, args.builder)
    except ModuleNotFoundError as e:
        parser.error(f"missing {e.name}. Install requirements.txt")
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        EOFError,
        wave.Error,
        ET.ParseError,
        subprocess.TimeoutExpired,
    ) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
