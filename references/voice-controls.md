# Voice controls for the V7 scene mixer

For a believable [human reaction](voices-animals.md), start with a saved performance. Listen for the catch of breath, the pitch turning and the instant the throat lets go. Keep those landmarks while editing. Use the procedural larynx for stylized calls or an explicit request to work entirely from a seed. Both run locally on CPU. Keep the gain low for the first listen.

## Hear the difference

| Listen for | Scene | Source |
| --- | --- | --- |
| A sharper lift into the top note | [startle_high_v7](../scenes/startle_high_v7.json) | Same takes, room, timing and loudness target as [fright_v7](../scenes/fright_v7.json) |
| The voice catching while air continues | [panic_break_v7](../scenes/panic_break_v7.json) | Same takes, room, timing and loudness target as [panic_v7](../scenes/panic_v7.json) |
| High call, abrupt register drop and two breaths | [larynx_v7](../scenes/larynx_v7.json) | Entirely procedural |
| Lower, rougher effort with a second push | [hoarse_v7](../scenes/hoarse_v7.json) | Entirely procedural, including a quiet second layer following the cry |

```sh
python scripts/synth.py scene larynx_v7 --stems -o out/high.wav
python scripts/synth.py scene hoarse_v7 --stems -o out/low.wav
python scripts/synth.py scene panic_v7 --library ../audio-library -o out/base.wav
python scripts/synth.py scene panic_break_v7 --library ../audio-library -o out/broken.wav
```

Use the [audio library](https://github.com/cuppacodes/audio-library) checkout as the library root for saved takes. The [environment guide](environments.md) explains the scene file and stem timing. Edit a copy of the JSON, then pass that path in place of the scene name. The original source checksums stay valid.

## Close the lips during a take

Use `vocal.lips_closed` on a saved performance. At 0 it leaves the take alone. At 1 it softens the upper harmonics and emphasizes a broad low hum. The same change applies to added airflow. It preserves the timing and pitch of the input. It cannot supply a missing low register or reliably hide words. Choose a naturally low, wordless source for a mutter.

```json
{
  "vocal": {
    "lips_closed": [[0, 0.88], [0.24, 0.72], [0.36, 0.08], [0.69, 0.13], [1, 0.5]],
    "airflow": [[0, 0.01], [0.52, 0.03], [0.82, 0.14], [1, 0.04]]
  }
}
```

In this example the mouth opens a third of the way into a push and lets the breath out. Times are fractions of the trimmed layer. For a murmur, try 0.7–0.95 across two uneven pulses, leaving a short opening on the stronger one. Solo the dry layer first. A room or wall can be added later with the mixer. Keep the mouth control separate from the procedural larynx's `opening` and vocal fold `closure`.

## Build a call without samples

Put the following object in the scene's `layers` under a name like `cry`. Allow at least 1.8 s for the voice and a short room tail. Every control accepts a number or a list of [time fraction, value] pairs. Times run from 0 to 1 within this layer and must increase.

```json
{
  "source": "larynx",
  "at": 0.12,
  "duration": 1.1,
  "attack_ms": 24,
  "release_ms": 140,
  "controls": {
    "pitch_hz": [[0, 265], [0.12, 513], [0.28, 661], [0.55, 625], [0.61, 425], [0.82, 454], [1, 244]],
    "closure": 0.62,
    "instability": [[0, 0.54], [0.3, 0.18], [0.55, 0.8], [1, 0.45]],
    "resonance": 0.94,
    "opening": [[0, 0.25], [0.19, 1], [0.58, 0.7], [0.71, 0.94], [1, 0.32]],
    "airflow": [[0, 0.11], [0.48, 0.04], [0.58, 0.33], [0.8, 0.12], [1, 0.5]],
    "breaks": [[0.52, 0], [0.55, 1], [0.59, 1], [0.64, 0]]
  }
}
```

- **Vibration.** `pitch_hz` (75–1800) drives the pulse clock. `closure` (0–1) makes the return of the glottal pulse quicker as it rises. `instability` (0–1) adds uneven intervals, amplitude fluctuations and alternating pulse strength. Try changing each separately with the same seed.
- **Throat.** `resonance` (0.7–1.4) scales all five filter centres. Below 1 gives a larger sounding tract. `opening` (0–1) moves them between closed and open vowel targets. Keep the pitch curve fixed while changing these. A smaller-sounding voice can still have a low opening pitch.
- **Airflow.** `airflow` (0–1) adds shaped noise. Raise it at the onset or release. A separate layer with `breaks` set to 1 and some airflow makes a breath. Use the layer's volume envelope for an inhale or a fading exhale.
- **Breaks.** `breaks` (0–1) fades the voiced component out while the pulse clock keeps running. The example fully interrupts voicing for 44 ms. Air can pass during that interval. For a register change, put a pitch step inside the break. A permanent full break with no air produces silence and the mixer rejects it.

## Reshape a dry take

Put a `vocal` object on the saved layer next to `source`, `trim` and `duration`. Keep the voice separate from the room and recovery layers. The controls below act on the layer after any existing playback-speed edit.

```json
{
  "vocal": {
    "pitch_st": [[0, 0], [0.35, 1.5], [0.55, 1.2], [0.6, -2.0], [1, -1.3]],
    "resonance": 0.92,
    "airflow": [[0, 0], [0.46, 0.06], [0.57, 0.38], [1, 0.1]],
    "breaks": [[0.52, 0], [0.55, 1], [0.59, 1], [0.64, 0]]
  }
}
```

`pitch_st` ranges from −7 to +7 semitones. It shifts a performance with overlapping, waveform-aligned grains. Output duration stays fixed. Individual transients can move slightly. `resonance` adjusts a smoothed spectral envelope independently of the grain shift. This is approximate, particularly on very high calls with sparse harmonics. The same ranges for `resonance`, `airflow` and `breaks` apply. Added air follows the dry energy. A break attenuates the entire saved signal including any noise already in it. Airflow cannot fill a long silent region. Use a separate breath layer there.

To hear one control, keep all others neutral. The defaults are 0 semitones, 1 resonance, 0 added air, 0 interruption and 0 lip closure. An empty object leaves the take unchanged. The older `semitones` setting still changes playback speed and available source length. Use `gain_db` for constant level changes because the mixer normalizes the source before applying gain.

## Listen before choosing

Compare the same room and level in stereo, then mono. If the performer splits into two voices, mute the supporting layer. If the vowel turns metallic, reduce the envelope shift. If a drop feels like an edit, widen the break ramps and carry a little breath through. For a human foreground scream, compare against the original performance. The glottal model is a sound-design approximation and can sound stylized. See [scream research and the optional measurement tool](screams.md) for what the controls can plausibly represent.
