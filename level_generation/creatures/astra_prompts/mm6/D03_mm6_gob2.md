# MM6 · Goblin (`mm6_gob2`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/D03_mm6_gob2.md and do it.`

---

You are the lead for one character: **the MM6 goblin**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_gob_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** Good, rebuilt on 2026-10-10; big ears, hands and feet.
- **Watch:** You meet him in the first hours of the game, so he must not get worse. Long arms, claws, blade grip, head clearance (see `mm6_gob2_claude`).
- **Closest finished example:** `level_generation/creatures/mm6_pman_astra/`.
- **In the game:** can spawn on 3 maps (Goblinwatch, Hall of the Fire Lord, New Sorpigal); 2 placed by hand on 1 map.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 550 | Goblin | BGoblin A | `gob2_a` |
| 551 | Goblin Shaman | BGoblin B | `gob2_b` |
| 552 | Goblin King | BGoblin C | `gob2_c` |

## Inputs

- Original sprites: not located in advance. Find the sprite set through the descriptor in `assets_dev/engine/data_tables/monster_descriptors.txt` and the archives in `assets_legacy/`.
- HD body masters to gate and reuse: `level_generation/creatures/mm6_gob2_claude/references_hd/`, `level_generation/creatures/mm6_gob2_texpass_claude/references_hd/`, `level_generation/creatures/mm6_gob2_reduce_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_gob2_claude/references_head/`, `level_generation/creatures/mm6_gob2_reduce_claude/references_head/`.
- History, newest decisions first: `mm6_gob2_texpass_claude/`, `mm6_gob2_animfix_claude/`, `mm6_gob2_reduce_claude/`, `mm6_gob2_claude/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_gob2.glb`: 6,154 triangles, 58 joints (own bone names), mesh `Goblin`.
- Scale 97.1, z offset 0. Strides: walk 1.498 m, run 2.874 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Running`, sprint `Sprint`, cast `Cast`.
- Durations in seconds: Attack 1.2, Cast 1.4, Dead 1, Death 1.067, Fidget 0.733, Hit 0.5, Running 0.8, Standing 2, Walking 0.8, Sprint 0.54.
- Material variants: `gob2_a`, `gob2_b`, `gob2_c`.
- Attachments: `mm6_gob2_sword.glb` on `Sword`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: `mm6_gob_actor_models_bind_sorpigal_goblins` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_gob_astra before --world mm6 --ids 550,551,552
```
