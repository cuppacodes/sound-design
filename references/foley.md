# Foley and materials

## Get useful source material

Listen to existing approved takes first. When a recording is possible, isolate the moving part and capture one ordinary action at listener distance. Then capture close detail and several changes in force or speed, each separated by a quiet gap. Record the room alone. Keep microphones clear of handling vibration and airflow, watch the loudest real contact and listen back for distortion. [NTS field guide](https://www.nts.live/projects/field-recordings-submission/pdf/NTS_Field_Recording_Guide_20210311.pdf). If using an effect generator, describe exactly one source per take and leave clean gaps. Cut on natural boundaries.

Write a small cue list with time, moving part, contacting surface, force, sound and cancellation condition. A chair squealing *as weight shifts* and one squealing *while dragged* need different controls. Wood-on-metal involves both bodies, their mounting and the striking tool. Record or estimate which radiates most.

## Material by ear

These are hypotheses to audition. Object geometry, mounting, touch and the room can outweigh the name of the material. Listen to the strike and decay separately. [Impact perception research](https://kronland.fr/publications/controlling-the-perceived-material-in-an-impact-sound-synthesizer/) compares resynthesized material categories at controlled pitch. [Experiments on plate size](https://pubmed.ncbi.nlm.nih.gov/16521778/) give a reason to compare more than one example of a material.

| Perceptual target | First move | If it sounds wrong |
|---|---|---|
| Heavy timber | Compact contact, low hollow knock, short uneven upper modes | A boomy drum suggests too much sustained low tone. Shorten it and expose the grain. |
| Thin steel panel | Bright contact into a few separated, flexing modes | A bell suggests excessive ringing. Dampen the mounted edge and add a short panel rattle only if loose. |
| Solid metal part | Clear tick with a smaller body response | If it sounds like coins, remove secondary impacts and reduce the high tail. |
| Glass or ceramic | Hard onset, sparse high resonances and clear gaps between them | Add grip damping for a held cup. Avoid a perfect chord. |
| Plastic housing | Brief hollow midrange flex, soft stop or snap | A toy-like pop may come from an exaggerated pitch bend. Shorten the bend and emphasize shell vibration. |
| Rubber or felt | Rounded contact and muted transmitted body | A chirp needs a sliding contact. For a padded stop, remove the chirp. |
| Fabric, leather, rope | Irregular friction plus small folds, snaps or tension changes | Remove regular resonant pulses if it becomes a hinge. Keep breath and cloth separable. |

## Build the action

**Latch, lock or switch.** Mark loss of slack, spring travel, contact and optional rebound. Put the loudest tick on the actual catch. Try quiet travel, a crisp metal contact into the mounting body and a smaller settling detail. Test removing the settling detail. An illegal double trigger often sounds like two separate switches. For an electronic UI version, retain a short edge and one compact body sound. Give pressed, released and denied states distinctive rhythms that still work on a small speaker.

**Swing, slide or roll.** A pivot has a stress point. A slide leaves continuous surface noise. A wheel can repeat a defect once per revolution. With no slip, a wheel of radius `R` moving at `v` repeats a single defect at `v/(2*pi*R)` Hz. Drive rolling grains by distance and use a separate event for crossing a seam. A drawer gets rail friction, weight transfer and an endpoint only if it hits the stop. Use the [hinge guide](hinges.md) for a pivot.

**Footsteps.** Mark loading, weight transfer and release from the actual gait. A toe-first landing need not have a heel click. Keep shoe, ground and loose debris separate. Solid floors respond to the force envelope. Gravel adds overlapping grains that settle after the weight shifts. A pivot while planted is a short scuff. Do not retrigger a full step for it. Lock left and right contacts to the feet and vary pressure between steps. Compare walking, running, stopping and turning. [Turchet et al. on foot–floor synthesis](https://dafx10.iem.at/papers/TurchetSerafinDimitrovNordahl_DAFx10_P50.pdf).

**Cloth and gear.** Sliding folds make continuous friction. Collapsing folds add discrete crumples. Use the clothing motion to select short pieces of a matching source. Trigger any rigid buckle independently at a reversal. Leave still poses quiet. This division follows [Cornell's motion-driven cloth synthesis](https://research.cs.cornell.edu/Sound/cloth/). For a strap, try a dry short fiber pull ending in a soft tension catch. A long rising tone makes it sound jointed.

**Breakage and scatter.** Separate initial failure, larger fragments hitting the receiving surface and diminishing secondary grains. Keep a few clear early contacts and reduce event energy as the pieces settle. Change the receiving surface before changing every shard. A crack without visible failure may need no scatter at all.

**Air movement.** Shape a filtered noise pass around closest approach. Shift brightness and level on slightly different curves. Add a brief object tone only if the moving shape supports it. A whoosh for every small movement inflates scale. Leave a quiet option.

## Example request for an isolated source

> Close dry recording of one small spring catch releasing in a painted wooden cabinet. A quiet take-up followed by one clear metal tick with a very short wood response. The door stays still. No second click, room tail or hand movement afterward. Leave quiet space on both sides.

For multiple variants keep the object, room and perspective constant. Change one piece of behavior per take. Start by auditioning a light, ordinary and firm version. Do not force three variants into a request for one finished effect.
