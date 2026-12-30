# Speech, effort and animal calls

For a startled yelp, escalating panic or a sustained alarm call, use [Designing a scream](screams.md). Separate the duration of the voice from the breaths and room tail. Audition different registers before choosing pitch or resonance for a character.

## Human speech

Begin with intent, exact words, addressee, distance and available breath. Someone withholding a warning sounds different from someone calling across a road. Choose the important word, where the breath starts and ends, and what the listener must understand under other sounds. Keep each speaker dry and separate. Preserve approved voices and performances. For new speech through Sound use its speech and voices guide. Keep words in the transcript, performance in the direction and channel processing in the mix.

**Example direction.** Close conversational distance. The speaker has just climbed stairs and is trying to stay quiet. One controlled breath, a brief warning with the emphasis on the last location word, then a short release of air. Dry natural voice. Exact text supplied separately.

### Decide which control to move

[Praat's source–filter overview](https://praat.org/manual/Source-filter_synthesis.html) separates vocal excitation from the resonances shaping it. [KlattGrid](https://praat.org/manual/KlattGrid.html) gives specific controls for voicing, aspiration, frication and the filtering of those sources.

| Heard problem | Change first | Preserve |
|---|---|---|
| Every phrase sounds read aloud | Place stress and pauses around meaning. Vary duration before adding a pitch gesture. | Words and intended accent |
| Cartoon voice after a pitch edit | Change fundamental pitch independently from the spectral envelope or reduce the shift. | Vowel identity, consonant timing and breath |
| Voice lacks effort | Shape onset, breath budget, vowel strength and release together. | Vocal identity and intelligibility |
| Thin robotic growl | Vary periodicity across the phrase and mix a quiet air or noise component driven by the same effort. | One clear pitch contour |
| Unclear consonants | Temporarily remove denoising, long reverb and heavy compression. Reduce masking in competing layers. | Fricatives, stop releases and final syllables |

For a stylized voiced sound, start with a band-limited pulse source, an animated fundamental and several resonances guided by an appropriate vowel reference. Crossfade between vowel targets. Add air with its own envelope. Use noise shaped around constrictions for fricatives and short closures and releases for stops. Do not send all consonants through the same voiced oscillator. For intelligible speech, an actual performance or speech synthesizer usually saves rebuilding these articulations.

**Effort without words.** For a lift, mark preparation, load, peak strain and relief. Shape air first. Place a short voiced component only where tension peaks and let the release regain breath. For a startled reaction, a sudden intake and a cutoff may carry the action. Remove unintended speech or extra breaths. For interrupted gameplay, a long recovery breath belongs to the completion event.

**Radio or intercom.** Keep the clean line. On a copy, try a restricted band, gentle level control and a little speaker distortion. A rough initial experiment is 300 Hz to 3.4 kHz for a narrow channel. Widen it when location words or numbers disappear. Gate hiss by transmit state, give the switch a separate click, and avoid chopping the first or final consonant. Match clean and processed loudness when comparing. For live FiveM voice, follow the [Cfx voice guide](https://docs.fivem.net/docs/scripting-manual/voice/). Check NativeAudio and the existing voice resource. Restore the prior submix when the effect ends. Use `-1` to clear it if none was active. Avoid processing the same signal twice.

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
