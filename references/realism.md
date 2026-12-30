# Listening for causes in procedural effects

This is a guide to making and testing the six V4 one-shots. The research describes the cues. The parameter choices in the presets are design hypotheses for particular scenes. No audio, features extracted from recordings or published spectrogram traces are inputs to these recipes. Reproducing a render tests repeatability. Deciding whether it sounds like a real event takes listeners.

## Door hinge

[Heinrichs, McPherson and Farnell, pp. 145–148](https://andrewmcpherson.org/instrumentslab-data/data/andrew/heinrichs_tns2014.pdf) discuss pulsed friction exciting a panel, the role of surface noise and how a second hinge extends the model. [Research on nonlinear friction, §2](https://www.mdpi.com/2076-3417/6/7/192) shows the sound can move between irregular slips and a sustained pitch. A single pitch sweep misses the change of regime.

In [hinge_v4](../presets/hinge_v4.json) both pins traverse the same angle. Each has a seeded set of irregular marks. Crossing a mark sends a short force into panel and pin resonances. The tight spot can also sustain a tone. The tone needs movement and takes time to establish. This is a reduced model of the audible result. It does not solve the mechanics of two loaded metal surfaces.

- For a stuttering pivot, change the speed through the stiff spot. For an almost silent oiled joint, reduce wear **and** pin gain. Wear only scales the metallic part.
- Put a plateau in both motion curves. After the resonances die away there should be no buzz. Reverse the curve and check that the catch recurs at the same angle. Changing duration should change the event spacing while the panel keeps its identity.
- If the result sounds like a whistle, reduce wear or cross the tight patch faster. A sequence of identical knocks suggests excessive panel gain. Mute the door and knock layers when auditioning the hinge alone. Put the contacts back only if the picture calls for them.

## Two mallard calls

[Abraham, Table 1 and discussion](https://digitalcommons.usf.edu/condor/vol76/iss4/4/) distinguishes individual quacks from a decrescendo phrase. The early part of a quack carries a wider frequency range. Later notes in a decrescendo can lose bandwidth as well as loudness. [Cornell Lab](https://www.allaboutbirds.org/guide/Mallard/sounds) describes the familiar female call, including a paired variant. [Ducks Unlimited's account of the comparison study](https://www.ducks.org/conservation/waterfowl-research-science/understanding-waterfowl-science-and-duck-calling) identifies rasp, pitch changes and temporal pattern as useful listening dimensions.

In [duck_v4](../presets/duck_v4.json), pressure shapes the pulse and the audible air, while opening redistributes energy between two overlapping banks of resonances. The reply changes both timing and brightness. An adjustable filter is a design analogy to [avian tract filtering studied in songbirds](https://pubmed.ncbi.nlm.nih.gov/16567614/). Its exact frequency bands are invented, with no claim of mallard anatomy.

- A bark often has a short, rounded pitch excursion. Try holding the rough middle of the call longer and changing brightness before the release. A buzzer suggests a pulse that stays too periodic. A hiss suggests pressure noise masking the pulse.
- Compare two identical pitches with different opening gestures. Then leave opening fixed and change the pulse rate. These should be independently audible. A repeat at lower gain alone leaves the same animal making the same gesture twice.
- For a human exhale, use the separate voice model. [Breathiness perception experiments](https://pubmed.ncbi.nlm.nih.gov/16875237/) motivate checking both aspiration and harmonic tilt. Let voicing give way to air, then stop the air. Test the transition on headphones before adding a room.

## Engine, tyres and siren

[TrafficSoundSim](https://link.springer.com/article/10.1186/s13636-024-00372-4) separates engine and tyre sources from propagation, including travel time, directional radiation and ground reflection. [Howard and colleagues](https://www.acoustics.asn.au/journal/2011/2011_39_2_Howard.pdf) discuss siren directivity. The V4 route uses a simplified straight path with a single image source. It omits surface-specific impedance, measured radiation patterns and atmospheric modelling.

[Car](../presets/car_v4.json) has no movement. Firing follows integrated RPM. Four strokes mean two revolutions per complete cycle. For a steady 1800 RPM V8, expect 120 firing events each second across both banks. That need not be the loudest frequency. Cylinder delays and bank grouping change the exhaust spectrum. A filtered return loses brightness on each bounce. Valve noise follows the same events. Listen through a throttle lift for a change in tone before the engine winds down.

[Motorbike](../presets/motorbike_v4.json) adds road noise independently of RPM. During a shift, the engine can dip while the road carries on. [Siren](../presets/siren_v4.json) uses the same path for warning tone and tyre noise with more forward emphasis on the horn. For both, compute the arrival time of each emitted sample as emission time plus distance change divided by 343 m/s. Interpolate the sound and its stereo bearing at that time. The common initial travel delay is removed for editing.

- Test a steady tone first. Approach raises pitch, departure lowers it, and pan passes centre at the received closest point. Reverse the sign of speed to mirror the route. A straight line should produce the same mono timing in either direction.
- Remove the ground return if the high end goes hollow. Stereo should still fold down to a clear mono cue. A moving game entity should generally get a stationary mono emitter with the travel block removed. Give motion to one system only.
- An ambience bed can use a similar separation of controls. [McDermott and Simoncelli](https://mcdermottlab.mit.edu/papers/McDermott_Simoncelli_2011_sound_texture_synthesis.pdf) found joint variation across sound channels important for texture. In rain, link the slow density of nearby impacts to the distant wash while randomising individual arrivals. Keep isolated drips on separate clocks. Check at least three repeats for an identifiable returning event.

## Outdoor report

[Maher and Routh, §2.4](https://www.montana.edu/rmaher/publications/maher_aes_1015_9471.pdf) distinguish early reflections and later reverberation. [Maher's acoustic overview](https://www.montana.edu/rmaher/publications/maher_ieeedsp_0906_257-261.pdf) separates muzzle sound from a trajectory-dependent shock wave. The [outdoor preset](../presets/gunshot_v4.json) depicts a single report from the side. It has no separate projectile flyby.

Listen quietly. First isolate the brief pressure change, noisy expansion and mechanical contact. Then enable ground and diffuse returns. Increase excess path length without changing the direct sound. The surroundings should seem larger. A slap right on the attack can read as a second shot. Lower the return gain before lengthening the decay. Leave room at the end for the last reflection. The sample level is artistic and has no physical loudness calibration.

## Listening protocol

For the [three V5 revisions](engine.md#v5-from-scratch), run `python scripts/compare.py out/revisions --v5`. This compares the V4 and V5 hinge, duck and gunshot in that order. One version plays first in two pairs and the other in one. Listen for a pin binding and releasing between separate contacts, three progressively shorter calls and the delayed outdoor tail. The calls differ in count, so this is a preference check for the whole gesture. To isolate the timbre, compare the first call stems separately. The original six-pair check follows.

1. Run `python scripts/compare.py out/listen` with FFmpeg or imageio-ffmpeg available. The comparison uses only V3 and V4 scratch presets. Save the seed with `--seed 548` for repeatable order. Open `pairs.wav` first and leave `key.txt` closed.
2. Within each pair, the script attenuates both takes to a common integrated loudness with constant gains. FFmpeg measures the inputs and the quantised results. The script rejects a difference over 0.3 LU. See [ITU-R BS.1770](https://www.itu.int/rec/R-REC-BS.1770/en) for the programme loudness concept. Very brief impacts can still differ perceptually. Compare their attacks separately at low playback volume.
3. Half the pairs start with each version. Listen once without labels. Write down what happened, where the source moved and what gave the illusion away. Mark first, second or tie for realism. Judge preference separately. Repeat with a fresh order and a second listener if available.
4. Reveal the key. If a preference changes with order, treat it as inconclusive. The full presets change several factors at once. For a causal test change one control, keep the same seed, match levels again and check in mono and in the intended environment. A higher preference for one example does not validate the whole model.
