---
name: sound-design
description: Design and check sound effects with the offline engine. Use for Foley, vehicles, sirens, animals, nonverbal voices, weapons, ambience, timing and FiveM audio including AWC/REL, native playback, interiors, speech, NUI, radio, Mumble and submix routing. Excludes music composition.
---

# Sound design

Start by naming **what a listener should think just happened**. A rusty hinge, a dragging chair and a taut cord can all squeak. The timing of the resistance, the surface underneath it and the way the sound stops separate them. [Gaver's work on everyday listening](https://www.cs.tufts.edu/comp/150DR/readings/week9/gaverWhat.pdf) explains why identifying the event is a useful first test.

## Get the first take close

1. **Read the action.** Check the request, existing audio, animation at playback speed, and how the sound will be triggered. If given a recording, listen before changing it. Mark the first audible movement, contacts, pauses and release. A request for a single play and a request for a usable first attempt can both matter.
2. **Choose the viewpoint.** Name the object, moving part, contacting material, resistance, direction, effort, listener distance and space. Infer ordinary details from the scene. State assumptions that change the result. Ask only when the missing choice changes the identity or delivery materially.
3. **Choose the tell.** Identify the one cue that sells the action, its nearest wrong interpretation, and the feature that separates them. Build that cue first. For a hinge it might be a short run of rough slips at one angle. For a clean hinge the right choice may be near silence.
4. **Choose the method.** Preserve approved takes. Prefer performance for human reactions, breath and irregular hand interactions. Use controlled synthesis for changing speed, resonances, repeated impacts or unrecordable objects. Combine them when an authentic texture needs exact timing. Leave room and distance adjustable if a game supplies them.
5. **Lock the landmarks.** Position each sound by its audible contact inside the edited file. Let quieter material lead into it. If the motion can pause or reverse, split motion and contacts before rendering. Keep the same object character across variants.
6. **Check the actual result.** Listen blind, watch in sync, then play in context at matched level. Check the exported version, mono, repeated triggers and the likely worst overlap. Fix the cue that misleads the ear before adding layers. Preserve the user's source and keep editable timing, parameters and take or seed with the project when useful.

## Render locally

For **V8** start with [the listening set and controls](references/v8.md) and [the research notes](references/v8-research.md). Use `python scripts/synth.py scene haunt_v8 -o out/encounter.wav --stems` for a procedural creature. Start with `strain_v8`, `alarm_v8` or `through_door_v8` for wordless reactions. Choose `steel_span_v8`, `rotor_pass_v8` or `jet_pass_v8` for overhead motion. Use the same seed to audition `beltfed_v8` and `beltfed_field_v8`. Only the latter needs the optional CC0 field folder. Preserve the field provenance and label the result as a hybrid. Keep SoundDino reference-only. For a strict from-scratch request choose a recipe without takes. Measure an authorized WAV with `python scripts/synth.py probe file.wav` and check its attack and tail before deciding what to edit.

For **human sounds**, make wordless reactions. Start with a close [grunt, breath, scream or murmur](references/voices-animals.md). Describe the action and what interrupts the breath. Skip scripts and dialogue. Reject takes with recognizable words, including when making muffled background voices. For realism, use a local performance and [edit its timing and mouth movement](references/voice-controls.md). Reserve the procedural larynx for stylized calls or explicit synthesis from scratch.

For ambience, moving traffic, multiple events or sounds through walls, use [V7 layered environments](references/environments.md). Choose the listening position and start with the matching scene. Keep a continuous bed separate from individual events. Use one changing delay per moving sound and one shared set of reflections. Run `python scripts/synth.py scene rumble_v7 -o out/bed.wav --stems` for a procedural loop. Use `--library` with the public audio checkout for saved performances. Check the [research and listening tests](references/environment-research.md) for rail, aircraft, distance, voice, creature and material cues. For repeated takes use `shortlist` with a similar favourite when available, then listen at matched level before choosing.

For reuse and direct links, check the [public audio library](https://github.com/cuppacodes/audio-library). Its catalog includes source, download, recipe and credit details. Keep final approved audio in a separate library checkout, outside this skill.

For realism in an irregular one-shot, consider [V6 local neural generation and CPU replay](references/neural.md) when pretrained models are acceptable. Audition several takes and keep the source WAV and JSON together. Start with `hinge_v6`, `duck_v6`, `car_v6`, `motorbike_v6`, `siren_v6` or `gunshot_v6` for the public takes. Use `--source` to reproduce a take. For roadside recordings align the stereo crossing with the audible pass. Avoid applying a second Doppler shift. Describe model use explicitly. Respect requests for purely procedural generation with the scratch renderer below.

For an original effect or editable variation, start with the [local engine](references/engine.md). Run `python scripts/synth.py list` from this skill folder. If the skill already has a virtual environment, use `.venv/bin/python` on macOS and Linux or `.venv/Scripts/python.exe` on Windows for all commands.

Adapt the closest preset or build a JSON patch. For a listening sample, render stereo, e.g. `python scripts/synth.py render hinge_v5 --scratch -o /path/to/door.wav --stereo --stems`. Write to a fresh path in the user's project. For moving game emitters remove `travel` from every layer (set V3 `speed` to zero), then render with `--mono`. Use `--fivem` for a native one-shot resource. The builder is optional for ordinary WAVs.

For original synthesis use [V5](references/engine.md#v5-from-scratch) for hinges, duck calls and gunshots and [V4](references/engine.md#v4-from-scratch) for the car, motorbike and siren. Try `python scripts/synth.py render hinge_v5 --scratch --stereo -o out/pin.wav`. When the request excludes references, design by event and ear without consulting recordings, profiles, measured curves or external generators. Keep `scratch` true. Follow the [research and listening guide](references/realism.md) for cue-specific tests and blind pairs at matched levels. Fix gesture, pitch, noise and space separately.

When references are requested, the [measured presets](references/engine.md#measure-an-effect) synthesize new audio from studio measurements. Keep the source credit. A successful export alone says nothing about realism.

For research or a brief, supply the reasoning, recipe and tests. Generate audio only for audio requests. Respect requests for specific tools. Use an authorized take or the local effect generator for performances. When using Sound, follow `audiogen:generate-audio`. Say which source produced the result. Do not send private recordings to an external service or publish audio without authorization.

## Choose a reference by the problem

| Need | Read |
|---|---|
| Offline WAV, patches, stems, repeatable variations, library or one-command FiveM export | [Procedural engine](references/engine.md) |
| Hinges, creaks, squeals, stiff joints, false door sounds | [Hinge worked example](references/hinges.md) |
| Measure a reference, choose synthesis, program modulation or diagnose artifacts | [Analysis and synthesis](references/synthesis.md) |
| Impacts, latches, footsteps, rolling, scraping, fabric, breakage and UI | [Foley and materials](references/foley.md) |
| Grunts, gasps, exertion, mumbling, radio, creature and animal calls | [Voices and animals](references/voices-animals.md) |
| Screams, yelps and panic across voices and ages | [Listening tests, vocal mechanics and the dry voice probe](references/screams.md) |
| Change pitch without retiming, reshape the throat, interrupt a cry or synthesize a whole voice | [Voice controls and examples](references/voice-controls.md) |
| Engines, machinery, shots, bows and reload timing | [Vehicles and weapons](references/vehicles-weapons.md) |
| Rain, wind, water, fire, crowds, space and loops | [Ambience and distance](references/ambience.md) |
| Sync, playback, export, AWC/REL, FiveM mounts and live checks | [Delivery and FiveM](references/delivery.md) |
| FiveM engine grains, turbo, weapon routing, surfaces and portal sound | [FiveM sound definitions](references/fivem.md) |
| FiveM UI, world, ped, interior, radio, stream, vehicle and multiplayer audio | [Choose the route and test playback](references/fivem-routing.md) · [Native lookup](references/fivem-natives.md) |

## A useful brief in one pass

> One [action and direction] by [specific moving part] against [surface]. Heard [perspective and environment]. It starts [onset], changes [motion and resistance], then [release and decay]. Preserve [recognition cue]. Leave out [likely false cause or unrelated action]. [Duration and clean handles if needed].

Keep the brief internal when the user wants the sound. Report what was delivered, what was heard, and any unverified playback context. Never turn a proposed setting, a successful export or a waveform check into a listening claim.
