# From a reference to a sound model

Use the smallest model that preserves the action. These recipes are practical starting points. Measure the actual source when possible.

## Listen, label, measure

1. **Blind pass.** Describe the action in verbs. Tap the rhythm. Note near/far, apparent size, surface, changes of effort and the first thing that gives the identity away. Name the wrong interpretation to avoid. Listen to the unprocessed reference again at matched level.
2. **Waveform pass.** Mark onset, contact, peak, main release and last audible decay separately. Mark silence the user wants to keep. Label editor regions with cause and time using [a label track](https://manual.audacityteam.org/man/label_tracks.html) or a cue sheet. A peak finder can land on a later ring.
3. **Two spectrograms.** At 48 kHz try a Hann window of 256 samples for timing (5.33 ms duration) and 4,096 for stable tones (85.33 ms, 11.72 Hz bin spacing). Use overlapping frames. Bin spacing alone overstates the ability to separate neighboring tones. Zero padding interpolates the display. [Audacity's window guide](https://manual.audacityteam.org/man/spectrogram_settings.html) explains the trade-off.
4. **Compare changes.** Look for narrow horizontal bands that outlast the strike, groups of lines moving together, diffuse bursts, and periodic gaps. Check several takes or speeds. A persistent line present before the action may be background hum. A sharp line that glides with speed may be the source. A fixed band that flares when excited may be the object or room. Verify by ear with a muted layer or a temporary narrow cut.
5. **Estimate only what is useful.** If near-periodic pulses recur every 8 ms, try 125 pulses/s. For harmonic tones, test the spacing between partials as a pitch candidate even if the fundamental is faint. For a ringing mode, follow one frequency band after excitation ends. A 20 dB fall over 50 ms suggests about 150 ms to fall 60 dB *if* its decay is exponential. Reject measurements buried in room noise, continued contact or a second hit. Track different bands separately.

## Choose a generator

| Observed structure | Start with | Preserve |
|---|---|---|
| A few distinct contacts | Cut or perform individual dry events | Transient shape and time between contacts |
| A ringing object with varied impacts | Short force pulse into damped resonances | Mode frequencies, relative strengths, individual decays |
| A voice, fan, motor or reed | Periodic source plus filtered noise | Phase continuity, changing effort, formants or speed orders |
| Continuous granular motion | Short windowed fragments or pulses driven by contact | Event density, gaps, change of roughness |
| Unpredictable fabric or animal detail | Real or generated isolated takes, sliced at natural boundaries | Articulation and sequence |
| A large background population | Filtered noise, correlated envelopes, occasional discrete events | Scale, shared changes, rare foreground detail |

For physical contact, [FoleyAutomatic](https://www.cs.mcgill.ca/~kry/pubs/foleyautomatic/foleyautomatic.pdf) separates contact forces from the modes they excite. Move the strike point by changing how strongly each mode is driven. Copying one impact at different playback speeds changes the apparent object each time.

### A compact resonator

For a single strike, use a sum of modes with elapsed time `t` in seconds from contact. Start with two or three strong peaks from a reference, then add a weak short high mode if needed.

```text
mode_i(t) = a_i * exp(-ln(1000) * t / T60_i) * sin(2*pi*f_i*t)
output(t) = dry contact + sum(mode_i(t))      for t >= 0
```

Here `T60_i > 0` is the mode's amplitude drop time to one thousandth. See [Smith on audio decay](https://www.dsprelated.com/freebooks/mdft/Audio_Decay_Time_T60.html). For continuous contact, drive a bank of damped resonators with the excitation or convolve it with the summed impulse response. Keep filter state across blocks. A mode rings *after* input stops. Multiplying a click by a sine only during the click cuts the decay short. Limit summed level, especially when pulses arrive faster than the decay.

## Map gestures to modulation

Use one shared gesture with individual responses. For example, increasing load may raise friction level and change roughness while speed shifts the pulse rate. Leave the housing modes stable. Add smaller irregular variations to a slow state change. Locking every control to one sine wave makes the cycle conspicuous.

| Desired change | Control | Common failure |
|---|---|---|
| Breathing or flutter | Smooth gain changes. Try `x * (1 + d*m)` with bipolar `m` and `0 <= d <= 1`. Leave headroom for `1+d`. | Regular modulation gives away a repeating cycle. |
| Pitch drift | Choose a trajectory in cents. Set `f = base * 2^(cents/1200)`. Integrate phase with `phase += 2*pi*f/sampleRate`. | Using `sin(2*pi*f(t)*t)` for a moving frequency introduces an unintended change of pitch. |
| Brightness under force | Open a noise filter or increase high-mode excitation. Smooth changes. | Boosting the entire mix masks speech and makes the room breathe. |
| Metallic or synthetic sidebands | Try brief audio-rate AM, ring modulation or FM just on the attack. Decay the depth into the stable body. | Constant deep modulation can turn a tool into a robot. |
| Changing density | Schedule clicks or grains in seconds, distance, shaft angle or travel. Give each event its own envelope. | A fixed chance per video frame changes the rate with frame rate. |
| Variable length | Keep attacks and releases intact. Change the middle using overlap, fresh synthesis or selected grains. | Speeding up the whole take raises every resonance and shortens the tail. |

[AM](https://docs.cycling74.com/learn/articles/06_synthesischapter03/) retains a carrier when there is a DC offset in its modulation gain. Multiplication by a zero-mean sinusoid gives sum and difference components for a pure carrier. [FM](https://docs.cycling74.com/learn/articles/06_synthesischapter05/) gives a family of sidebands. For sinusoidal FM with fixed modulator frequency, index = peak frequency deviation / modulator frequency. Reduce deviation or high partials if brittle. Band-limit bright sources and oversample nonlinear stages with filtering before downsampling. Listen for descending whistles during an upward sweep. [Aliasing overview](https://docs.cycling74.com/learn/articles/02-antialiasing/).

### Stable controls across frame rates

- Smooth a continuous noisy input with `a = 1 - exp(-dt/tau)`, then `state += a*(target-state)`, where both times are seconds and `tau > 0`. Try 10–30 ms for a twitchy control as a first experiment. Keep hard contact timestamps separate. Smooth coefficients or use filters designed for modulation.
- For a uniform random texture of mean rate `r > 0`, draw event intervals `-ln(1-U)/r` with `0 < U < 1`. Schedule all events crossed in a block. Use a minimum spacing, a phrase plan or a decaying burst when real events have memory. Log the seed for reproducibility.
- For motion tied to distance, accumulate travel. Trigger when the next mark is crossed, interpolate its timestamp, and subtract the spacing. Use signed position for a recurring physical defect. Accumulated absolute travel fits a stream of unrelated grains.
- Start granular playback with several source regions, short overlapping tapered windows and independent control of read position and playback rate. Try 15–50 ms grains for noisy scrapes. For pitched sources align to cycles or use longer coherent chunks. Keep transients out of the grain pool unless they belong on every repeat. [Speed and pitch](https://manual.audacityteam.org/man/change_speed.html) are coupled in ordinary resampling.

## Fix one cause at a time

If a cue sounds fake, mute the room first, then remove layers until the wrong identity disappears. Compare identical motion with one change. If the motion reads correctly but the object is wrong, change resonant frequencies and damping. If the object is right but the action feels wrong, change intervals, contact duration or velocity. If both are right but scale is wrong, check perspective and the direct-to-room balance before adding bass. Save the dry original for a level-matched comparison.
