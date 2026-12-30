# A hinge opening once

Use this for the hinge itself, a whole articulated door or an unwanted hinge sound in another effect. The worked values below are **design starting points** for a fictional, slightly worn steel hinge on an indoor timber door. They are not measurements of a particular door.

## Decide what moves

A latch disengaging, the pin rubbing, a panel flexing, the bottom edge brushing carpet and the door touching a stop are five separate causes. Watch which actually happen. Opening a door partway can finish in quiet air. An isolated hinge request should usually contain only the pivot and a little vibration conducted into the attached body. Keep any latch or stop in a separate cue.

[Nonlinear friction research, §2 and the creaky door spectrogram](https://www.mdpi.com/2076-3417/6/7/192) describes a recorded door shifting from rough impulses to a more harmonic squeal. Speed and pressure both matter. The study does not give a universal angle-to-pitch curve. [Heinrichs and colleagues](https://instrumentslab.org/project/procedural-sound-design) show why roughness and pitch are useful controls for a performer. [Tsugi's hinge patch](https://tsugi-studio.com/blog/2020/10/19/patch-anatomy-6-creaky-hinge/) demonstrates a practical alternative using repeated clicks, resonant processing and one gesture curve.

## A first take without a recording

> One ordinary indoor wooden door already unlatched, heard from arm's length beside the steel hinge. It opens partway in about a second. A small dry catch at the start, a soft uneven rubbing creak, a brief tighter squeak halfway through, then it moves freely and comes gently to rest. A little wood vibration under the joint. Close dry mono Foley with quiet space before and after. No handle, closing impact, footsteps, speech or horror ambience.

For a new quiet hinge, replace the catch and squeak with a barely audible bearing rub. For a cabinet damper, put the soft resistance near the end and give the catch its own time. For a loose gate, allow one small movement of play before the weight takes up, followed by a hollow frame vibration. Do not add a chain unless one moves.

If recording a prop, keep the latch pressed clear. Take a slow pass, a normal pass, a reversed pass and one that stops mid-swing. Observe whether the squeak recurs at the same angle. Record near the pivot for the rub and at listener position for scale. Start from the better angle and add the other only if needed. If the panel creak persists with the pivot still, map it to flex or load instead.

## Worked cue sheet

This example uses one 1.20 s asset at 48 kHz, with the motion starting 40 ms into the file and ending at 1.04 s. Total length is 57,600 frames. These are **file times**.

| Time | Picture and sound | First adjustment if wrong |
|---|---|---|
| 0–40 ms | Quiet edit handle. First friction at frame 1,920. | If gameplay cannot start early, trim this handle and update the offset. |
| 40–120 ms | Weight takes up. A soft short breakaway, then a few separated rough slips. | A heavy click suggests a latch. Shorten the body response and reduce the attack. |
| 120–420 ms | Door gains speed. Slip spacing narrows over a low, continuous dry rub. | If it sounds like a ratchet, vary spacing and remove repeated identical attacks. |
| 420–640 ms | One stiff sector. Slips partly fuse into a thin bent tone, briefly drop out, then resume rougher. | If it sings, shorten the coherent interval or reduce tone-to-noise ratio. |
| 640–1,040 ms | Motion frees up and slows. The rub thins and the last slips separate. | A pitch fall all the way to zero sounds motorized. Reduce excitation instead. |
| 1,040–1,200 ms | No fresh friction. Let the attached body die away. No endpoint impact. | A chopped tail needs more recording or a shorter decay. |

If the first movement is at scene time 0.600 s, start this file at 0.560 s before compensating for measured output latency. The stiff sector then starts at 0.980 s. When retiming, keep that second anchor aligned with the actual stiff point. Stretch or regenerate only the moving section. Recheck the edited onset.

## A reproducible procedural sketch

Keep three soloable paths. Render dry and compare at the same listening level. The values are audition settings for this sketch.

1. **Rubbing.** Start with a low level of band-limited noise. Try 300–3,500 Hz for the moving texture. Smooth the envelope over a few milliseconds. Tie level to movement and add a broad, quiet brightness rise through the stiff sector. At rest mute the source and leave resonators free to decay.
2. **Slips.** Use short tapered noise bursts, starting around 1–3 ms. Try 12–30 events/s at breakaway with irregular gaps, rising toward 50–90/s during travel. In one tight patch try a brief 140–230/s pulse train with much less jitter, then break it up. Change the rate smoothly, without restarting its phase every animation frame. A perfectly periodic train sounds pitched. Independent noise bursts alone may only hiss. For a tonal patch, reuse a small impulse shape with a consistent polarity.
3. **Body.** Feed the same impulses to a few quiet damped modes. Try 220 and 510 Hz for short panel responses, then a much quieter 1.7 kHz bracket response. Start with amplitude decay times to −60 dB of 110, 75 and 45 ms respectively. Substitute measured resonances whenever possible. Let the slip rate move while these modes stay largely fixed. If the door sounds like a bell, shorten the upper decay or reduce its input.

A useful control model for variable motion follows. Treat it as a sound-design approximation. Use smoothed angular velocity and absolute door angle measured from the closed position.

```text
angle fraction u = clamp(angle / full travel, 0, 1)
wear w = exp(-0.5 * ((u - 0.48) / 0.08)^2)
speed s = clamp(abs(angular speed) / reference speed, 0, 1)
while moving:
    slip rate = (12 + 68*s) * (1 + 1.8*w)
    j = 0.32 - 0.28*w
    interval = (1 + uniform(-j,j)) / slip rate
    rub amplitude follows sqrt(s) * (0.45 + 0.55*w)
```

Compute jitter `j` before drawing the interval. Use a fixed seed when comparing revisions. Schedule slips in audio time or accumulate `phase += rate / sampleRate` against a newly drawn threshold `1 + uniform(-j,j)` per slip. Use one scheduling method. At 60 frames/s, a 200 Hz patch needs more than three slips per frame. A one-click-per-frame implementation cannot reproduce it.

For a real door, choose the wear location from observation. It need not line up with the midpoint in time. Keep that angle when slowing down or reversing. Use separate motion start and stop thresholds above measured tracking noise. Cancel pending friction on a pause, keep only the decay, and suppress duplicate breakaway sounds on tiny direction changes. A return pass can load the pin differently. Perform a new gesture to preserve natural attack and decay.

## Troubleshooting by ear

| Misheard as | Solo first | Repair |
|---|---|---|
| Bird call or violin | Tonal patch | Remove smooth vibrato, interrupt the tone, restore the dry rub and weight transfer. |
| Ratchet or zipper | Individual slips | Reduce regularity outside the stiff sector. Change pulse shape and suppress hard attacks there. |
| Chair dragging | Noise bed | Shorten the broad scrape. Reintroduce a localized recurring stress point. |
| Haunted gate | Body and room | Remove long bright ringing and distant reflections. Restore ordinary scale. |
| A hinge when it should be glove, cloth or cord | Friction alone | Remove the rising pulse train. Use nonperiodic rubbing with short folds or fiber catches. Keep the actual mechanism contact distinct. |

**Acceptance.** Without the picture, can a listener describe resisted movement followed by release? With the picture, does the rough spot happen at the right angle? Stop there, reverse there, and play two fast movements. Listen for orphan squeaks, duplicate catches and a phantom closing thud. A fixed animation may need only the single rendered file. An interruptible game door needs stoppable motion and separate contacts. See [delivery](delivery.md).
