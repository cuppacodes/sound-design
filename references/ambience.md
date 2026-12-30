# Ambience, distance and loops

## Build a place

Define where the listener stands, what shields them, the time and weather, and what must remain intelligible. Listen for near, middle and distant sources. Mark what changes together and what can stay still. Keep a quiet baseline.

1. **Bed.** A stable, low-detail layer establishes indoor air, a distant city, forest or rainfall. Remove an identifiable repeating bark or horn from the bed.
2. **Moving texture.** Use broad changes such as gusts, traffic swells or a fan cycle. One shared control can move several frequency bands by different amounts and with different delays.
3. **Local emitters.** Give the gutter, air vent, insects or passing vehicles their own positions and falloff when the engine permits. A fixed world source should stay put as the listener turns.
4. **Rare events.** Keep isolated calls, door impacts or a single passing car on a separate schedule. Define when silence is appropriate. A busy location can still have local gaps.

[McDermott and Simoncelli's sound texture study](https://mcdermottlab.mit.edu/papers/McDermott_Simoncelli_2011_sound_texture_synthesis.pdf) shows why merely matching average spectral color can fail. Envelope variation and relationships between frequency channels carry information. Their statistical approach works best for texture-like signals. Design distinctive events separately. [A practical ambience system in Max](https://designingsound.org/2013/04/22/designing-ambiences-in-maxmsp/) combines loops at different intensities with controllable details.

## Synthesis recipes

| Source | Continuous structure | Distinctive changes |
|---|---|---|
| Wind | Broad filtered noise with a slow irregular gust envelope | Animate foliage rustle and narrow air tones at gaps. A steady high whistle needs an object producing it. Keep microphone rumble out. |
| Rain | Diffuse bed, scaled in density and brightness | Add separate close ticks on leaf, roof or road. Vary intensity in groups. A gutter can carry on after a shower eases. |
| Stream or pour | Flow hiss mixed with short damped, pitched bubble events | Move the size distribution, density and splash detail with flow. Larger bubbles generally favor lower tones in comparable conditions. Avoid the same electronic ping every time. |
| Surf | A repeating but irregular swell, breaking front and draining wash | Offset nearby waves, vary shape and interval, and leave the retreat audible. |
| Fire | Quiet turbulent body | Clusters of small snaps and occasional fuel shifts. Let a larger flare raise several bands briefly. Constant clicks suggest rain. |
| Forest | Air and vegetation as a shared bed | Give each caller its own phrase, direction and rests. Avoid simultaneous restarts when a zone loads. |
| Crowd | Distant overlapping unintelligible phrases | Vary group response, foot movement and gaps. Keep recognizable words separate. Avoid a conspicuous repeated laugh. |
| Interior | Ventilation, faint building vibration and leakage from outside | Attach appliances to local positions. Preserve muffled activity through boundaries. Silence may be more accurate than a constant deep drone. |

For water detail, see [Cornell's acoustic bubble work](https://research.cs.cornell.edu/Sound/bubbles/). A light implementation can approximate the behavior with damped modes and randomized sizes. Use [the modulation guide](synthesis.md) for scheduling. Keep random numbers repeatable during edits. For weather transitions, share a common weather state while allowing leaves, impacts and runoff to respond at different speeds.

**Example brief.** Sheltered listener inside a small wooden shed during light steady rain. Soft diffuse roof patter, a few closer drops on a metal gutter to one side, faint air through the doorway. Stable intensity and perspective at both ends. No thunder, voices, isolated animal calls or fade to silence. For live spatial playback, request the rain bed and gutter separately.

## Perceived distance

Listeners use level, direct sound relative to reverberation, frequency content and familiarity with the source. See [Kolarik et al.'s review](https://link.springer.com/article/10.3758/s13414-015-1015-1). In an ideal free field an isolated point source gives approximately `−20 log10(r2/r1)` dB of direct level change, about −6 dB for each doubling of distance. See [OpenStax on intensity](https://openstax.org/books/university-physics-volume-1/pages/17-3-sound-intensity). This is a reference for a compact source in free space. A wall, diffuse bed, nearby extended source or game attenuation curve changes the result.

- **Near.** Favor the direct event, detail and small associated mechanics. Leave some environmental information so the object belongs to the scene.
- **Far.** Reduce small details and direct level. Let the room or landscape dominate where justified. Avoid applying one steep low-pass to every distant source.
- **Occluded.** Reduce and reshape the direct path while allowing indirect energy to remain. Smooth doorway transitions. When a hinge is mounted on the listener's door, frame vibration may still reach them.
- **Moving.** Check whether the playback engine already imposes panning, distance, Doppler or reverb. A recorded pass-by played from a moving vehicle can double its motion cues.

## Make the loop disappear

Choose a region without unique landmarks and match spectral balance, level and motion on both sides. For a drone or engine, align phase and slope over the whole join. For a noise texture, overlap long enough to disguise the change without creating an obvious dip or repeating swell.

For a normalized overlap `u` running from 0 to 1, start with gains `1-u, u` for positively aligned, nearly identical signals. For equally loud unrelated signals try `cos(pi*u/2), sin(pi*u/2)`. Two identical in-phase signals increase by about 3 dB at the midpoint of the latter. Opposing polarity can cancel. Choose by listening to the actual sum in stereo and mono. [Fink, Holters and Zölzer](https://www.hsu-hh.de/ant/wp-content/uploads/sites/699/2017/10/Fink-Holters-Z%C3%B6lzer-2016-Signal-matched-power-complementary-cross-fading-and-dry-wet-mixing.pdf) explain the role of correlation.

Listen across several wraps and a zone exit and re-entry. Start midway and see whether the join is still recognizable. Check the loop length after overlap editing and listen after final encoding. For a one-shot, keep the natural ending and disable looping explicitly.
