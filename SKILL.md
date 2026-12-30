---
name: sound-design
description: Design, synthesize, time and troubleshoot Foley, voices, animals, engines, weapons and ambience. Use for hinges, one-shots, loops, reload and bow animation sync, or FiveM audio including silent engines, turbo upgrades, weapon sound sets, AWC banks and REL files. Excludes music composition and voice-chat server administration.
---

# Sound design

Start by naming **what a listener should think just happened**. A rusty hinge, a dragging chair and a taut cord can all squeak. The timing of the resistance, the surface underneath it and the way the sound stops separate them. [Gaver's work on everyday listening](https://www.cs.tufts.edu/comp/150DR/readings/week9/gaverWhat.pdf) explains why identifying the event is a useful first test.

## Get the first take close

1. **Read the action.** Check the request, existing audio, animation at playback speed, and how the sound will be triggered. If given a recording, listen before changing it. Mark the first audible movement, contacts, pauses and release. A request for a single play and a request for a usable first attempt can both matter.
2. **Choose the viewpoint.** Name the object, moving part, contacting material, resistance, direction, effort, listener distance and space. Infer ordinary details from the scene. State assumptions that change the result. Ask only when the missing choice changes the identity or delivery materially.
3. **Choose the tell.** Identify the one cue that sells the action, its nearest wrong interpretation, and the feature that separates them. Build that cue first. For a hinge it might be a short run of rough slips at one angle. For a clean hinge the right choice may be near silence.
4. **Choose the method.** Preserve approved takes. Prefer performance for words, breath and irregular hand interactions. Use controlled synthesis for changing speed, resonances, repeated impacts or unrecordable objects. Combine them when an authentic texture needs exact timing. Leave room and distance adjustable if a game supplies them.
5. **Lock the landmarks.** Position each sound by its audible contact inside the edited file. Let quieter material lead into it. If the motion can pause or reverse, split motion and contacts before rendering. Keep the same object character across variants.
6. **Check the actual result.** Listen blind, watch in sync, then play in context at matched level. Check the exported version, mono, repeated triggers and the likely worst overlap. Fix the cue that misleads the ear before adding layers. Preserve the user's source and keep editable timing, parameters and take or seed with the project when useful.

For research or a brief, supply the reasoning, recipe and tests. Generate audio only for audio requests. When using the Sound plugin, follow its `audiogen:generate-audio` instructions. Put perceptible actions and perspective in a generation request. Keep sample-accurate timing, gain and filters in the edit. Do not send private recordings to an external service without authorization.

## Choose a reference by the problem

| Need | Read |
|---|---|
| Hinges, creaks, squeals, stiff joints, false door sounds | [Hinge worked example](references/hinges.md) |
| Measure a reference, choose synthesis, program modulation or diagnose artifacts | [Analysis and synthesis](references/synthesis.md) |
| Impacts, latches, footsteps, rolling, scraping, fabric, breakage and UI | [Foley and materials](references/foley.md) |
| Speech, effort, radio, creature and animal calls | [Voices and animals](references/voices-animals.md) |
| Engines, machinery, shots, bows and reload timing | [Vehicles and weapons](references/vehicles-weapons.md) |
| Rain, wind, water, fire, crowds, space and loops | [Ambience and distance](references/ambience.md) |
| Sync, playback, export, AWC/REL, FiveM mounts and live checks | [Delivery and FiveM](references/delivery.md) |
| FiveM engine grains, turbo, weapon routing, surfaces and portal sound | [FiveM sound definitions](references/fivem.md) |

## A useful brief in one pass

> One [action and direction] by [specific moving part] against [surface]. Heard [perspective and environment]. It starts [onset], changes [motion and resistance], then [release and decay]. Preserve [recognition cue]. Leave out [likely false cause or unrelated action]. [Duration and clean handles if needed].

Keep the brief internal when the user wants the sound. Report what was delivered, what was heard, and any unverified playback context. Never turn a proposed setting, a successful export or a waveform check into a listening claim.
