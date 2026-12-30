# Offline sound effects

Run from the skill folder or use the absolute path to `scripts/synth.py`. Relative outputs follow the caller's working directory. Render into the project or a fresh folder. No files are overwritten. Inspect and audition before sharing.

## Setup

Python 3.10+ with NumPy and SciPy is enough. Prefer an existing environment with both packages. Otherwise create a virtual environment and use its Python for subsequent commands. On Windows the interpreter is `.venv/Scripts/python.exe`. On macOS or Linux it is `.venv/bin/python`.

```sh
python -m venv .venv
# After activating the environment
python -m pip install -r requirements.txt
python scripts/synth.py list
python scripts/synth.py show hinge
python scripts/synth.py render hinge -o out/door.wav --stems
python scripts/synth.py render out/door.json -o out/cabinet.wav --duration 0.87 --set pivot.scale=1.28
python scripts/synth.py render car -o out/engine.wav --set motor.cylinders=6 --seed 45
python scripts/synth.py render rain -o out/roof.wav --duration 12 --set shower.roof=0.76
```

Every render saves a JSON patch of the effective settings alongside the WAV. Reuse it as the next input. Keep the same seed and layer names to compare edits. Use a new seed for another take. The seed affects stochastic elements only. For bit comparisons use the same code, dependencies and machine. Save the original master for exact reuse.

## Choose a model

| Preset | Main controls and limits |
|---|---|
| [hinge](../presets/hinge.json) | Edit `pivot.angle` to pause or reverse. The catch follows `wear` in normalized travel. `width` controls its spread, `roughness` controls slip jitter and `scale` multiplies resonant frequencies. The separate `wood` layer is a timed panel contact. Remove or retime it when changing the start. |
| [car](../presets/car.json), [motorbike](../presets/motorbike.json) | Supply independent `motor.rpm` and `motor.load` curves. Four-stroke pulse model, `cylinders` 1–16, `growl` 0–1, `exhaust` frequency multiplier 0.5–3. The bike includes a pass-by gesture. For a moving emitter remove the baked movement first. These are rendered cues, not GTA engine grains. |
| [siren](../presets/siren.json) | Shape the sweep with `horn.hz`. `partials` controls harmonic amplitudes. Use `vibrato_hz`, `vibrato_cents`, `fm_hz` and `fm_depth` in Hz for additional motion. |
| [duck](../presets/duck.json), [vowel](../presets/vowel.json) | `pitch` is the fundamental. Shape `formants` with [center Hz, bandwidth Hz, gain] triples. Set `breath` and `rasp` from 0 to 1. `vibrato` is fractional depth. For words or a specific performance use a suitable voice source. |
| [metal](../presets/metal.json) | Tune `plate.hits` as [time fraction, strength] pairs and `modes` as [Hz, seconds to decay 60 dB, gain]. `hardness` controls contact duration. |
| [gunshot](../presets/gunshot.json) | Designed sound effect with a fast crack, body, reflections and action. Set `blast.weight` from 0.3 to 2 and `blast.space` from 0 to 1. Leave time for decay. |
| [wind](../presets/wind.json), [rain](../presets/rain.json) | Filtered noise, gusts and droplets. `gust_hz` sets random motion rate and `depth` its magnitude. `density` is the average drops per second. `roof` adjusts the distinct taps. Both are WAV loops. |

## Build your own patch

Start with a saved recipe. JSON numbers are literal. Use arrays of [time fraction, value] pairs for automation, with strictly increasing times from 0 to 1. Curves interpolate linearly and hold their endpoints. Times are local to the layer. For instance, setting `angle` to `[[0,0],[0.4,0.7],[0.6,0.7],[1,0]]` opens to 70%, pauses, then returns. For a reversing hinge, keep the wear angle fixed.

```json
{
  "duration": 0.7,
  "seed": 3,
  "layers": {
    "snap": {"source":"noise", "low":700, "high":8400, "end":0.12,
             "amp":[[0,0],[0.09,1],[0.4,0.08],[1,0]]},
    "ring": {"source":"tone", "hz":[[0,880],[0.2,843],[1,837]],
             "partials":[1,0.35,0.12], "gain_db":-9,
             "amp":[[0,0],[0.01,1],[0.15,0.24],[0.6,0.02],[1,0]]}
  }
}
```

- A patch has `duration` in seconds (0.05–60), `rate` (44100 or 48000), `seed` (unsigned 32-bit), `peak_db` (sample peak, −60 to −0.5), `fade_ms`, `loop` and up to 32 named `layers`. Only duration and layers are required. Rate defaults to 48000, seed to 1, peak to −4, fade to 6 ms and loop to false.
- A layer takes a `source` of `tone`, `noise`, `impact`, `hinge`, `engine`, `voice`, `report` or `rain`. Name layers with lowercase letters, then lowercase letters, digits or underscores. Use `start` and `end` for their region of the full render, `amp` for a level or curve, `gain_db` for balance, `low` and `high` for band edges in Hz, `am_hz` and `am_depth` for tremolo. Pitch, RPM, load, angle, FM depth and amplitude accept curves. Adjust `peak_db` for overall output level.
- Use `--set layer.parameter=JSON` for small edits. For curves, editing the JSON file avoids shell escaping. With `--stems` the layer files use the mix gain, so their sum matches the mix within PCM rounding. The renderer rejects a stem that would clip.
- `--loop` renders extra material and overlaps the ends at equal power. This preserves the requested frame count. Use it for noise textures and check several wraps. It does not phase-lock pitched oscillators. `--no-loop` gives a faded one-shot. MP3 may add padding. Use WAV for loops.
- Check `python -m unittest discover -s tests -v`. Set `FIVEM_AUDIOBUILD` before this command to include the real binary round trip.

## FiveM export

Build [fivem-audiobuild](https://github.com/cuppacodes/fivem-audiobuild) with the pinned CodeWalker revision. Use a version with `checkstreams`. Set `FIVEM_AUDIOBUILD` to the built DLL or executable or pass `--builder PATH`. The command also checks the system path and `~/.local/share/fivem-audiobuild/audiobuild.dll`. The DLL requires the .NET 8 runtime. Keep its dependencies beside it.

```sh
python scripts/synth.py render hinge -o out/creak.wav --fivem build/doors
python scripts/synth.py render metal -o out/tap.wav
python scripts/synth.py pack build/props out/creak.wav out/tap.wav
```

A new resource directory contains the manifest, AWC and Dat54. Use valid lowercase identifiers for the folder and WAV stems, starting with a letter and up to 32 characters. The resource folder names the bank. For the second example, request `DLC_PROPS\props` and trigger event `creak` or `tap` in `props_set`. Add the trigger in your existing client. The command creates no runtime scripts or server configuration.

The builder handles mono 16-bit PCM at 44.1 or 48 kHz here. `pack` makes **one-shots** from every input, regardless of WAV loop intent. It checks matching streams, extracts the bank and verifies the event mapping, sample rate, bytes and disabled loop point. A failed build leaves the source WAV and recipe available. No game installation is needed for these checks. Verify the mount and play the event in the target game. See [delivery](delivery.md) for manual builds, Dat151 and troubleshooting.

## Shared audio library

Use [audio-library](https://github.com/cuppacodes/audio-library) for existing sounds and [catalog.json](https://raw.githubusercontent.com/cuppacodes/audio-library/main/catalog.json) for direct file, credit and recipe links. Preserve the credit, license and changes when sharing an adaptation. Files under `procedural/` come from this engine. Files under `studio/` are separate Sound plugin takes. Keep private recordings, generator state, game assets and rejected takes out of the public repository.

For an authorized addition, use an existing checkout or clone the library separately. Place the reviewed WAV and matching JSON under `procedural/` using a fresh lowercase stem. For Sound exports use `studio/` with only the final WAV and MP3. Add the stem and title to the corresponding group in `tracks.json`. Run `python scripts/library.py /path/to/audio-library --previews` from the skill to create missing MP3s and refresh the README and catalog.

The indexer needs FFmpeg or imageio-ffmpeg. It checks for unlisted clips, plain WAV headers, reproducible recipes and matching decoded previews. It runs locally, never uploads and never replaces an existing MP3. Use a new stem for a revision. Listen to the preview and inspect the staged files, including metadata and any changes to licensing, before publishing. Return direct links from the catalog after checking them.
