# Timing, export and FiveM verification

## Time the audible event

Read the actual clip or animation speed. For constant frame rate, elapsed seconds are `(frame - startingFrame) / fps`. For variable rate or retimed animation, use presentation timestamps or runtime markers. Identify first contact by ear and waveform, then confirm it against the picture. The highest peak can be a later resonance.

```text
contact offset = contact sample frame in the edited asset / sample rate
cue start = intended scene contact time - contact offset - measured path latency
```

At 60 fps, contact 48 frames from the start is 0.800 s. A tick 2,400 frames into a 48 kHz file has a 0.050 s offset. Start at 0.750 s with no additional latency, or 0.730 s with a measured 20 ms delay. Only subtract latency that the engine or editor has not already compensated. At playback speed `p` relative to the file, the contact offset becomes `offset / p`. Re-measure after trims, processing or retiming.

If the start would be negative, use preroll when available, shorten the lead or split the contact out. For player input, keep the immediate response prompt. Avoid scheduling a long sound with a future latch baked in when the action can be cancelled. Track an action identifier and cancel all remaining cues on interrupt. At a reversal, stop the motion and suppress any endpoint that was never reached.

## Edit and listen

- Preserve the original and a high-quality master. Trim dead air intentionally. Avoid clicks with short fades on safe boundaries. Keep the attack intact. Check phase when combining similar takes. If a mono sum gets hollow, compare each layer and their relative timing before EQ.
- Check peak headroom on the final sum, including overlapping tails. Compare short cues at matched perceived level in the same scene. A [400 ms momentary loudness window](https://tech.ebu.ch/docs/tech/tech3343-v2.pdf) can include more silence than sound for a click. A single loudness number cannot set its place in a game mix.
- Hear the result blind, with picture, in the intended mix and after conversion. Listen quietly for identity and through the intended playback path for masking, onset, seams, cutoffs, false repeats and unwanted room sound. Compare normal speed, rapid repeats and an interruption.
- Distinguish render checks, listening checks, in-game playback and multiplayer checks in the report. Never infer one from another.

## FiveM with fivem-audiobuild

For ordinary mono one-shots use the [engine's verified export](engine.md#fivem-export). It creates the manifest, AWC and Dat54 in one resource. The manual steps below also cover custom definitions, Dat151 and fault finding.

For vehicle grains and turbo upgrades, weapon records, collision materials or door occlusion, follow the [FiveM sound definitions](fivem.md). For new weapon Foley and animation timing use [the bow and reload example](vehicles-weapons.md#bow-release-and-reload).

Use [fivem-audiobuild](https://github.com/cuppacodes/fivem-audiobuild) with its pinned CodeWalker revision. Check the installed commands with `--help`. Test on copies in a clean output directory. Commands may overwrite files.

1. For a spatial one-shot, export **mono PCM16**, plain RIFF WAV with 16-byte `fmt ` immediately followed by `data`. Check for extra metadata chunks. Use a supported rate such as 44,100 or 48,000 Hz. A file's extension alone proves little. Confirm the frame count and rate in the final file and match both in the PCM bank XML. Use the plain WAV filename, without folders. Keep the one-shot setting `<LoopPoint value="-1"/>`. A loop needs its own verified setup.
2. Follow the links in order. The bank stream `Name` must match Dat54 `SimpleSound/FileName` without the WAV extension. The bank XML `FileName` instead selects the actual input WAV. The Dat54 `SoundSet` links the script event via `ScriptName` and `ChildSound` to the SimpleSound record's `Name`. Keep the container path consistent with the wave pack and bank filename. Dat151 game configuration is a separate concern.
3. Build and read back both files. Example from the tool root, using the included diagnostic signal in a disposable copy with a built Release DLL and .NET 8.

```powershell
$tool = 'bin/Release/net8.0/audiobuild.dll'
dotnet $tool --help
python examples/selftest.py
python examples/selftest.py --tone
dotnet $tool awc examples/bank.xml out out/abtest.awc
dotnet $tool rel examples/sounds.xml out/abtest_sounds.dat54.rel
dotnet $tool readawc out/abtest.awc out/readback
dotnet $tool readrel out/abtest_sounds.dat54.rel out/readback/sounds.xml
```

Run each line only if the previous exit code was zero. In automation, check `$LASTEXITCODE` after each native command. For each Dat54 SimpleSound, identify the container first. Reject an empty target and compare the low 29 bits of its file hash with the stream IDs in that bank. [CodeWalker packs the chunk count in the other three bits](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Core/GameFiles/FileTypes/AwcFile.cs#L800-L814). The example gives `0x973656B3 & 0x1FFFFFFF = 0x173656B3`. A target of `0xB8E4AA48` would need stream `0x18E4AA48`, which is missing from this bank.

If `--help` lists `checkstreams`, automate this single-bank check with `dotnet $tool checkstreams out/abtest_sounds.dat54.rel out/abtest.awc`. Do the comparison manually on builds without this command. A matching ID cannot rule out collisions or confirm the mount, content or event wiring. Listen to the extracted stream and check the loop flag.

4. In the [resource manifest](https://docs.fivem.net/docs/scripting-reference/resource-manifest/), include the full binary filenames. For the builder example, `AUDIO_SOUNDDATA` uses the stem `audio/abtest_sounds.dat` for `audio/abtest_sounds.dat54.rel`. `AUDIO_WAVEPACK` names the folder `sfx/dlc_abtest` containing `abtest.awc`. Register game data separately when required. Check the [Cfx data file types](https://docs.fivem.net/docs/game-references/data-files/).
5. [Request the bank](https://github.com/citizenfx/natives/blob/master/AUDIO/RequestScriptAudioBank.md) before the first event, bound the wait and handle failure. Use a frontend call for a simple diagnostic. Use [entity playback](https://github.com/citizenfx/natives/blob/master/AUDIO/PlaySoundFromEntity.md) or an appropriate world position for spatial effects. Check the emitter position relative to the pivot. Reserve a [sound ID](https://github.com/citizenfx/natives/blob/master/AUDIO/GetSoundId.md) when a cue must stop or change. Stop interrupted sounds, release IDs when finished, and release owned bank requests on [resource stop](https://docs.fivem.net/docs/scripting-reference/events/list/onClientResourceStop/). A fire-and-forget ID of `-1` is suitable only when control is unnecessary.
6. Verify that any [sound variable](https://github.com/citizenfx/natives/blob/master/AUDIO/SetVariableOnSound.md) is supported by the actual sound definition. The existence of the native gives no guarantee that a guessed pitch or speed parameter works. If no control is available, choose pre-rendered variants or split start, motion and end.
7. Test a cold first trigger, repeats, quick cancellation, restart, near and far, listener movement, indoor and outdoor playback, and a second client where applicable. Choose one replication path. A local trigger plus a replicated copy can double the attack. Check who owns playback, which clients receive it and whether native effects also fire.

### Restart and mount checks

Reconnect before spawning a vehicle with custom audio after a resource restart. A hot restart followed by a spawn has crashed an Enhanced client where a fresh join worked. Follow the server's restart and harness rules for streamed assets.

A server message that the stem `x.dat` does not exist can be benign. Confirm the full binary filenames, file case and paths, wave pack folder, client mount and the actual event. A missing `.dat54.rel`, `.dat151.rel` or `.awc` still needs fixing. See the [original harness observations](https://github.com/cuppacodes/fivem-local-harness/blob/d7298b94e06cb02566f5ee86b9f4b4839e7b4238/SKILL.md#L146-L181).

## When there is silence

Work outward from the file. Confirm extracted audio, then stream ID, container path, SoundSet and event, manifest registration, bank readiness, the playback call, entity validity, distance and any routing. Log one trigger and one result. A successful frontend diagnostic with a silent spatial event narrows the next check to emitter, spatial setup and routing. A failure only on the first attempt suggests checking load timing. A check that was never run remains unverified.
