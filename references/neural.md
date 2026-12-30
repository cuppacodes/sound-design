# V6 · local text-to-effect and editable acoustics

Use this route for an irregular one-shot when the listener needs to recognize the event immediately. The generator is [OpenMOSS MOSS-SoundEffect v2](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0) with pretrained weights. Its inputs here are text, duration, a seed and sampling controls. The engine adds the physical and spatial treatment on CPU. There is no Sound service call or reference clip in generation. If the brief requires oscillator and noise synthesis only, use [V3–V5 scratch mode](engine.md#v5-from-scratch).

## Try a saved take first

Install the regular skill dependencies. Clone the [audio library](https://github.com/cuppacodes/audio-library) beside the skill, or download a matching JSON and source WAV from its neural folder. Run these from the skill root.

```sh
python -m pip install -r requirements.txt
python scripts/synth.py neural --recipe hinge_v6 --source ../audio-library/neural/hinge_v6.source.wav -o out/hinge.wav
python scripts/synth.py neural --recipe out/hinge.json --source out/hinge.source.wav --mono -o out/hinge_mono.wav
python scripts/synth.py pack out/door_bank out/hinge_mono.wav
```

The first two renders work on a CPU, including a Mac. The last command needs the [FiveM builder](delivery.md). For world playback, edit a copy of the JSON to set `paths` to `[]` before rendering mono if the game supplies the room. Any room sound already in the source remains.

| Main take | Alternative | Listen for |
| --- | --- | --- |
| `hinge_v6` | `door_v6` | A slow groaning hinge versus a complete movement with a latch and stop. Trigger the creak at the start of motion and the stop on contact. |
| `duck_v6` | `mallard_v6` | A fast uneven run versus a pair with a gap. Check the changing shape of each vowel. |
| `car_v6` | `car_pass_v6` | A close V8 rev and a sports car accelerating past. The rev stays centred. In the pass the exhaust carries on after the rush of tyres. |
| `motorbike_v6` | `cruiser_v6` | A fast sportbike and a heavier bike crossing in the opposite direction. Listen for the quick change in note near the microphone. |
| `siren_v6` | `police_pass_v6` | A long emergency wail and a passing police car with more tyre and road sound. Start at low monitor volume. |
| `gunshot_v6` | `rifle_v6` | A sharp report and receding echoes versus a deeper, more distant report. Start at low monitor volume. |

These vehicle takes are one-shots. The moving takes already contain changes in pitch, engine load or distance. For a live vehicle that follows driver input, use the [engine layer guide](vehicles-weapons.md) and record or synthesize separate RPM and load states.

Run `python scripts/compare.py out/pairs --v6 ../audio-library` to compare the hinge, duck and gunshot against V5. Play `pairs.wav` before reading `key.txt`. The pairs match integrated loudness within 0.3 LU. Loudness alone cannot tell whether the event is convincing.

## Install the optional generator once

New text generation needs Git, [uv](https://docs.astral.sh/uv/), NVIDIA drivers and a CUDA GPU with BF16 support. The Windows build was exercised on an RTX 5090 with 32 GB. Allow room for about 11.2 GB of model files plus the Python environment and installer cache. No model is downloaded when rendering or replaying. Run the first command only to install, and the second for a local verification.

The isolated worker checks available GPU memory before loading. With at least 24 GiB free it constructs the large diffusion transformer directly on the GPU, avoiding an extra temporary copy in system RAM. Smaller configurations use the original loader. The 24 GiB threshold only selects this optimization. All paths use the pinned, verified weights. Keep the saved waveform for reproducible replay across hardware and loader changes.

```sh
python scripts/moss_setup.py --install
python scripts/moss_setup.py
```

The installer creates a separate Python 3.12 environment under `~/.local/share/cuppa-sfx/venv` and stores weights under `moss-v2` alongside it. Set `CUPPA_SFX_HOME` to a trusted, dedicated directory to change this location for setup and generation. It uses [pinned upstream code](https://github.com/OpenMOSS/MOSS-TTS/tree/6d24d68d3cb785c9ce8b627e18e1ae83c162c7f0/moss_soundeffect_v2) and [model revision 517659d](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0/tree/517659da401f2702565ddafda9379efc7ccfc6ab). Model file hashes are checked before inference. The model card lists Apache 2.0. Upstream code and weights remain separate from this GPLv3 skill and the audio library.

## Make and keep a take

```sh
python scripts/synth.py neural --prompt "One old interior door opens slowly with a dry uneven creak. Close in a quiet room." --seconds 3.5 --takes 4 --seed 418 -o out/door.wav
python scripts/synth.py neural --recipe out/door_02.json --source out/door_02.source.wav -o out/choice.wav
```

Use one audible action, a recording perspective and a decay. Generate two to four candidates before layering. The prompt may get the count, movement or microphone distance wrong. Reject extra impacts, doubled attacks, voices, noisy gaps and abrupt endings. Keep a little lead before the first contact. The worker loads once per batch of 1–12 consecutive seeds. Free text defaults to 4 seconds, mono, seed 1, 100 steps and guidance 4. Use 0.5–30 seconds in tenths. The worker uses PyTorch eager mode for Windows compatibility.

Each output has a plain 48 kHz PCM16 master, a full length mono `.source.wav` peak scaled before processing, and a JSON recipe with the SHA-256 of that source. Choose a new output name every time. Keep all three files. Without `--source`, a recipe runs the model again and GPU results can vary. A new seed can move the action outside an old trim. Remove `start` and `end` when searching for a new performance. With `--source`, the engine verifies the saved audio and skips the GPU. Keep the generation fields intact as provenance. Only edit the mix fields below. A silent or mismatched selection is rejected.

## Shape the sound after selection

| Fields | Practical starting point |
| --- | --- |
| `start`, `end` | Seconds in the original source. Leave room at the end for reflections. The selection bounds the final render. |
| `material`, `body_db` | Try `timber`, `steel` or `shell` at −24 dB for a resonant body, or `none`. A bounded hardening spring handles the lowest mode. Damped modes add upper resonance. Turn this down if the event acquires an unrelated note. |
| `air`, `highpass` | Try 0.01–0.04 for a little broadband motion. The noise follows the source energy with seeded chaotic amplitude variation. Start the high-pass near 25 Hz and raise it only to remove unwanted rumble. |
| `paths` | Each return is `[extra metres, level dB, low-pass Hz, pan]`. A 3.43 m detour adds 10 ms at 343 m/s. Try `[[2.1,-19,6500,-0.7],[4.3,-17,4400,0.8]]` for nearby walls. Use fewer and darker returns when the source already has a tail. |
| `pass_by` | For a moving sound with pitch and distance already in the take, pan the direct sound across the stereo field. The reflections stay at their wall positions. Mono ignores this control. |
| `stereo`, `peak_db`, `fade_in_ms`, `fade_ms` | A centred dry source alone plays equally in both channels. Peak defaults to −4 dBFS. The tail fade defaults to 15 ms. The onset fade defaults to 1 ms or the tail fade if shorter. Try a 150–300 ms onset for a distant approach. |

For example, set `"pass_by": {"closest_s": 2.5, "speed_mps": 24, "offset_m": 9, "width": 0.75}` to cross the centre 2.5 seconds after the start of the trimmed clip. Place the crossing at the audible pass, which may fall between the peak of the engine sound and the tyre rush. A negative speed reverses direction. Increasing the roadside offset slows the transition. Width controls the maximum lateral spread from 0 to 1. Treat speed and distance here as staging controls. The engine preserves the timing and Doppler shift of the source.

These are approximate resonances and explicit reflection paths. There is no scene geometry solver. Listen first with processing off. Check the result in mono, at low level and on repeated triggers. Match loudness before judging a change and leave headroom for overlapping events.
