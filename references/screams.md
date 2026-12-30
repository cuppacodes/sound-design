# Designing a scream

For editable pitch, throat resonance, airflow and interruptions, see [voice controls and examples](voice-controls.md).

Start with the event. A jump scare needs a fast interruption. Prolonged fear needs a reason to keep making sound. For the first, start with [fright_v7](../scenes/fright_v7.json). For the second, try [panic_v7](../scenes/panic_v7.json). The [environment guide](environments.md) explains how to replay the performances and solo the stems. Start low, especially with the raw sources.

## Direct the voice in time

| Intended reaction | Try first | If it sounds wrong |
| --- | --- | --- |
| Sudden fright | One short catch, a fast opening vowel and a cut to air. Try 0.4–0.8 s of loud voice. | If the gasp predicts the surprise, move it after the cry. |
| Panic that escalates | Two or three uneven attempts, then one longer call that reaches a different register. Leave the first gaps dry. | If it sounds like laughter, remove the repeated pitch reset and let the last call carry through. |
| Sustained alarm | Try 1.4–2.2 s. Let the pitch settle. Change one thing in the middle, such as mouth opening or the balance of rasp to clear tone. | If it sounds like a siren, keep the attack and vary the vowel or ending before adding pitch bends. |
| Losing air | Fade voiced energy into an audible leak or a brief irregular tail. Place the next intake after the effort. | If the voice and recovery sound like two people, shorten the overlap and match position, tone and room. |

These timings are editing trials. They exclude any lead-in and reverb. For a longer call, keep the initial attack and last release roughly fixed in seconds. Extend the middle first. A decisive stop, a falling pitch and a noisy break are three different endings. Audition each separately. For repeated events, change the spacing and the ending before randomizing the pitch.

## What to imitate

**Vocal folds and airflow.** Air pressure powers the vibration. Fold stiffness, tension, effective vibrating mass and contact affect the repeating pulse. Its rate is the fundamental frequency (F0). A brighter or louder cry can happen with little change in F0. For a more forceful onset, first steepen the rise and briefly strengthen upper harmonics. For a register change, try a short interruption with a different balance of harmonics afterwards. Audio alone cannot establish tissue motion or injury. See [Zhang on voice mechanics](https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481/).

**Mouth and throat.** The vocal tract selects bands of energy called formants. A shorter tract tends to spread these resonances farther apart. Jaw opening and tongue position also move individual bands. At very high F0, widely spaced harmonics can make formants hard to measure. A loud peak can be a harmonic. Check the spacing between several peaks before copying a pitch. See [children's vowel measurements](https://pubmed.ncbi.nlm.nih.gov/10622522/) and [voice development](https://pmc.ncbi.nlm.nih.gov/articles/PMC2597712/).

**Roughness.** A clear high shelf can sound human. A rough patch may have no single trackable F0. [Arnal et al.](https://pubmed.ncbi.nlm.nih.gov/26190070/) found strong modulation in the 30–150 Hz range in screams. This describes fluctuations in energy. Keep that control separate from vocal pitch. Try a short uneven burst of grit, a pitch jump or a subharmonic interval one at a time. Constant tremolo can sound mechanical. A missing pitch estimate alone cannot identify chaos, doubling or a register change. See [Anikin on analysis and manipulation](https://pubmed.ncbi.nlm.nih.gov/40176526/) and [perceptual tests](https://doi.org/10.1080/09524622.2019.1581839).

## Cast the voice before mixing

Age and sex give context for casting. The target is a believable individual. Compare at the same effort and level. The developmental and ageing studies below concern the voice more broadly. They do not give scream settings by demographic group.

- **Children.** For a smaller voice, try wider formant spacing while holding F0 fixed, then audition a second pitch. Keep one clear version and one rough version. Avoid applying adult sex differences to a child or shrinking the entire performance in time.
- **Adolescents.** Growth is uneven. [A study of 532 adolescents](https://pubmed.ncbi.nlm.nih.gov/27062936/) found stronger links between puberty, vocal-fold and tract length, F0 and formant position in males. Try separate changes in resonance and pitch. A crack is an event, never a requirement.
- **Adults.** Test both a lower, fuller onset and a high release for either sex. Male voices can reach high registers. Female voices can produce low, rough calls. [Nonverbal pitch ranges](https://pmc.ncbi.nlm.nih.gov/articles/PMC10613903/) extend well beyond speech. [Perception experiments](https://pubmed.ncbi.nlm.nih.gov/33854835/) link higher pitch with perceived fear and duration and roughness with other emotional judgements. Check whether a high, smooth take reads as joy.
- **Older adults.** Keep a strong, clean take as a control. Compare it with one that lets more air through at the end or varies slightly in stability. Avoid a compulsory tremor, weak voice or downward pitch shift. [A review of voices over 50](https://pubmed.ncbi.nlm.nih.gov/32083980/) found differences in perceived roughness and instability, with some older groups showing higher F0.

## What the listening tests changed

The [Deeply sample on OpenSLR](https://www.openslr.org/99/) (CC BY-NC-ND 4.0) contained 51 files labelled screaming from 31 speakers aged 12–55. There were 44 female-labelled clips from 25 speakers and seven male-labelled clips from six. All five speakers under 18 were female. Only one person was over 50. Several people appear repeatedly. The recordings were made on phones. These are examples of vocal choices, unsuitable for estimating population norms or isolating age and sex effects.

| Example | What stood out | Try in the edit |
| --- | --- | --- |
| Same female speaker, 33 | A 0.69 s call near 1,500 Hz and a 1.85 s call near 1,446 Hz both held fairly steady. | Keep one register and change the time spent sustaining it. |
| Male speaker, 23 | Three bursts of 0.19, 0.15 and 0.13 s preceded a 0.99 s call. Estimated medians rose from about 550–590 Hz to 760 Hz. | Change the number of attempts and the height of the last call independently. |
| Two male speakers, 33 | One full vowel sat near 346 Hz for 1.93 s. A different speaker gave a brief high squeal with a less certain pitch. | Audition different registers before filtering for size. |
| Younger and older voices | A 15-year-old sustained a bright call for 2.12 s. A rough 12-year-old call and a strongly textured 55-year-old call both defeated reliable pitch tracking. | Preserve the texture and time the breaks by ear. Leave doubtful pitch blank. |

At a relative threshold of −20 dB the median longest loud span per file was 1.36 s. Changing the threshold to −16 or −24 dB moved it to 1.24 or 1.42 s. Six of 51 longest spans lacked enough support for an F0 estimate at all three thresholds. The five additional [CAN Lab examples](https://caneuro.github.io/blog/2020/study-avs-scream/) covered fear, anger, pain, sadness and joy. The bright, lifted joy call is a useful check against accidentally making a cheer. Those examples were excluded from the timing counts. No external recordings are bundled or used as synthesis layers.

**One actor, two emotions.** A separate comparison used all ten fear bursts and the same ten actors' neutral vowels from [Montreal Affective Voices](https://zenodo.org/records/17060901), five men and five women. These are acted responses. Some are quick exclamations. Only five pairs had a supported median in both files. Two actors with nearly identical neutral pitches (210 and 214 Hz) went to very different places in fear (427 and 1,091 Hz). The same five pairs passed at all three thresholds. This is a reason to cast by performance and audition multiple registers for each actor. Do not apply a fixed multiplier to a speaking voice.

## Repeat the checks

**On the engine.** Start with [vowel.json](../presets/vowel.json) or a V7 `voice` layer. A 36-way control test crossed three pitch targets (370, 780, 1140 Hz), three formant multipliers (0.90, 1, 1.12), two lengths (0.6 and 1.8 s) and two `breath` amounts (0.08 and 0.22). With `opening` enabled, multiply only the first two entries of each moving formant. Keep bandwidth and gain fixed. Try `rasp` at 0.185 and no vibrato. Rise from 0.69 times the target to 1.05 times in 150 ms, settle by 260 ms, then taper over the last 135 ms. Convert each time to a fraction of the chosen duration. The vowel colour changed while the measured median stayed within 2% of the target in all 36 trials. These are diagnostic vowels. A long smooth one can still sound like a whistle. For a foreground performance, audition the dry takes.

**On saved performances.** V7 `semitones` changes playback speed, pitch, resonance and the source time consumed together. Choose a different take for a major change of voice. `fright_v7` uses only the first burst in `shock_cry`. The two bursts in the source are about 0.55 and 0.70 s. The main burst in `breaking_cry` is about 1.57 s. Do not copy the full master length into a vocal envelope.

**Optional measurement.** [The probe](../scripts/cry_probe.py) reads local dry mono PCM16 WAVs, 8–96 kHz and 0.1–30 s. Use a separate environment with NumPy and [Parselmouth](https://parselmouth.readthedocs.io/en/stable/). Rendering does not need Praat. From the skill folder, with the audio library checked out beside it, run

```sh
uv run --no-project --with numpy --with praat-parselmouth==0.4.7 python scripts/cry_probe.py ../audio-library/scenes/shock_cry.source.wav ../audio-library/scenes/breaking_cry.source.wav
```

The probe compares 10 ms RMS blocks with the loudest block, joins gaps up to 60 ms and drops spans shorter than 60 ms. Repeat with `--threshold-db -16` and `--threshold-db -24`. Listen for breaths or noise being counted. Each JSON line reports span boundaries, estimated median F0 and medians for three equal groups of pitch frames. `supported_pct` is the share of frames kept, not a probability of correctness.

The two [Praat methods](https://praat.org/manual/how_to_choose_a_pitch_analysis_method.html) use autocorrelation and cross-correlation with 5 ms steps and a 90–2400 Hz search. Both need strength of at least 0.6 and must agree within 0.7 semitone. A 30 ms Hann spectrum must show amplitude within 20 dB of its peak near the proposed F0 (within 18 Hz or 3.5%, whichever is larger). Medians need at least four supported frames and half of their group. This conservative rule can reject a genuine missing fundamental and still miss octave errors. Inspect the spectrum for surprising results. Never infer age, sex, diagnosis or emotion from the numbers.
