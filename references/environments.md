# V7 environment mixer

[Research, design choices and listening tests](environment-research.md) · [Audio files](https://github.com/cuppacodes/audio-library/tree/main/scenes) · [Earlier V6 source generator](neural.md)

Work from the skill folder with Python and the regular [engine dependencies](engine.md). This is an offline 48 kHz renderer. Playback and editing need no model, GPU, network call or audio plugin. Start with low playback volume. Some examples contain abrupt gunfire, adult shouting, fear and horror sounds.

## First render

```sh
python scripts/synth.py list
python scripts/synth.py scene rumble_v7 -o out/underfloor.wav --stems
python scripts/synth.py scene span_v7 -o out/bridge.wav --seed 91
python scripts/synth.py scene chopper_v7 -o out/rotors.wav --mono
python scripts/synth.py scene flyby_v7 -o out/flyby.wav --target-lufs -24
```

These four scenes use procedural sources only. A JSON sidecar records the settings, including a mono fold if requested. Use a fresh output name each time. The stereo master is the default. The optional sibling `.stems` folder contains each direct layer and the shared `room_return`. Sum at unity to reconstruct the mix within PCM rounding. The peak ceiling can lower the whole bus. If a separate stem would overload, reduce `master_db`.

## Scenes with saved performances

Download the [audio library](https://github.com/cuppacodes/audio-library) once or use the WAV sources in its [catalog](https://raw.githubusercontent.com/cuppacodes/audio-library/main/catalog.json). The checkout root defaults to `~/audio-library`. Point `--library` at the directory containing `neural/` and `scenes/`. The rest of the library is optional when using individual files. Keep those directory names.

```sh
python scripts/synth.py scene train_v7 --library ../audio-library -o out/train.wav
python scripts/synth.py scene argument_v7 --library ../audio-library --stems -o out/wall.wav
python scripts/synth.py scene out/wall.json --library ../audio-library --mono -o out/wall-fold.wav
python scripts/synth.py scene fright_v7 --library ../audio-library --stems -o out/startle.wav
python scripts/synth.py scene panic_v7 --library ../audio-library --stems -o out/panic.wav
```

| Start here | Keep | First edit to try |
| --- | --- | --- |
| `rumble_v7` | Low pressure and air in a continuous loop | Lower the pipe and vent together to put the listener further underground |
| `train_v7` | One train overhead with structural vibration | Lengthen the deck release to move from pavement to a resonant underpass |
| `helicopter_v7` | Rotor pulse and the crossing point | Narrow the pan arc to imply altitude |
| `jet_v7` | The existing pitch sweep and low tail | Reduce the close detail for a distant roll |
| `distant_shot_v7` | A single recognisable onset with delayed returns | Change `blocks` to `open` at the same master gain |
| `shootout_v7` | Two distinct report sources and a lull | Rearrange `at` times in groups. Leave headroom for overlapping tails |
| `argument_v7` | Two adult voices and a shared barrier | Compare the voices with `wall` on and off at equal perceived level |
| `effort_v7`, `heave_v7` | Two [wordless grunts](voices-animals.md#start-with-a-v7-performance) with different effort and release | Line up the squeeze with the load |
| `winded_v7`, `panting_v7` | Air knocked out versus a series of short breaths | Adjust the recovery independently of the first attack |
| `mutter_v7`, `murmurs_v7` | A closed-mouth reaction and a muffled exchange | Try the lip control up close before adding the barrier |
| `yelp_v7`, `outcry_v7` | A startled cry versus a longer scream | Preserve the break and leave space for the next breath |
| `fright_v7` | A quick gasp, startled yelp and two recovery breaths | Move the cry and strain together to meet the action |
| `panic_v7` | A longer scream that catches, opens up and runs out of breath | Lower the strain layer first if it sounds too harsh |
| `scream_v7` | The original high, sustained stairwell shriek | Lower the room send to bring the voice forward |
| `creature_v7` | The first choice for a tunnel encounter, with breath and a broken snarl | Keep the saliva and air intact when deepening the call |
| `stalker_v7` | A rasping close encounter in the trees | Widen the change in bearing as the mouth moves past the listener |

### Directing a scream

Start with a wordless performance and use the [voice controls](voice-controls.md) to edit the saved layer. For matched comparisons, pair `fright_v7` with `startle_high_v7` and `panic_v7` with `panic_break_v7`. The library-free `larynx_v7` and `hoarse_v7` illustrate stylized synthesis.

Play the dry cry quietly before adding the room. A steady high pitch can work. If it sounds like a siren, try a change in vowel or an interruption in the airflow. For a surprise, audition a short performance first. Cutting a sustained note short often loses the release. See [Designing a scream](screams.md) for age, pitch, duration and a way to measure dry takes.

In `fright_v7` and `panic_v7`, solo `cry`, then bring in `strain` until the peak starts to fray. If you can hear two people, back it down. Keep the intake and recovery near the same position as the mouth. When changing the duration, leave room for the first breath after the voice drops. Check the mix in mono and at the same loudness as the original.

## A recipe you can change

Save this as `steps.json`. Render with `python scripts/synth.py scene steps.json -o out/steps.wav --stems`. Replace `wood` with `concrete`, `metal`, `glass`, `rubber` or `fabric` while keeping the timing unchanged. To make another performance, move the heel and toe of each step together.

```json
{
  "version": 7,
  "seconds": 3,
  "seed": 84,
  "place": "garage",
  "target_lufs": -25,
  "layers": {
    "ground": {"source": "rumble", "gain_db": -32},
    "feet": {
      "source": "contact",
      "duration": 2.4,
      "controls": {
        "material": "wood",
        "scuff": 0.27,
        "hits": [[0.08, 1], [0.13, 0.37], [0.34, 0.89], [0.4, 0.33], [0.64, 1], [0.69, 0.42]]
      },
      "pan": [[0, -0.5], [1, 0.32]]
    }
  }
}
```

- **Timeline.** Set `seconds` from 0.5 to 60 and `seed` to an unsigned 32-bit integer. Use 1–64 unique layer names. Keep a layer name to retain its random stream across edits. The same seed preserves its dry performance when another layer is added. A new scene seed affects the procedural detail and room. It leaves saved voice and vehicle takes unchanged.
- **Timing.** Use `at` and `duration` in seconds from the listener's perspective. The default duration fills the remaining timeline. Budget time for tails. Set `attack_ms` and `release_ms` on the event. `amp` and `pan` each take a constant or increasing pairs of [fraction of layer duration, value]. The range of `amp` is 0–3. Pan runs from -1 at the left to 1 at the right. Hit times are fractions of the contact layer's duration.
- **Tone and distance.** Use `low` and `high` in Hz for band edges and `gain_db` for direct level before propagation. `distance_m` controls relative attenuation, air colour and the direct-to-room balance. It leaves the scheduled arrival time unchanged. `wall: true` puts a damped barrier with a quieter parallel path before the listener's room. `send_db` adjusts the amount sent to the shared reflections. The `place` choices are `open`, `forest`, `blocks`, `underpass`, `room`, `garage` and `tunnel`.
- **Motion.** On a stationary procedural layer, try `"travel": {"speed": -35, "offset": 26, "closest": 0.5}`. Speed is signed metres per second, offset is the closest range in metres and closest is the fraction of the source timeline. Travel supplies the pan, propagation delay and ground reflection. Use a pan curve for a recorded or generated performance that already moves.
- **Coupling.** `"follow": "roar"` multiplies this layer by a normalized, smoothed energy envelope of an earlier layer named `roar`. It operates on the common timeline. Order the JSON so drivers precede followers. Allow 300 seconds in aggregate for drivers and 300 for requested stems including the room. Keep independent air, footfalls and tails outside the follower.
- **Level.** Choose either `master_db` for constant gain or `target_lufs` for a gated level estimate with a single gain. A target between -50 and -9 is valid. The approximate -1.5 dB oversampled peak ceiling takes priority. Choose fixed gain when listening to relative distance. One automatic target per variant can undo a level cue.
- **Loops.** Set `loop` true only for full-length `rumble` and `air` layers. The engine renders extra time and makes an equal-power join before the wrap. Omit attack and release settings. Use the PCM WAV for playback. Trigger foreground events independently with varied gaps.
- **Delivery.** These are pre-mixed listener perspectives. A mono fold retains any distance filtering, pitch change and reflections. For a live moving emitter, take the mono source with those effects removed and let the game supply them. Use [the builder guide](fivem.md) for native one-shots. Keep loops on an audio path with verified loop support.

### Sources and controls

For `air`, `rumble`, `bridge`, `rotor` and `turbine` tune the layer envelope, EQ and motion. The `controls` object accepts the source-specific arguments below. Curves use the same normalized time convention as pan.

| Source | Example controls | Audible consequence |
| --- | --- | --- |
| `rain` | `{"density": 180, "roof": 0.4}` | More drops and a harder roof |
| `contact` | `{"material": "concrete", "hits": [[0.1, 1], [0.16, 0.38]], "scuff": 0.35}` | A hard contact and a smaller follow-up |
| `cylinder_bank` | `{"rpm": [[0, 850], [0.8, 3200], [1, 2100]], "load": 0.7}` | Engine speed and throttle load vary independently |
| `drag_joint` | `{"motion": [[0, 0], [0.3, 0.1], [0.8, 0.95], [1, 1]]}` | Hinge slip follows motion |
| `throat` | `{"pitch": 68, "size": 1.55, "opening": [[0, 0.2], [0.4, 1], [1, 0.15]], "rasp": 0.7}` | Fold rate and resonance spacing vary independently |
| `voice` | `{"pitch": 171, "formants": [[430, 80, 1], [1230, 152, 0.8]]}` | A voiced vowel for a supporting layer |

These curves control the offline render. Real-time response requires the host to trigger stems or variants from its own game state.

### Getting a new performance

1. Use [local text-to-effect](neural.md) with a short, single-action prompt. Generate several dry sources. For example, `python scripts/synth.py neural --prompt "One low helicopter passing across an open field" --takes 4 --seconds 8 --seed 99 -o out/pass.wav`.
2. Run `python scripts/synth.py shortlist out/pass_01.source.wav out/pass_02.source.wav out/pass_03.source.wav out/pass_04.source.wav`. Add `--like path/to/favourite.source.wav` for a similar action and viewpoint. It expects mono 48 kHz PCM16. It prints a ranked list. Keep the chosen dry take and JSON in the project for future comparisons.
3. Listen. The score flags silence, sustained flat peaks, large DC offsets and active edges. A preferred take adds a comparison of eight spectral bands and twelve timing bins. Colours and coarse motion can match even when the event is wrong. No automatic score verifies realism, wording or identity.
4. Save the selected mono WAV as `scenes/my_pass.source.wav` under your local library. Put its dry generation metadata in the scene's `takes.my_pass` using `model`, `revision`, `prompt`, `seed`, `seconds`, `steps`, `guidance` and `source_sha256` from the generated JSON. Layer it with `"source": "my_pass"`. A name ending in `_v6` resolves under `neural/` instead. Use lowercase letters, digits and underscores, beginning with a letter, up to 32 characters.
5. The mixer verifies the exact source file against its SHA-256. It reads mono, 48 kHz PCM16, applies `trim` in source seconds and plays the requested duration at `semitones` from -12 to 12. Positive shifts use up the take faster. Keep duration within the remaining source. If a take is regenerated, retain its new checksum with the new file.

Keep the skill code and audio library separate. The [library](https://github.com/cuppacodes/audio-library) provides attribution, CC BY 4.0 terms and source files. The engine uses GPLv3.
