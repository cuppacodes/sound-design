# Choosing a FiveM audio path

Decide who owns the sound, where the source lives, who should hear it and what stops it. A menu click belongs to one listener. A machine attached to a moving prop follows an entity. A police radio can involve a vehicle siren, a dispatch tone, an officer's voice and a receiver effect. Test those paths separately before mixing them.

Use the [native index](fivem-natives.md) to find the current name, older aliases, native hash and API side. It covers the full GTA AUDIO namespace in the indexed snapshot and related CFX and GTA calls. Check the [live reference](https://docs.fivem.net/natives/) for signatures on the target artifact and build. Some older aliases describe an unrelated action. Never assign behaviour to an unnamed hash because of where it appears in the list.

## Choose a source and owner

| What the player hears | Start with | First comparison |
| --- | --- | --- |
| Button, payment, error or notification | Client `PLAY_SOUND_FRONTEND` for a native sound set, or local NUI playback for a browser asset | Close and reopen the interface. Check there is one trigger per action and no world panning. |
| Gate, impact, collapse or blast at a fixed point | `PLAY_SOUND_FROM_COORD` with a mono point source | Walk away and turn. Verify range, height and which side of a wall the listener occupies. |
| Moving prop, passenger, handheld device or machinery | `PLAY_SOUND_FROM_ENTITY`, or a tracked coordinate updated with `UPDATE_SOUND_COORD` for an offset | Move and delete the entity. Listen for a stuck loop at its old position. |
| Footsteps, clothing, glass, water splashes and contact Foley | First check collision material, contact timing and stock reactions. Look up `USE_FOOTSTEP_SCRIPT_SWEETENERS` or `SET_PED_CLOTH_EVENTS_ENABLED` only for relevant events | Compare the same action on different surfaces, then disable only the added layer. |
| Ped dialogue, greetings and reactions | [Speech names](https://docs.fivem.net/docs/game-references/speeches/), a compatible voice and speech parameter. Start with `PLAY_PED_AMBIENT_SPEECH_NATIVE` | Check `IS_ANY_SPEECH_PLAYING`, interrupt the line and try a second ped with the same voice bank. |
| Pain, fear, crowds and animals | Check `PLAY_PAIN`, `PLAY_ANIMAL_VOCALIZATION` and the ped or animal's native context. Use an original one-shot for a specific performance | Check for a second stock cry. A custom effect does not automatically drive lips or dialogue state. |
| Conversations, phones, cutscenes and synchronized action | Use the scripted conversation, ringtone or synchronized event lifecycle in the index. Keep subtitle timing and audio cancellation together | Skip, interrupt, die or leave halfway through. Verify the next line, ringtone or scene can still start. |
| Vehicle engine, exhaust, damage, turbo and gears | [Vehicle definitions and grains](fivem.md#vehicles). Follow the actual audio game object through Dat151, Dat54 and each bank | Compare idle, load, lift, gear change and upgrades. Compare driver, passenger and roadside. |
| Horn, alarm, emergency light or siren | Distinguish `START_VEHICLE_HORN`, `SET_VEHICLE_SIREN`, `SET_VEHICLE_HAS_MUTED_SIRENS` and `START_VEHICLE_ALARM`. A building alarm uses `PREPARE_ALARM`, `START_ALARM`, `STOP_ALARM` | Compare audible state with lights, driver exit, destruction and ownership change. Check for another emergency resource. |
| Weapons, mechanisms and impacts | [Weapon definitions](fivem.md#weapons) for stock event routing. Keep custom action Foley and indoor tails separate | Compare local player, another client and NPC. Check normal, suppressed, repeated and interrupted events. |
| Trains, aircraft, engines in the distance | Follow the transport's audio object for live operation. Use point or entity sounds for authored events and a separate bed for distant activity | Pass a fixed listener in each direction. Remove any baked Doppler from a live moving emitter before evaluating motion. |
| Rain, wind, shore, underwater ambience, wildlife and crowds | Inspect stock weather and location behaviour before adding a bed. Use an ambient zone, emitter or scene when supported by the donor | Cross the boundary slowly, change weather and go inside. Listen for duplicate beds, abrupt stops and phase cancellation. |
| Interiors, doors, stairwells, wall leakage | Inspect room membership, portals, collision and audio definitions together. Check `GET_INTERIOR_FROM_ENTITY` and `GET_ROOM_KEY_FROM_ENTITY` | Walk both ways, close the door, then check one floor above and below. Verify the actual acoustic change separately from visibility. |
| Dispatch, police scanner and intercom | Check `PLAY_POLICE_REPORT` for a stock report. Use a short authored tone and an approved local performance for scripted notices. Use the voice resource for live talkers | Compare no talker, one talker and two at once. Stop the receiver and check proximity audio returns. |
| Car radio, environmental radio, streams and TV | Pick a station, a named game stream or a browser media element according to its owner | Switch seats, exit, tune away, leave the room and stop the resource. Check mixing and user audio settings. |
| Live proximity, phone and push-to-talk | The existing Mumble voice resource owns channels, targets, distance and effects | Use a second client. Check proximity alone, transmission, release, disconnect and rejoin. |
| Score, mission stingers, slow motion and mix changes | Check scripted music events, audio scenes and mix groups. Reuse an existing authorized event where appropriate | Verify cancel, completion, pause and return to normal mix. Leave unrelated user audio settings intact. |

## From a WAV to a local test

Use [the builder](delivery.md#fivem-with-fivem-audiobuild) to package simple mono one-shots. The [example client](../examples/voice-check/client.lua) matches the following bank. Run from the skill folder with the engine and builder installed. Set the library path to the checkout containing the saved sources. Use a fresh output directory.

```sh
python scripts/synth.py scene startle_high_v7 --library ../audio-library --mono --target-lufs -26 -o out/startle_high_v7.wav
python scripts/synth.py scene panic_break_v7 --library ../audio-library --mono --target-lufs -26 -o out/panic_break_v7.wav
python scripts/synth.py scene larynx_v7 --mono --target-lufs -26 -o out/larynx_v7.wav
python scripts/synth.py scene hoarse_v7 --mono --target-lufs -26 -o out/hoarse_v7.wav
python scripts/synth.py pack build/cuppa_cries out/startle_high_v7.wav out/panic_break_v7.wav out/larynx_v7.wav out/hoarse_v7.wav
```

Copy the example client into that resource as `client.lua`. Add `client_script 'client.lua'` once in its generated manifest. Mount it on a development server. Test `/vocalcheck 1 ui`, then `/vocalcheck 1 here` at a fixed point and `/vocalcheck 1 me` on your ped. Repeat with 2, 3 and 4. Use `/vocalcheck stop` for cancellation. These examples include the original room perspective. For a live production emitter, use a drier source if the room sounds doubled.

Only the invoking client plays a sound. The example uses an allowlist, one load worker, a three-second timeout, one active ID and cleanup when the resource stops. It assumes the standard client binding for [requesting a script bank](https://github.com/citizenfx/natives/blob/master/AUDIO/RequestScriptAudioBank.md). Check the newer-build argument note before porting between runtimes. Replace the bank path, sound set and event list together for another resource.

### Trace the mount and the event

1. **File.** Confirm the desired stream by ear after AWC readback. A passing stream name check can still select the wrong performance.
2. **Mount.** Check [manifest paths](https://docs.fivem.net/docs/scripting-reference/resource-manifest/) and [data file registrations](https://docs.fivem.net/docs/game-references/data-files/). Include binary files in the manifest. Register the wave pack directory with `AUDIO_WAVEPACK`. For the example the directory is `sfx/dlc_cuppa_cries`, the bank is `cuppa_cries.awc` and `AUDIO_SOUNDDATA` uses `audio/cuppa_cries_sounds.dat` for the actual `.dat54.rel` file.
3. **Definition.** Find the event in `cuppa_cries_set`. Resolve its child to a SimpleSound, then the container and actual stream. A Dat151 game object can select different Dat54 branches by context. Check player, NPC, surface and upgrades before editing samples.
4. **Other metadata.** The Cfx list also includes `AUDIO_GAMEDATA`, `AUDIO_SPEECHDATA`, `AUDIO_CURVEDATA`, `AUDIO_DYNAMIXDATA` and `AUDIO_SYNTHDATA`. Use the donor's dependencies and exact type. A registration name alone says nothing about whether a particular builder can create its contents. The mono pack command verifies only the one-shot layout it emits.
5. **Playback.** First test a known working event with the same route. If the bank request fails, inspect the mount, container spelling, duplicate names and client build. If the bank loads but the frontend is silent, inspect the sound set, event and child. If only spatial playback fails, inspect the emitter, room, range and streaming scope. Compare one client with two before blaming the wave file.

## Behaviours that outlive one trigger

**Handles and loops.** Acquire a sound ID for a cue that needs stopping, tracking or parameter changes. Release it exactly once on completion or cancellation. Zero can be a valid ID. Use a fire-and-forget call only when no further control is needed. A looping WAV requires a loop-capable route and verified loop points. A repeated timer over a one-shot can leave gaps or accumulating tails. Try start, sustain and release as separate events. `SET_VARIABLE_ON_SOUND` only helps when the underlying definition actually responds to that variable.

**Scenes, zones and emitters.** A named scene can change the mix for a situation. Check `IS_AUDIO_SCENE_ACTIVE`, start the owned scene and stop that same name on exit. Use `SET_AUDIO_SCENE_VARIABLE` only for a defined variable. A zone controls a region. A static emitter has an identity and position. Verify the donor's names before changing either. Check portal overrides and their removal. Coordinate shared ownership and restore previous state on exit. Avoid clearing all scenes or alarms to fix one resource.

**Stations and streams.** Compare frontend radio with the occupied vehicle's station and any static emitter's station. The named stream flow starts with `LOAD_STREAM` and a compatible sound set, followed by the appropriate `PLAY_STREAM_*` call. Inspect `IS_STREAM_PLAYING` and release ownership with `STOP_STREAM` only for a stream your resource owns. Browser URLs belong to a media player. Keep station selection, a named stream, scripted music and live voice on distinct paths.

**Browser audio.** For [fullscreen NUI](https://docs.fivem.net/docs/scripting-manual/nui-development/full-screen-nui/), declare the page and its assets. Send a small cue key with [SendNUIMessage](https://docs.fivem.net/docs/scripting-reference/runtimes/lua/functions/SendNUIMessage/). Resolve the key to a local file, handle playback rejection, bound simultaneous voices, and stop or disconnect them on close. Browser audio needs its own position and range logic for a world source. Test reopening after a focus change and after a resource restart.

**Live voice.** Follow the existing [FiveM voice configuration](https://docs.fivem.net/docs/scripting-manual/voice/). Inspect the resource that owns proximity, voice targets, channels and radio state. Enable native audio for a native submix. Configure the effect and route its output before assigning it with `MUMBLE_SET_SUBMIX_FOR_SERVER_ID`. Restore the previous route or the default −1 when the effect ends. Test push-to-talk release, channel changes, death and resource stop. Do not have a second resource continually overwrite the same talker settings.

**Replication.** Choose native networking or a server-coordinated local trigger per listener. Sending both can double playback. For an entity, exchange its [network ID](https://docs.fivem.net/docs/scripting-manual/networking/ids/) and resolve a current, in-scope handle on each client. Keep playback handles local. Check scope, entity existence, routing bucket and distance. For a sustained machine, replicate its active state and a generation number. Rebuild local playback after streaming in and discard stale stops. For a short event, expire it instead of playing it on a late join. Accept only server-authorized cue keys and valid game actions.

## Evidence to retain

Record the build, resource, source asset, bank, set, event, playback route, listener, expected result and observed result. List file and definition checks, mocked calls, in-game listening and second-client behaviour separately. Retest a cold load, cancellation, ownership change and resource stop. A native index, a clean readback and a mock each answer a different question. None establishes audibility in a running game.
