# Vehicles, machines and weapon effects

## Engines and moving machinery

Start with the listener location and the state change. A driver hears cabin vibration, intake and transmission. A roadside listener hears a changing mix of approach, tires, body and exhaust. For one pass, mark approach, closest point and departure. For interactive playback, separate continuous sources from events like starter engagement and shifts.

[Pieren et al.](https://www.mdpi.com/2076-3417/6/1/5) model propulsion using rotating components plus residual noise, separately from tire noise. Their work considers engine speed, load and direction. A useful game implementation starts with the following mapping.

| Driver | Sound | Check in isolation |
|---|---|---|
| Shaft speed | Rotation orders, periodic pulses and gear whine | Smooth sweep without phase resets or steps |
| Load or torque demand | Intake and exhaust strength, harmonic balance and noise | Hold RPM steady and change load |
| Road speed and surface | Tire texture, water spray and aerodynamic rush | Coast with reduced engine load |
| Gear and state | Engagement, interruption of drive, restart, overrun | Exactly one transient per actual change |
| Listener and movement | Cabin filtering, front/rear balance, Doppler, reflections | Compare stationary rev, drive-by, exterior and interior |

**Synthesis.** Confirm telemetry units first. A normalized value needs calibration to measured or specified idle and redline. For true revolutions per minute, shaft Hz = RPM / 60. Order `k` means `k * shaftHz`. In an evenly firing four-stroke piston engine with `N` active cylinders, mean ignition rate = `RPM * N / 120`. At 3,000 RPM an inline four gives a 50 Hz shaft and 100 firing events/s. A six gives 150 events/s. These are starting rates, not a guarantee of the loudest frequency. Uneven firing, cylinder deactivation, two-strokes and electric motors require their own pattern.

Integrate shaft phase continuously. Drive a repeating pulse sequence, a few measured orders and a residual noise path. Let load change their levels independently. Keep body and exhaust resonances substantially fixed over short sweeps unless a measured change warrants movement. A pure sine at firing rate sounds like an appliance. A broadband layer that tracks every harmonic exactly can sound like a flanger.

**Recorded loops.** Capture or select several steady RPM anchors under power and off throttle. Document original RPM. Start with playback ratio `targetRPM / anchorRPM`. A 2,400 RPM loop at 3,000 RPM needs 1.25× speed. Crossfade adjacent anchors near their useful range and match cycle phase and loudness. Listen while hovering on each boundary and sweeping both directions. A level dip or hollow tone often comes from phase mismatch. Shorten overlap, align cycles or choose a different segment. See the [Wreckfest engine implementation guide](https://www.audiokinetic.com/media/blog/LoopBasedCarEngineDesign/vehicle_audio_modding_guide_for_wreckfest-Wwise2019_2_9.pdf) for a middleware example. FiveM needs its own verified implementation.

**Other machines.** For fans try shaft rate multiplied by blade count plus moving air. For gears try shaft rate multiplied by tooth count, with quieter related components if audible. For electric propulsion, follow measured motor and reduction tones and separate the load-dependent whine from road noise. Preserve spin-down after power cuts when the mechanism coasts. An instant cutoff suggests a switch acting on the sound instead of the machine.

**Example brief.** Close dry exterior of a small four-cylinder petrol car held at steady moderate revs under light load. Even speed, audible intake grain and restrained exhaust vibration. No acceleration, passing motion, gear change, road, speech or background. Leave enough steady middle for several cycles. Treat generated RPM as approximate until measured.

## Weapon effects and mechanical Foley

Establish viewpoint, visible contacts, firing cadence, environment and interruption behavior. Listen to the existing effect before replacing it. For timing changes, keep the approved take and mix. For new material, request isolated dry Foley with the material, action, perspective, decay and quiet gaps between takes. Keep friction, mechanism and body separate. For game routing, see [FiveM sound definitions](fivem.md).

[The Infinity Ward team interview](https://www.asoundeffect.com/call-of-duty-modern-warfare-sound/) describes distinct attack, mechanics and environment components with state-dependent variation. Adapt the idea to the actual animation. Keep only the layers that convey a real cue.

| Event | Start with | What ruins the illusion |
|---|---|---|
| Sharp report | Fast pressure-like edge, short broadband body and restrained lower decay | A long synthetic bass drop masks the next action. A flattened attack loses definition. |
| Mechanism | Short metal or polymer contact following visible movement | A louder, misplaced click sounds like a second report. |
| Reflections | A separate environment response, varied by location and distance | A baked room plus game reverb doubles the apparent space. |
| Handling or reload | Cloth movement, release, travel, catch and seating only where present | Duplicated contacts, even spacing, or a full sequence continuing after cancellation |
| Bow or cord release | Brief tension release, body knock, short air movement | A long rising pulse train suggests a hinge. A ratchet needs visible teeth or repeated catches. |

For a stylized synthesized report, start with a short tapered noise impulse exciting a damped body and a separately fading noise tail. Shape attack and body before adding reflections. Use an appropriate approved transient for realism if the result reads as a snare. Avoid pitch-shifting every layer together. Far listeners usually need less hand detail. Keep local mechanism sounds out of distant variants when appropriate.

### Bow release and reload

For a recurve crossbow, try a compact string slap, low stock knock and a quick feather rush. Begin the reload with soft glove and cord friction. Use one distinct latch click and a quieter bolt seating tap. If it sounds like a door, solo the pull and replace rising, evenly spaced squeaks with irregular short fibers. Leave room around the catch. Only add ratchet ticks if the picture shows repeated engagement.

Work at gameplay speed. In one reload the catch lay 0.851 s into a cue starting at 0.530 s, so it landed at 1.381 s. The separate seating cue began at 1.720 s and its tap landed at 2.365 s, a 0.645 s offset. Measure each new animation. Recheck offsets after trimming and fades. Store the cue sheet and editable layers with the source. Keep private generator continuation files out of the resource.

Trigger each cue once per action. Compare old and new at similar levels, blind first and then with the animation. Check script timing, use the same approved effects in the resource and the encoded preview, and listen to the preview itself. Check mono and falloff. Report separately what was heard in the preview, game and multiplayer.

**Example brief.** One isolated dry mechanical latch on a matte polymer housing. A short quiet slide into one distinct spring catch with restrained body vibration. First-person distance, neutral room. No discharge, second catch, motor or long squeal.

**Check.** At the actual repeat rate, listen for doubled native audio, buried contacts, clipped transients, identical tails and voice masking. At 600 events/min the interval is 100 ms. A 350 ms tail can overlap four instances. Budget for overlap and protect the attack before truncating a tail. Test cancellation on holster, interrupted reload and entity removal. Audition near and far, in a dry open space and indoors. Verify separately what a second client hears. See [delivery](delivery.md).
