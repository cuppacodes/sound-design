"""Local text-to-effect generation and exact CPU replay of a saved dry take."""

import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from .dsp import unit
from .render import write_wav
from .scene import MODEL, RATE, REVISION, finish_scene, read_source, validate

SCRIPTS = Path(__file__).resolve().parents[1]
PRESETS = SCRIPTS.parent / "neural"


def recipe(args):
    if args.prompt is not None:
        p = {
            "model": MODEL,
            "revision": REVISION,
            "prompt": args.prompt,
            "seconds": args.seconds if args.seconds is not None else 4.0,
            "steps": 100,
            "guidance": 4,
            "seed": 1,
            "stereo": False,
        }
    else:
        if args.seconds is not None:
            raise ValueError(
                "--seconds is for free text. For an edited preset, change the recipe and trim points together."
            )
        path = (
            Path(args.recipe)
            if args.recipe.endswith(".json")
            else PRESETS / (args.recipe + ".json")
        )
        p = json.loads(path.read_text(encoding="utf-8-sig"))
    validate(p)
    if args.seed is not None:
        p["seed"] = args.seed
    if args.stereo is not None:
        p["stereo"] = args.stereo
    if args.source and (args.seed is not None or args.takes != 1 or not p.get("source_sha256")):
        raise ValueError("use --source with a saved recipe, no seed override and one take")
    if not 1 <= args.takes <= 12:
        raise ValueError("takes must be between 1 and 12")
    if p["seed"] + args.takes > 2**32:
        raise ValueError("seed range overflows")
    validate(p)
    return p


def infer(jobs, folder):
    from moss_setup import PYTHON, WEIGHTS, weights

    if not PYTHON.is_file() or not (WEIGHTS / "model_index.json").is_file():
        raise ValueError(
            "V6 model unavailable. See references/neural.md for setup or use --source with a saved V6 recipe."
        )
    weights()
    settings = [{k: p[k] for k in ("prompt", "seconds", "seed", "steps", "guidance")} for p in jobs]
    cmd = [
        str(PYTHON),
        "-I",
        "-B",
        "-W",
        "ignore::SyntaxWarning",
        str(SCRIPTS / "moss_worker.py"),
        str(WEIGHTS),
        str(folder),
    ]
    result = subprocess.run(cmd, input=json.dumps(settings).encode("utf8"), check=False)
    if result.returncode:
        raise ValueError(f"local generator exited with code {result.returncode}")


def replay(p, path):
    validate(p)
    if not path.is_file() or path.stat().st_size != 44 + 2 * round(RATE * p["seconds"]):
        raise ValueError("expected the original plain source WAV")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != p.get("source_sha256"):
        raise ValueError("source WAV does not match recipe")
    return finish_scene(p, read_source(path, p["seconds"]))


def export(args):
    original = recipe(args)
    out = args.output
    if out.suffix.lower() != ".wav":
        raise ValueError("choose a .wav output path")
    jobs = [dict(original, seed=original["seed"] + i) for i in range(args.takes)]
    outputs = (
        [out]
        if args.takes == 1
        else [out.with_name(f"{out.stem}_{i + 1:02}.wav") for i in range(args.takes)]
    )
    for target in outputs:
        for path in (target, target.with_suffix(".source.wav"), target.with_suffix(".json")):
            if path.exists() or path.is_symlink():
                raise FileExistsError(f"choose a new path: {path}")
    out.parent.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(dir=out.parent, prefix=".v6-"))
    created = []
    recover = False
    try:
        if args.source is None:
            infer(jobs, folder)
        for i, (job, target) in enumerate(zip(jobs, outputs)):
            saved = folder / target.name
            dry = saved.with_suffix(".source.wav")
            if args.source is not None:
                mix = replay(job, args.source)
                dry.write_bytes(args.source.read_bytes())
            else:
                x = np.load(folder / f"{i}.npy", allow_pickle=False)
                if x.ndim != 1 or not np.isfinite(x).all() or abs(x).max() < 1e-6:
                    raise ValueError("silent or invalid model output")
                write_wav(dry, RATE, 0.95 * unit(x.astype(float)))
                job["source_sha256"] = hashlib.sha256(dry.read_bytes()).hexdigest()
                mix = replay(job, dry)
            write_wav(saved, RATE, mix)
            saved.with_suffix(".json").write_text(
                json.dumps(job, indent=2, allow_nan=False) + chr(10), encoding="utf8"
            )
        for target in outputs:
            for dest in (target.with_suffix(".source.wav"), target.with_suffix(".json"), target):
                with dest.open("xb") as file:
                    created.append(dest)
                    file.write((folder / dest.name).read_bytes())
    except OSError as exc:
        # A full disk or late collision must not consume the only GPU takes.
        recover = args.source is None and any(folder.glob("*.npy"))
        for path in created:
            path.unlink(missing_ok=True)
        if recover:
            raise OSError(f"{exc}. Staged files and model takes kept in {folder}") from exc
        raise
    finally:
        if not recover:
            shutil.rmtree(folder)
    for target in outputs:
        print(f"{target} ({RATE} Hz, local V6)")
