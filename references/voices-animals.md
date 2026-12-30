# Human reactions and animal calls

For human effects, give the performer an action and a breath, without a line to say. A listener should hear someone straining, catching their breath or protesting under their breath without being able to quote them.

## Direct one gesture

| Event | Start | Turn | Release | Reject if it sounds like |
| --- | --- | --- | --- | --- |
| Taking a hit | Abrupt loss of air on contact | Short, low voiced squeeze | Air rushes out, then a late recovery | A prepared shout before contact |
| Pushing or lifting | Small inhale, brace, momentary hold | Rough tone grows with the load | Mouth opens, voice dies before the air | A vowel held at a steady pitch |
| Startle | Interrupted breath | Brief leap in register | Sudden cut and one uneven inhale | Two unrelated people |
| Sustained panic | Intake with enough room to accelerate | Pitch overshoots, catches and loses strength | Air outlasts the last voiced part | A siren or a fade on a steady note |
| Out of breath | One close, sharp intake | Second breath arrives too soon | A longer, less voiced exhale | An identical sample on a timer |
| Muttering | Quiet nasal onset | Two or three uneven pitch pulses, one stronger | Lips close and the last pulse trails off | A recognizable word, tune or constant buzz |

For a yelp or longer panic, use [Designing a scream](screams.md). Compare with the [startle](../scenes/startle_high_v7.json) and [broken panic](../scenes/panic_break_v7.json) at matched loudness. Choose a naturally different register before trying a large pitch shift.

## Start with a V7 performance

Use the [audio library](https://github.com/cuppacodes/audio-library/tree/main/scenes) with the [V7 mixer](environments.md). Play the finished mixes first at low volume. The original room takes include other vocal sounds outside the edits. Keep the trimmed layer boundaries when using the murmurs.

| Pair | What to listen for | Editing cue |
|---|---|---|
| [Low grunt](../scenes/effort_v7.json) · [Heave](../scenes/heave_v7.json) | A short push versus a held squeeze | Solo the throat and exhale. The low grunt has a quiet synthesized support. Turn it down if a second pitch stands out. |
| [Winded](../scenes/winded_v7.json) · [Panting](../scenes/panting_v7.json) | Immediate air loss versus breathing that fails to settle | Move the first push to the contact. Leave the recovery breaths unequal. |
| [Mutter](../scenes/mutter_v7.json) · [Behind a door](../scenes/murmurs_v7.json) | Closed lips nearby versus multiple voices across a barrier | Keep the lip movement on the source. Switch off the wall if the game supplies the barrier. |
| [Yelp](../scenes/yelp_v7.json) · [Outcry](../scenes/outcry_v7.json) | A short interruption versus a sustained cry with a natural break | Compare the first intake, the voice and the next breath separately. |

```sh
python scripts/synth.py scene heave_v7 --library ../audio-library --stems -o out/heave.wav
python scripts/synth.py scene mutter_v7 --library ../audio-library --stems -o out/mutter.wav
```

For a positional game sound, sum the centered voice and breath stems without the room return or ambient beds. Check the level again after summing. The mixer's `--mono` folds down every included layer, so a mono mix alone still contains the room.

## Build a usable set

1. **Find the dry reaction.** Generate a few [local effect takes](neural.md) or use authorized performances. Describe a single action, distance and ending. Example direction for a strain is “One adult pushing a stuck door, a low involuntary grunt that opens into a sharp exhale. Isolated close voice, no words.” Avoid quoting even an interjection in the prompt.
2. **Listen without a label.** Discard recognizable words, doubled performers, embedded music and unrelated impacts. Audition from the attack through the first quiet patch. Reject the take if an edit would have to invent the main gesture.
3. **Choose the sync point.** Align the squeeze with the hit or the strongest strain with the peak load. In a reactive trigger keep the lead short. When animation can anticipate contact, let the brace play earlier. Put long recovery breaths on a separate event if an action can be interrupted.
4. **Shape the mouth and air.** Use the [saved voice controls](voice-controls.md#close-the-lips-during-a-take). Try closing the lips on the brace and letting them open as the air escapes. Keep natural cracks. Add a little airflow only where the dry voice has energy. Use a separate breath when the dry take has already fallen silent.
5. **Leave space for another person.** For a wordless exchange choose two distinct timbres. Offset the response, let one interruption overlap and leave one pause unanswered. Give each a stable position in the same room. Apply `wall` to both only after the exchange makes sense close up. Check that the quiet voice survives the wall at game level.
6. **Check the variants.** Play them quietly in mono, repeat a single event and trigger two close together. For repeated hits, rotate different attacks and durations before randomizing pitch. Keep one character's apparent size, breathing and distance consistent. Supply dry audio for a game that adds its own acoustics.

## Diagnose the voice

[Praat's source–filter overview](https://praat.org/manual/Source-filter_synthesis.html) separates vocal excitation from the resonances shaping it. [KlattGrid](https://praat.org/manual/KlattGrid.html) gives specific controls for voicing, aspiration, frication and the filtering of those sources.

| Heard problem | Change first | Preserve |
|---|---|---|
| Cartoon voice after a pitch edit | Reduce the shift and adjust resonance separately | Original timing and breath |
| Thin robotic growl | Vary the strength of voicing across the effort and carry air through the release | One coherent pitch contour |
| Mumble becomes a word | Replace the offending dry fragment with a closed-mouth sound | Pauses and conversational inflection |
| Mumble is buried even close up | Ease lip closure on just the stressed pulse before raising gain | The contrast between open and closed |
| Scream sounds doubled | Mute supporting voices and shorten the early reflections | The lead's natural pitch break |

## Playback channels

**Radio or intercom.** Keep the clean take. On a copy, try a restricted band, gentle level control and a little speaker distortion. A rough initial experiment is 300 Hz to 3.4 kHz for a narrow channel. Widen it if the breath disappears. Gate hiss by transmit state, give the switch a separate click and avoid chopping the onset of a grunt or the recovery after a cry. Match clean and processed loudness when comparing. For live FiveM voice, follow the [Cfx voice guide](https://docs.fivem.net/docs/scripting-manual/voice/). Check NativeAudio and the existing voice resource. Restore the prior submix when the effect ends. Use `-1` to clear it if none was active. Avoid processing the same signal twice.

## Animal and creature calls

Identify the species or fictional anatomy, behavior, distance, whether the animal is moving, and who it is responding to. For a real species, inspect a lawful reference for that behavior. An alarm call and contact call can differ more than two individual takes. [Bark discrimination research](https://pubmed.ncbi.nlm.nih.gov/19596426/) supports treating caller and context as distinct.

Make a short score of **onsets, gaps, syllable contours, noisy portions and breath resets**. Measure the phrase before attempting the timbre. A recognizably correct phrase often survives a small tonal error. A generic repeated chirp is hard to rescue with EQ.

- **Mammal.** Track fundamental contour where periodic and broad resonant bands where visible. Treat apparent size, effort and pitch as related but distinct controls. Do not label every harmonic as a formant. High-pitched or very short calls may give too few harmonics to infer tract shape confidently. See [vertebrate formant analysis and its pitfalls](https://pubmed.ncbi.nlm.nih.gov/40189499/).
- **Bark.** Try a pressure onset, brief voiced or rough center and breath release as one gesture. Hold the apparent individual constant across a bout. Change spacing and intensity in response to the stimulus. Use a short isolated alert for a single bark request.
- **Growl or roar.** Give the lowest layer the performance contour. Add a rougher band that swells with effort and a separate air release. If it sounds like an engine, break the steady repeating pulses and articulate the mouth. If it sounds like several animals, align the layers' breaths and start times.
- **Bird.** Trace a syllable as pitch against time, with its own amplitude envelope. Use a narrow source for a whistle. For a trill, copy the actual internal rhythm and pitch resets. Use overlapping sources only when justified. Some songbirds switch between sides of the syrinx in species-specific ways, as shown for the [Bengalese finch](https://pubmed.ncbi.nlm.nih.gov/22479543/). One fixed pair of detuned oscillators is a poor general model.
- **Insect or frog chorus.** Model one caller first. Separate pulses within a chirp, chirps within a phrase and gaps between phrases. Stagger individuals in space, reserve quiet patches and vary rate slowly. Follow species evidence before linking call rate to temperature.
- **Fictional creature.** Choose a believable air supply and body. Use one dry gesture as the timing master. Shape a throat layer and a quieter complementary texture around that gesture. Keep feet, wings, jaw contact and habitat independent. For a large source, test slower articulation and lower or more closely spaced resonances before adding sub-bass.

**Example brief.** One medium-sized dog giving a single short alert bark toward a nearby movement. Heard from a few metres outdoors, with a firm onset, a short voiced body and a little air at the end. Quiet surroundings. No growl, second dog, reply or collar.

**Check.** Blind-test words, behavior and perceived number of callers. Audition near and far, in mono and under the busiest background. A product meant to say one word, bark once or gasp once must end before a new phrase starts. State when species accuracy is only an approximation.
