# Sound design

A practical skill for creating and troubleshooting sound effects. Use it with a coding agent, or open the guides directly. Start with [SKILL.md](SKILL.md) and choose a reference based on what you hear.

**Try it.** “Use `$sound-design` to make one close, dry creak from a stiff cabinet hinge. The door reverses before reaching the stop. Leave out the handle and latch.”

The [worked hinge example](references/hinges.md) separates the quiet rub, the short slips and the panel resonance. It includes a timed cue sheet, a synthesis recipe and a way to make the stiff spot recur at the same angle in both directions.

## Render a sound

**V8** adds [17 scenes and a guide](references/v8.md) for breath, creatures, movement, occlusion and distance. [Read the acoustic research](references/v8-research.md) or try `python scripts/synth.py scene haunt_v8 -o out/encounter.wav --stems`. Thirteen scenes are fully procedural. Four mix in verified [CC0 field excerpts](https://github.com/cuppacodes/audio-library/tree/main/field). Compare [procedural bursts](https://raw.githubusercontent.com/cuppacodes/audio-library/main/scenes/beltfed_v8.mp3) with [field-layered bursts](https://raw.githubusercontent.com/cuppacodes/audio-library/main/scenes/beltfed_field_v8.mp3) at low volume.

**V7 soundscapes.** Run `python scripts/synth.py scene rumble_v7 -o out/rumble.wav --stems` for a continuous stereo loop. [Mix the scenes](references/environments.md) for moving aircraft, a railway overhead, distant gunfire, raised voices through a wall, a scream and a creature. [Explore the research and listening tests](references/environment-research.md). The [audio library](https://github.com/cuppacodes/audio-library/tree/main/scenes) includes the finished WAVs, previews, source performances and editable recipes. The procedural scenes work without a model or downloads beyond the regular dependencies.

**Wordless human reactions.** [Try eight V7 examples](references/voices-animals.md#start-with-a-v7-performance) covering effort, breath, murmurs and screams. Run `python scripts/synth.py scene heave_v7 --library ../audio-library --stems -o out/heave.wav` and solo the release. Use [lip closure](references/voice-controls.md#close-the-lips-during-a-take) to let a muffled grunt open into air.

For natural one-shots, try [V6 local neural synthesis](references/neural.md). Hear a [door hinge](https://raw.githubusercontent.com/cuppacodes/audio-library/main/neural/hinge_v6.mp3), [mallard](https://raw.githubusercontent.com/cuppacodes/audio-library/main/neural/duck_v6.mp3) or [outdoor report](https://raw.githubusercontent.com/cuppacodes/audio-library/main/neural/gunshot_v6.mp3). The optional pretrained generator runs on a CUDA GPU. Replay and remix the saved takes with the regular CPU dependencies.

Hear the V6 [car](https://raw.githubusercontent.com/cuppacodes/audio-library/main/neural/car_v6.mp3), [motorbike](https://raw.githubusercontent.com/cuppacodes/audio-library/main/neural/motorbike_v6.mp3) and [siren](https://raw.githubusercontent.com/cuppacodes/audio-library/main/neural/siren_v6.mp3). The [public audio library](https://github.com/cuppacodes/audio-library) includes alternate takes and a [direct file catalog](https://raw.githubusercontent.com/cuppacodes/audio-library/main/catalog.json). The library credits **cuppacodes** under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The [procedural engine](references/engine.md) runs offline on Python 3.10+ with NumPy and SciPy. From the repository root in an environment of your choice, run

```sh
python -m pip install -r requirements.txt
python scripts/synth.py list
python scripts/synth.py render motorbike_v4 --scratch -o out/pass.wav --stereo
python scripts/synth.py render hinge_v5 --scratch -o out/door.wav --set pin.roughness=0.28 --stems
python scripts/synth.py render out/door.json -o out/slower.wav --duration 1.8
```

Each WAV has a matching JSON recipe. Edit its layers or start with [a preset](presets). Choose `--stereo` for listening or `--mono` for spatial playback in a game. The renderer needs no model weights, API key, audio hardware or game installation.

For purely procedural sound start with [V5](references/engine.md#v5-from-scratch) for `hinge_v5`, `duck_v5` and `gunshot_v5`. For vehicles use [V4](references/engine.md#v4-from-scratch) with `car_v4`, `motorbike_v4` and `siren_v4`. V3 through V5 enforce `--scratch` on render and replay. No recordings, profiles or Sound plugin are needed.

Read the [research and listening guide](references/realism.md). Run `python scripts/compare.py out/listen --v5` for three blind V4/V5 pairs. Omit `--v5` for the six V3/V4 pairs. Listen to `pairs.wav` before opening `key.txt`.

The V2 vehicle, hinge, duck, siren and gunshot presets combine physical models with [spectral measurements](profiles) from the earlier studio effects. The renderer follows measured pitches and noise levels with new oscillators and seeded noise. It reads no recorded samples. You can [analyze another effect](references/engine.md#measure-an-effect) or turn off this component with `--set pivot.character.mix=0` on a hinge.

With [fivem-audiobuild](https://github.com/cuppacodes/fivem-audiobuild) installed, add `--fivem build/doors` to a one-shot render, or use `python scripts/synth.py pack build/doors out/door.wav out/slower.wav`. Both paths verify the packed audio and event links.

## Find a guide

| Task | Guide |
| --- | --- |
| Measure a recording or control pitch, roughness and texture | [Analysis and synthesis](references/synthesis.md) |
| Design hinges, squeaks and pivots | [Hinges](references/hinges.md) |
| Match materials, footsteps, switches, cloth and impacts | [Foley](references/foley.md) |
| Shape grunts, wordless murmurs, breath, animal calls and creatures | [Voices and animals](references/voices-animals.md) |
| Build engine layers or time weapon handling and reloads | [Vehicles and weapons](references/vehicles-weapons.md) |
| Make evolving weather, rooms and seamless loops | [Ambience](references/ambience.md) |
| Trace FiveM engine grains, turbo upgrades, weapon records and portals | [FiveM sound definitions](references/fivem.md) |
| Check sync, WAV export, AWC banks, REL files and playback | [Delivery and verification](references/delivery.md) |

## Install

Clone into your client's skills folder under the name `sound-design`. For Codex, run this from a shell with Git installed.

```sh
git clone https://github.com/cuppacodes/sound-design.git "$HOME/.codex/skills/sound-design"
```

For Claude Code, use `$HOME/.claude/skills/sound-design` as the destination. If the skill is already managed by a collection, update it there. Restart or reload the client to refresh discovery.

You can also run the engine without an agent. The optional FiveM builder remains a separate tool. Use your own game installation for donor checks. No recordings, game assets, keys or private generator state are distributed here.

## Sources and license

The guides link to DSP references, published research and production interviews. The FiveM examples consolidate observations from the [vehicle](https://github.com/cuppacodes/fivem-vehicle-workflow), [weapon](https://github.com/cuppacodes/fivem-weapon-workflow), [prop](https://github.com/cuppacodes/fivem-prop-workflow) and [local test](https://github.com/cuppacodes/fivem-local-harness) workflows. Measurements refer to the examples described. Validate them against your build.

The code and guides are GPL-3.0-or-later. See [LICENSE](LICENSE). The six [spectral profiles](profiles) are measurements of [studio effects by cuppacodes](https://github.com/cuppacodes/audio-library/tree/04828b5/studio) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each profile includes its source credit.
