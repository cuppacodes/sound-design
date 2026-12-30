# Offline sound effects

Run from the skill folder or use the absolute path to `scripts/synth.py`. Relative outputs follow the caller's working directory. Render into the project or a fresh folder. No files are overwritten. Inspect and audition before sharing.

## V6 local neural effects

See the [V6 guide](neural.md) for local CUDA generation, editing a saved source on CPU, acoustic controls and matched V5 comparisons. The separate `neural` command keeps pretrained models out of scratch mode.

## V5 from scratch

These three independent presets keep the scratch guard on. Use `--stems` for the named layers. All stems start at time zero with their original placement, gain and room returns. Trim leading silence for isolated playback. For a dry mono source set `space.wet_db` to -80 in a copy of the JSON and render with `--mono`. The report also has its own reflections.

| Preset | What to listen for and how to edit |
|---|---|
| [hinge_v5](../presets/hinge_v5.json) | The `pin` stem is the isolated joint. A slow irregular click train excites the panel, and a faster one briefly locks into a metallic squeak near `bind` (0–1 of the travel). Edit `motion` (time and position pairs from 0 to 1), `tension` (rate multiplier 0.52–1.9) and `roughness` (slip jitter 0–1) on the `drag_joint` source. Tension and roughness shape the fast squeak. The slower clicks follow the speed of the door. Adjust `pin.amp` for the new timing. The `hardware` layers are `latch` and `stop`. The latter uses `closing: true` for the softer frame contact. Align those events separately. |
| [duck_v5](../presets/duck_v5.json) | The `mallard` source makes one breath. Keep `size` (0.72–1.35) steady for the same animal. The larger the value, the lower the resonance centres. Vary `pitch` (nominal 90–430 Hz), `rasp` (0–1), `effort` (0.25–1.2), `turn` (pitch bend timing, 0.25–0.66) and `closure` (bill resonance change, 0.52–0.9) within each layer. Timing is relative to that layer. Closure shifts the resonances. Set the end of the layer to change the length of the call. Use `gain_db` to set the decrescendo since the renderer normalises each source. Choose `call`, `reply` or `last` for a single quack. |
| [gunshot_v5](../presets/gunshot_v5.json) | `blast` uses the `discharge` source. Its `weight` (0.5–1.8) controls the low pressure component. `distance` (0.45–1.6) scales the delays of outdoor returns and `echo` (0–1.5) sets their level. Both are artistic multipliers. Keep the first transient clear. Give longer returns enough tail before trimming. For a dry report set `blast.echo=0` and turn off the room. Keep `mechanism` low or omit it. |

Render the isolated layers with `python scripts/synth.py render hinge_v5 --scratch --mono --stems -o out/door.wav`. The joint is in `out/door_stems/pin.wav`. The [listening protocol](realism.md#listening-protocol) covers blind comparison.

## V4 from scratch

Start with `python scripts/synth.py render hinge_v4 --scratch --stereo --stems -o out/door.wav`. These independent models use the same scratch guard as V3. See the [research notes and comparison procedure](realism.md) for what to listen for.

| Preset and source | Controls |
|---|---|
| `hinge_v4` · `bearing` | Keep `pin.motion` and `lower.motion` aligned (0–1). Each pin has its own `bind` position and `wear` (0–1), `grain` (20–800 nominal marks per stroke) and `pitch` (240–2400 Hz). The `door` and `knock` layers add separate contacts. |
| `duck_v4` · `waterfowl` | One layer per note. Shape `pressure` and `gape` (0–1) independently of `hz` (95–750). `rasp` (0–1) varies timing and noise. |
| `car_v4`, `motorbike_v4` · `cylinder_bank` | Set `bike` true for an inline four or false for a V8. Supply `rpm` (450–16000), `load` and `road` (0–1). A longer `pipe` (0.55–1.8 multiplier) delays the returns and lowers the resonances. |
| `siren_v4` · `horn` and `noise` | Edit `wail.period`, `base` and `span` as in V3. Keep the two layers on the same route. The faint horn reflection travels with the source. Use room returns for stationary surroundings. Remove `tyres` for an isolated tone. |
| `gunshot_v4` · `field_report` | Set `scale` (0.55–2) for the front and `returns` (0–1) for the environment. `path` (6–130 m) is the extra travel of the first distant return. At 34.3 m it arrives about 100 ms after the direct sound. The last bank begins at 3.8 times that delay. Increase duration for long paths, for example to 3 seconds at 130 m. |

Add a layer-level `"travel": {"speed":39, "offset":9, "closest":0.54, "focus":-0.5, "ground":0.24}` for a moving one-shot. The clock spans the entire patch. Initial flight time is removed. If a source ends closer than it started, the last arrival can precede the end of the file. Leave an appropriate tail. Speed is signed (-100 to 100 m/s), offset is lateral distance (1–100 m), closest is a fraction of emission time (0–1), focus is rear to front (-1 to 1) and ground is bounce amount (0–1). Omit manual pan and source speed. For a spatial game emitter remove travel and use mono. To bypass movement from the CLI, set the whole object, for example `--set 'motor.travel={"speed":0,"offset":9}'`.

## V3 from scratch

Use the six `_v3` presets for independent synthesis. Each recipe saves `"scratch": true`. Add `--scratch` to apply the same restriction to other patches. The renderer checks every layer before synthesis and rejects `texture`, `profile` and `character`, even at zero mix. This controls the engine's inputs. It cannot establish how someone authored arbitrary JSON control points.

| Preset | What to change first |
|---|---|
| `car_v3` | Edit `motor.rpm` (450–16000) and `motor.load` (0–1) together. Close the throttle just before RPM peaks to leave a short irregular overrun. Each bank feeds its own resonator and delayed return. |
| `motorbike_v3` | The four-cylinder firing order and shorter exhaust give a brighter climb. Shift by dipping load, stepping RPM down and restoring load. Keep the peak closest to the listener free of a shift for a clean pass. |
| `hinge_v3` | Shape `pin.motion` with normalized time and position pairs. A plateau lets the bearing ring down. Reverse through the same patch of roughness. Reduce `pin.wear` (0–1) to soften the squeal. Move the separate door impacts to match. |
| `duck_v3` | Each reed layer is one breath. Shape `call.pressure` (0–1) and `call.hz` (95–850) for a fast onset and falling release. Shorten the reply and vary roughness to avoid mechanical repeats. |
| `siren_v3` | Set `wail.period` in seconds and `wail.base` and `wail.span` in Hz. Listen for the continuous pitch change through the pass. |
| `gunshot_v3` | Adjust `pressure.scale` (0.55–2) for the front and expansion. Reduce `pressure.reflections` (0–1) for open ground. The action is a separate stem. Allow time for the last returns. |

Set combustion `bike` true for an inline four or false for the V8. Vehicle and siren travel uses `speed` (-100 to 100 m/s), `offset` (1 to 100 metres) and `closest` (0 to 1 in emission time). The horn has a delayed reflection (0 to 1). Set `wail.reflection=0` to remove it. For a game that supplies Doppler and positioning, set the moving layer's `speed` and `pan` to 0, use `--mono` and reduce room returns. Keep slash-free output names for FiveM. Replaying a seed preserves the performance at the same rate and duration.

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

## Listening and game mixes

Use `--stereo` for a listening mix. The default for an unmarked recipe is mono. The saved recipe remembers the channel layout. Use `--mono` to render a stereo recipe again as a single source. The mono renderer skips interaural delays and head shadow so they cannot cancel high frequencies. A FiveM export requires mono.

```sh
python scripts/synth.py render motorbike -o out/pass.wav --stereo --stems
python scripts/synth.py render out/pass.json -o out/bike.wav --mono --fivem build/vehicles
python scripts/synth.py render duck -o out/quack.wav --stereo --set reed.character.bend=-1.5
```

In the patch's `space` object, set `wet_db` (−80 disables reflections), `decay` (0.04–2 seconds), `delay_ms` (1–160) and `pan` (−1 left to +1 right, scalar or curve). Layer `pan` overrides the shared position. The room stays fixed when a source moves. Give a one-shot enough time for the return. When the game provides its own reverb, remove `space`. For moving emitters also remove any pass-by timing or pitch movement you do not want baked in.

## Measure an effect

The V2 car, motorbike, hinge, duck, gunshot and siren use the corresponding [studio clips by cuppacodes](https://github.com/cuppacodes/audio-library/tree/04828b5/studio) as analysis sources under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The JSON profiles contain moving frequency peaks, residual noise band levels and attack envelopes. They contain no samples or original phases. Reuse credit should identify the source and describe the resynthesis and any further edits.

Measure only an authorized local effect. The following commands create a private profile and apply it to a new render.

```sh
python scripts/synth.py analyze my_door.wav my_pivot --model hinge
python scripts/synth.py render hinge -o out/pivot.wav --stereo --set 'pivot.character.profile="my_pivot"'
```

The input is a 0.05–30 second mono or stereo PCM16 WAV at 44.1 or 48 kHz. Choose an analysis window with `--model hinge`, `car`, `motorbike`, `duck`, `siren` or `gunshot`. The last uses short noise frames for attacks. The others also track partials. The file in `profiles/local/` is ignored by Git. Keep it with the project privately for replays on another machine. It can convey recognizable information. Do not publish it without permission. On shells that strip JSON quotes, edit the recipe in a text editor instead.

For spectral synthesis alone, use a layer such as `{"source":"texture","profile":"duck","bend":-1}`. To combine with a physical layer, add a `character` object containing `profile` plus optional settings below. Use `--set motor.character.mix=0` to hear the physical engine alone.

| Parameter | Effect |
|---|---|
| `mix` | Physical model at 0, measured component at 1. Only for `character`. |
| `motion` | Fraction of profile time to read at each point. A hinge uses its angle and wear location instead. |
| `bend` | Additional pitch in semitones, −12 to 12, scalar or curve. Duration changes preserve pitch. |
| `anchor` | Original RPM, Hz or voice pitch curve. Changing the live curve transposes the measurement relative to this baseline. Leave the anchor fixed when tuning. |
| `noise_db` | Stochastic component level from −36 to +18 dB relative to the partials. |
| `drift` | Irregular pitch motion in cents, 0 to 150. |
| `detail` | Strength of the measured short-time amplitude contour from 0 to 1. |

## Choose a model

| Preset | Main controls and limits |
|---|---|
| [hinge](../presets/hinge.json) | Edit `pivot.angle` to pause or reverse. The catch follows `wear` in normalized travel. `width` controls its spread, `roughness` controls slip jitter and `scale` multiplies resonant frequencies. The separate `wood` layer is a timed panel contact. Remove or retime it when changing the start. |
| [car](../presets/car.json), [motorbike](../presets/motorbike.json) | Supply independent `motor.rpm` and `motor.load` curves. Four-stroke pulse model, `cylinders` 1–16, `growl` 0–1, `exhaust` frequency multiplier 0.5–3. The bike includes a pass-by gesture. For a moving emitter remove the baked movement first. These are rendered cues, not GTA engine grains. |
| [siren](../presets/siren.json) | Shape the sweep with `horn.hz`. `partials` controls harmonic amplitudes. Use `vibrato_hz`, `vibrato_cents`, `fm_hz` and `fm_depth` in Hz for additional motion. |
| [duck](../presets/duck.json), [vowel](../presets/vowel.json) | `pitch` is the fundamental. Shape `formants` with [center Hz, bandwidth Hz, gain] triples. When `opening` controls the jaw, supply [closed Hz, open Hz, bandwidth Hz, gain] instead. Set `breath` and `rasp` from 0 to 1. `vibrato` is fractional depth. For words or a specific performance use a suitable voice source. |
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

- A patch has `duration` in seconds (0.05–60), `rate` (44100 or 48000), `seed` (unsigned 32-bit), `peak_db` (sample peak, −60 to −0.5), `fade_ms`, `loop`, `stereo`, `scratch` (boolean, default false), `space` and up to 32 named `layers`. Only duration and layers are required. Rate defaults to 48000, seed to 1, peak to −4, fade to 6 ms, loop and stereo to false, and reflections to off.
- A layer takes a `source` of `tone`, `noise`, `impact`, `hinge`, `engine`, `voice`, `report`, `rain`, `combustion`, `reed`, `pivot`, `horn`, `blast`, `bearing`, `waterfowl`, `cylinder_bank`, `field_report`, `mallard`, `drag_joint`, `hardware`, `discharge` or `texture`. Name layers with lowercase letters, then lowercase letters, digits or underscores. Use `start` and `end` for their region of the full render, `amp` for a level or curve, `gain_db` for balance, `low` and `high` for band edges in Hz, `am_hz` and `am_depth` for tremolo. Pitch, RPM, load, angle, FM depth and amplitude accept curves. Adjust `peak_db` for overall output level.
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
