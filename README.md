# Sound design

A practical skill for creating and troubleshooting sound effects. Use it with a coding agent, or open the guides directly. Start with [SKILL.md](SKILL.md) and choose a reference based on what you hear.

**Try it.** “Use `$sound-design` to make one close, dry creak from a stiff cabinet hinge. The door reverses before reaching the stop. Leave out the handle and latch.”

The [worked hinge example](references/hinges.md) separates the quiet rub, the short slips and the panel resonance. It includes a timed cue sheet, a synthesis recipe and a way to make the stiff spot recur at the same angle in both directions.

## Find a guide

| Task | Guide |
| --- | --- |
| Measure a recording or control pitch, roughness and texture | [Analysis and synthesis](references/synthesis.md) |
| Design hinges, squeaks and pivots | [Hinges](references/hinges.md) |
| Match materials, footsteps, switches, cloth and impacts | [Foley](references/foley.md) |
| Shape speech, effort, animal calls and creatures | [Voices and animals](references/voices-animals.md) |
| Build engine layers or time weapon handling and reloads | [Vehicles and weapons](references/vehicles-weapons.md) |
| Make evolving weather, rooms and seamless loops | [Ambience](references/ambience.md) |
| Trace FiveM engine grains, turbo upgrades, weapon records and portals | [FiveM sound definitions](references/fivem.md) |
| Check sync, WAV export, AWC banks, REL files and playback | [Delivery and verification](references/delivery.md) |

## Install

Clone into your client's skills folder under the name `sound-design`. For Codex, run this from a shell with Git installed.

```sh
git clone https://github.com/cuppacodes/sound-design.git "$HOME/.codex/skills/sound-design"
```

For Claude Code, use `$HOME/.claude/skills/sound-design` as the destination. If the skill is already managed by a collection, update it there. Restart or reload the client to refresh discovery.

This repository contains instructions and examples. Use your own recordings, synthesis tools or an available audio generator to render audio. The optional [FiveM audio builder](https://github.com/cuppacodes/fivem-audiobuild) is a separate tool. Use your own game installation for donor checks. No recordings, game assets, keys or generator state are distributed here.

## Sources and license

The guides link to DSP references, published research and production interviews. The FiveM examples consolidate observations from the [vehicle](https://github.com/cuppacodes/fivem-vehicle-workflow), [weapon](https://github.com/cuppacodes/fivem-weapon-workflow), [prop](https://github.com/cuppacodes/fivem-prop-workflow) and [local test](https://github.com/cuppacodes/fivem-local-harness) workflows. Measurements refer to the examples described. Validate them against your build.

GPL-3.0-or-later. See [LICENSE](LICENSE).
