# MM6 · Ogre (`mm6_ogr`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/D02_mm6_ogr.md and do it.`

---

You are the lead for one character: **the MM6 ogre**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_ogr_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** Good outline, rubbery skin and simple hands.
- **Watch:** Heavy arms and belly, horned shoulder plates, bone club. MM9 and MM8 ogre clips may fit better than human ones.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 3 maps (Castle Darkmoor, Hall of the Fire Lord, Icewind Keep).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 592 | Ogre | Ogre A | `ogr_a` |
| 593 | Ogre Raider | Ogre B | `ogr_b` |
| 594 | Ogre Chieftain | Ogre C | `ogr_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_ogr/native/` (tier recolours in `level_generation/creatures/mm6_ogr/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_ogr_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_ogr_claude/revision_02/references_head/`, `level_generation/creatures/mm6_ogr_claude/references_head/`.
- History, newest decisions first: `mm6_ogr_reduce_claude/`, `mm6_ogr_claude/`, `mm6_ogr/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_ogr.glb`: 7,018 triangles, 53 joints (own bone names), mesh `Ogre`.
- Scale 115.279, z offset 0. Strides: walk 1.68 m, run 2.9936 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Attack`.
- Durations in seconds: Attack 2.267, Dead 1, Death 1.3, Fidget 3.2, Hit 0.5, Running 0.833, Standing 2, Walking 0.8, Jog 0.72, Sprint 0.62.
- Material variants: `ogr_a`, `ogr_b`, `ogr_c`.
- Attachments: `mm6_ogr_sword.glb` on `Sword`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: `mm6_ogr_actor_models_bind_all_tiers` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_ogr_opus before --world mm6 --ids 592,593,594
```
