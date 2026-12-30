# How to make an environment sound inhabited

Use this with the [V7 mix guide](environments.md). Choose a listener, a foreground action and a piece of evidence that places the listener. For a railway, that evidence might be the deck ringing after the last wheels go by. For a neighbour, it might be the audible change when a door opens. Make two versions with the same gain. If removing a layer improves recognition, leave it out.

## A bed, an event and a place

**Bed.** McDermott and Simoncelli found that matching correlations across bands was important for recognising natural sound textures. Matching separate band energies alone missed perceptual structure. Their results also identify limits with sounds that depend on event order. [Sound texture perception via statistics of the auditory periphery](https://www.sciencedirect.com/science/article/pii/S0896627311005629)

Give wind, building pressure and faint traffic a slow common swell. Let a vent flutter faster and slightly independently. V7's rumble couples overlapping noise bands to slow pressure, rings a few modes and gently distorts a parallel path for upper harmonics. This last path gives a small speaker some evidence of the rumble. Check on a bass-limited playback system. If it buzzes like a synthesizer, lower the harmonics or move them down. Keep the centre of gravity stable in mono.

**Event.** Give the ear a reason to notice a change. Schedule a particular pass, raised voice or impact separately. Leave enough uneventful time for a baseline to form. Where one thing causes another, share timing. The `follow` control tracks the energy of an earlier layer, so a resonant underlayer can swell as a source gets louder without copying its entire spectrum.

**Place.** A controlled study separates overall level and the ratio of direct sound to reverberation as distance cues. Their usefulness depends on conditions. [Kolarik et al.](https://pubmed.ncbi.nlm.nih.gov/24180748/) and the [auditory distance review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4744263/) are useful starting points. Lower the direct signal faster than the returns and soften its bright edge as range increases. Keep the ambient floor independent. Use one set of early arrivals and one diffuse tail for things sharing the space. If the ear reports a smaller, quieter nearby event, listen to the first 300 ms of the reflections alone.

V7 uses approximate artistic distances. The response is intentionally compressed for small speakers. Air absorption, directivity, obstacles and ground conditions vary. The numbers in the presets are mix controls and cannot establish the real distance, source level or construction of a recorded scene.

## What should identify each event?

### A railway bridge overhead

The [rail transit bridge review](https://link.springer.com/article/10.1007/s40534-016-0112-8) distinguishes wheel and rail noise from structural radiation. In one concrete bridge measurement the strongest vibration was around 40–90 Hz. Steel structures can have much more midrange. A universal 60 Hz oscillator would erase those differences.

- Sketch an uneven pair of axle contacts, a gap to the second pair, then a different gap across the car boundary. For speed v and axle separation d, the interval is d/v. Use seconds for timing and metres for the distance when v is metres per second.
- Excite both a short rail ring and a longer span vibration. The V7 bridge uses a 47/76/133 Hz deck, brighter rail modes, brief dirty impacts and intermittent flange friction. These are designed values. Change the mode spacing and decay for another structure.
- Let air rise before the loud clacks. Hold some low sound beneath the listener while the brighter point of action crosses. Fade the wheels first. A regular pulse that seems nailed to left and right usually needs a longer moving envelope and a less directional deck.
- When the take already has convincing joint timing, keep only the low deck reinforcement. A second unaligned set of wheels makes it sound like two trains.

### Helicopter and jet

NASA's [rotor noise analysis](https://ntrs.nasa.gov/api/citations/19790004865/downloads/19790004865.pdf#page=47) describes blade passage harmonics and broadband components. Its [rotorcraft auralization](https://ntrs.nasa.gov/citations/20180002090) separates source characteristics from propagation to the observer. For an ideal rotor with B blades and N revolutions per minute the blade passage rate is B × N / 60. The listener can hear rhythmic slap even when the fundamental is too low for the playback device.

Use a pulse train to modulate turbulent noise and a band-limited pressure pulse. Alternate the intensity subtly and keep a faint higher mechanical component independent. If the result suggests a motorbike, shorten the slap and bring forward the air between pulses. For an already pulsing flyby, listen for beating before adding any rotor component. Follow the take's peaks with the pressure layer instead if the rhythms fight.

For a jet, build continuous energy across a range of frequencies and let a quieter turbine component pass through it. NASA's [air vehicle noise overview](https://ntrs.nasa.gov/api/citations/20200002351/downloads/20200002351.pdf#page=4) and [flyover comparison](https://ntrs.nasa.gov/citations/20200011450) separate broadband and tonal sources, geometric spreading, propagation delay, air filtering and ground reflection. A moving source needs one changing propagation delay. The receiver hears a signal emitted at time t at roughly t + distance(t)/343 seconds in this model. V7 subtracts the initial propagation time. The apparent closest point shifts earlier on the edited timeline. Align by ear after rendering. For a flyby already containing pitch movement, automate pan only. Check the whine at half speed for a second pitch bend.

### One distant shot and a shootout

[Maher and colleagues on gunshot acoustics](https://www.montana.edu/rmaher/publications/maher_aes_1015_9471.pdf#page=4) describe how recording geometry and nearby reflectors complicate a report. [Urban reverberation measurements](https://pubmed.ncbi.nlm.nih.gov/22978871/) give further context for the importance of the reflected field. This is a sound design recipe for fictional playback.

Keep a short distinct onset so the event reads against the bed. Remove close mechanical detail, soften high frequencies, let several darker returns arrive from different directions and give them room to die away. A strong early reflection with the same timbre can be mistaken for another shot. Listen once in mono and count the events. The single shot should still sound singular.

Build an exchange from two recognisable families. Give each a limited bearing range, slightly different spectral balance and a different pace. Make room for a stretch of quiet between groups. Change the geometry or timing first if the result sounds looped. V7 reuses two locally generated dry V6 reports with some existing natural decay. Their reverb sends must account for that. Do not normalize individual shots after mixing.

### Raised voices through a wall

A room's sound can travel through a partition and by indirect paths through connected structures. See the [National Research Council Canada discussion of flanking paths](https://nrc-publications.canada.ca/eng/view/accepted/?id=51b0684e-a531-4754-bab6-9fbc08a54247#page=14). [Steam Audio's transmission model](https://valvesoftware.github.io/steam-audio/doc/capi/guide.html) illustrates the practical difference between occlusion and frequency-dependent transmission.

Give the scene conversational timing before filtering. Let one voice interrupt, let the other run over it once, then leave a gap. Use indistinct fictional adult voices. Feed both into the same mostly dark path plus a quieter, delayed, less filtered path. V7 also attenuates the overall signal and supplies the listener's room returns. If the voices sound like a radio, lower the bright leak and give the room a quiet floor. For an open doorway, automate overlapping clear and walled layers, and check mono for comb filtering.

Speech envelopes can retain intelligibility under substantial signal changes. See [speech envelope and intelligibility experiments](https://pubmed.ncbi.nlm.nih.gov/20968383/). Filtering gives no guarantee of privacy. Check the raw source before distributing it. Discard takes with names, recognisable dialogue, music or unwanted intelligible words.

### Fear and creature vocalisations

[Arnal et al.](https://pubmed.ncbi.nlm.nih.gov/26190070/) found pronounced **temporal modulation** around 30–150 Hz in screams. This is the rate of rough fluctuation in sound energy. The sung or spoken pitch is a different quantity. Preserve the sudden intake, pitch instability, rough peak, break and release of a good performance. A steady high oscillator with fixed tremolo easily reads as a siren. A small lift in roughness during the peak is enough. Check at low volume and leave headroom.

[Formant scaling research](https://pmc.ncbi.nlm.nih.gov/articles/PMC8753157/) links vocal tract resonance changes to perceived size and aggression. [Dog growl studies](https://pubmed.ncbi.nlm.nih.gov/27473205/) also show that pitch and formant information can vary together. In a creature, tune vocal fold rate and resonance spacing independently. V7's `throat` combines irregular excitation, noisy air and moving resonances. Increase `size` to lower the resonances while keeping the timing of the call. Keep a little high-frequency saliva, air or scrape so the creature still seems close. Link the body layer to the roar and keep breaths distinct. Pitch-shifting the entire performance also changes its duration.

**The exhaust test.** Solo the lowest part of a creature. A smooth sweep of evenly spaced pulses, particularly when pitch and intensity rise together, can sound like an engine rev. Remove that layer and check the call without effects. Prioritize a mouth opening, changing airflow, broken or asymmetric pulses and an audible end to the breath. Add low weight only if an unlabelled listener can still identify a living source.

### Material, repetition and playback

[Research on impacted plates](https://pubmed.ncbi.nlm.nih.gov/20815474/) and [The Sounding Object](https://www.soundobject.org/papers/deliv4.pdf#page=26) motivate treating excitation, resonance and damping as independent variables. Strike different materials with one timing pattern. For footsteps try a heel and a quieter toe, vary their interval with gait and shift the scuff later. Dry fabric needs a short body and proportionally more friction. Glass and metal need separated, longer-lived modes. The supplied six profiles are editable impressions.

For continuous beds, crossfade two different portions of the same running process. [Fink, Holters and Zölzer](https://www.dafx.de/paper-archive/details/gUO-U6xEDk0Z_m4S-PivJQ) show why correlation matters in power-preserving crossfades. The V7 sine/cosine join suits weakly correlated texture. Similar periodic tones can swell and opposite phases can cancel. Keep isolated events away from the seam. Loop three times, listen across the boundary in mono and check for a recurring inhale near the join.

## Model choice and listening protocol

[OpenMOSS v2](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0) is the existing local source generator. The card documents up to 30 seconds at 48 kHz. The current pipeline stores one mono take and builds stereo on CPU. [Stable Audio Open](https://huggingface.co/stabilityai/stable-audio-open-1.0) offers 44.1 kHz stereo under its own access terms. [Tango 2](https://huggingface.co/declare-lab/tango2) lists noncommercial terms. This was a model-card review. No sonic ranking of those alternatives was performed. Reusing the pinned V6 backend allows direct comparison and replay of the exact selected waveform.

[DCASE sound scene synthesis](https://arxiv.org/abs/2410.17589) combines objective metrics with perceptual evaluation. [AudioEval](https://arxiv.org/abs/2510.14570) distinguishes perceived quality, usefulness and text alignment. These are separate questions. A clean recording of a road vehicle can still fail a helicopter prompt.

1. Write a short audible brief. Keep the source, action and viewpoint fixed while varying a few seeds and one descriptive cue at a time.
2. Run the technical screen. Check silence, sustained flat peaks, DC, head and tail. Compare timbre and rough action timing to a favourite of the same class if one exists. Play the runners-up as well.
3. Listen blind at matched loudness for identity, unwanted events, believable movement and the end. Repeat in mono. Use an unlabelled comparison and record why the chosen take wins.
4. Save the dry waveform, text, settings, checksum and editable layers. A different GPU build can change a generated waveform even with the same seed. Rendering the saved source is the reproducible path.
5. Check the final balance with the actual ambience playing. The [ITU loudness and peak recommendation](https://www.itu.int/rec/R-REC-BS.1770/en) and [EBU R128](https://tech.ebu.ch/publications/r128) explain the measurement basis. V7 uses a 48 kHz K-weighted estimate, a gated 400 ms window, a four-times oversampled peak estimate and constant gain. These are offline mix aids. The scene's distance and intended surprise should decide the final levels. A loudness target can undo intentional distance if applied separately to each layer.
