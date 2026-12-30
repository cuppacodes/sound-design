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
    for key in ("seed", "duration", "rate", "peak_db", "loop"):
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
    print(f"{out}: {len(y)} frames at {rate} Hz, mono PCM16. Recipe: {sidecar}")
    if args.fivem:
        pack(args.fivem, [out], args.builder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="show built-in presets")
    show = commands.add_parser("show", help="print a preset or patch as JSON")
    show.add_argument("patch")
    render = commands.add_parser("render", help="write a WAV and replayable JSON recipe")
    render.add_argument("patch", help="preset or .json file")
    render.add_argument("-o", "--output", required=True, type=Path)
    render.add_argument("--seed", type=int)
    render.add_argument("--duration", type=float, help="length in seconds, 0.05 to 60")
    render.add_argument("--rate", type=int, choices=[44100, 48000])
    render.add_argument("--peak-db", type=float, help="sample peak in dBFS")
    render.add_argument("--loop", action=argparse.BooleanOptionalAction, default=None)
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
        elif args.action == "show":
            print(json.dumps(load_patch(args.patch), indent=2))
        elif args.action == "render":
            export(args)
        else:
            pack(args.folder, args.wavs, args.builder)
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
