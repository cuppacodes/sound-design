# FiveM sound definitions

For frontend, spatial playback, voices, dispatch, interiors, ambient zones, scenes, emitters, streams, stations, live voice and replication, start with the [playback guide](fivem-routing.md) and [native index](fivem-natives.md).

Use this with [bank, manifest and playback checks](delivery.md). The values below come from measured game examples and working packs. Confirm the current donor and game build from your own files. Keep game dumps and private source material out of public packages.

## Vehicles

Follow `vehicles.meta` → `audioNameHash` → Dat151 `CarAudioSettings` of that name. When combining donors, use the audio donor's hash. Check two branches independently.

| Branch | Follow | Symptoms |
|---|---|---|
| `Engine` | `VehicleEngineAudioSettings` | Turbo, ignition and gear whine, including replacement fields after an upgrade |
| `GranularEngine` | `GranularEngineAudioSettings.EngineAccel` → Dat54 `GranularSound` | Main engine and exhaust sweeps, idle and transitions |

**Silent engine.** Trace all six mono channels, engine and exhaust each with acceleration, deceleration and idle. Each channel pairs a `ContainerName` such as `dlc_x/name` with a stream name. Immediately after Dat54 `Version` list every referenced bank in `<ContainerPaths><Item>DLC_X\name</Item></ContainerPaths>`. Use the actual folder and stem. A missing list has allowed the REL to load while leaving the engine silent. Check `sfx/dlc_x/name.awc` and manifest registration. The builder's SimpleSound check does not validate granular channels.

**Silent turbo after mod 18.** Inspect `UpgradedTurboWhine` and `UpgradedDumpValve`. Upgrading selects those fields. Zero or `null_sound` can silence them, particularly on copied bus, truck, emergency and van records. A survey of 254 engines found mostly null base `TurboWhine` values. Observed donor settings follow.

| Setting | Examples to compare |
|---|---|
| `UpgradedTurboVolumeBoost` and `DumpValveProb` | 700 and 100 |
| `UpgradedDumpValve` | `hash_C0108E98` common, `hash_6E002307` tuner flutter on examples including Futo, Blista2, Sultan, Issi2 and Elegy2 |
| `UpgradedTurboWhine` | `hash_F4BC47C5` sedan/compact, `hash_E159A100` classic/muscle, `hash_D7E28E12` muscle/sports |
| Hauler diesel whine | `hash_11CD1928` |

Test stock and upgraded configurations under load and on lift-off. For a rotating beacon that should be silent, compare a towtruck's empty `<SirenSounds />` on `CarAudioSettings`. Check horn and light switching separately.

### Making engine grains

Compare the Rumpo van (`van_1_eur_4cyl`) and the Valentines B-Type. In the observed layouts, `GranularClock` holds the acceleration minimum and maximum, then the idle pair in Hz. `ExhaustAccel` can be an `EnvironmentSound` with `ChannelID` 1, for example `hash_C5E111FE`.

1. Choose a recording you may use. A typical source layout is 48 kHz mono PCM, approximately eight seconds per sweep and one second of idle. Estimate RPM from the firing order or telemetry. Join pieces at matched RPM and align neighboring cycles by correlation.
2. One four-stroke grain spans 720° of crank rotation. Its rate is `RPM / 120` Hz. Firing rate is `cylinders × RPM / 120` for an evenly firing engine. At 3,000 RPM a four-cylinder has 25 grains/s and 100 firings/s. A steady grain is 1,920 frames at 48 kHz. During a sweep, integrate cycle rate for the cut points.
3. For each grain store sample offset, smoothed cycle Hz, absolute PCM16 peak and a centered 21-grain moving average of the peak. Convert to a wider type before taking the absolute value of −32768. Check the donor's edge handling. Frequency should rise through acceleration, fall through deceleration and hold steady at idle.
4. Use consecutive grain indices at steady RPM for loops. The measured sweep streams had five to seven loops each and none in idle. Audition a simulated RPM curve including steady holds, slow ramps, deceleration and a load change. Check for clicks and engine/exhaust misalignment.
5. Build with CodeWalker.Core `XmlAwc.AwcYft` and `XmlRel.GetRel`. Read back the streams and definitions. Compare the PCM, timing and records. Identical audio can have different AWC bytes. The sample RELs round-tripped identically. Reconnect before live vehicle testing.

[Original engine measurements](https://github.com/cuppacodes/fivem-vehicle-workflow/blob/b3dc55bd746e5ba649e1ac29f9252c7c28dc5823/references/engine-audio.md) · [Engine synthesis and listening tests](vehicles-weapons.md)

## Weapons

Follow the [measured rifle layout](https://github.com/cuppacodes/fivem-weapon-workflow/blob/9cb48f8a7e56cfc0b21b4a6667260ab918e078f4/SKILL.md#L256-L264). Keep non-audio weapon metadata in the weapon workflow.

1. Resolve the weapon's `weapons.meta` `Audio` value, such as `AUDIO_ITEM_X`, to Dat151 `ItemAudioSettings`. Check the player category, NPC category and fallback. Compare `w_rfl_assault_player` and `w_rfl_assault_npc`. A pistol donor may use `AUDIO_ITEM_PISTOL_MK2` instead.
2. Check `WeaponSettings` for `FireSound`, `SuppressedFireSound` and `AutoSound`. The rifle routed through `RetriggeredOverlappedSound` with delay matching the firing interval → `MultitrackSound` → `RandomizedSound` → `SimpleSound` records. Verify player and NPC paths separately. The example retained existing reload, rattle, pickup and impact sounds.
3. Match `dlc_x/x` to `sfx/dlc_x/x.awc` and `DLC_X\x` in `ContainerPaths`. Both Dat151 and Dat54 used version `67865932`. Compare the actual donor before reusing a version. Read back the built REL and confirm every named stream.
4. The example used four mono PCM16 variations at 44.1 kHz, with separate pressure puff, thump, action clacks and room tail. Keep mechanics and reflections adjustable. Check normal, suppressed, automatic, interrupted and repeated actions for silence or doubled stock sound. See [Foley and cue timing](vehicles-weapons.md#bow-release-and-reload).

## Props and interiors

For wrong footsteps or impact sounds, check the collision material at the contact point. Compare wood, metal and glass in game. The same choice can change impact marks. For an interior, check the exported audio occlusion data and walk through each affected portal with the bank loaded. Listen from both sides with the door open and closed. If only some game-data entries mount in a large building, try consolidating them per building and repeat the same walk.
