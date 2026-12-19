# MM8 · Lizardman villager (`mm8_lizardman_peasant`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm8/D01_mm8_lizardman_peasant.md and do it.`

---

You are the lead for one character: **the MM8 lizardman villager**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm8_lizardman_peasant_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** 51 placed by hand in the first town: the first people you see in MM8. Simple body, rough cloth edges.
- **Watch:** Best non-human pick of MM8. Reptile head with fins, feathered bands, tabard. Check the clean masters in `mm8_lizardman_peasant_rebuild_claude`.
- **Closest finished example:** `level_generation/creatures/mm6_pman_astra/`.
- **In the game:** 51 placed by hand on 1 map.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 1 | Lizardman Peasant | Lizardmen Male (Peasant) A | `m400_a` |
| 2 | Lizardman Farmer | Lizardmen Male (Peasant) B | `m400_b` |
| 3 | Lizardman Villager | Lizardmen Male (Peasant) C | `m400_c` |

## Inputs

- Original sprites: `assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites/m400*.bmp`, `assets_legacy/sprites_monsters_remaining_20261021/assets_dev/engine/sprites/m400*.bmp`.
- HD body masters to gate and reuse: `level_generation/creatures/mm8_lizardman_peasant_rebuild_claude/references_hd/`, `level_generation/creatures/mm8_lizardman_peasant_texpass_claude/references_hd/`.
- HD head views: none found as a separate set. Make them.
- History, newest decisions first: `mm8_lizardman_peasant_lodrepair_claude/`, `mm8_lizardman_peasant_texpass_claude/`, `mm8_lizardman_peasant_rebuild_claude/`, `mm8_lizardman_peasant_tiers_claude/`, `mm8_lizardman_peasant_reduce_claude/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm8/models/mm8_lizardman_peasant.glb`: 8,245 triangles, 40 joints (own bone names), mesh `Mesh_0`.
- Scale 115.3635802632, z offset 0. Strides: walk 1.427 m, run 2.7555 m.
- Clips by role: standing `Standing`, walking `Walk`, attack_melee `Walk`, attack_ranged `Walk`, hit `Hit`, dying `Death`, dead `Corpse`, fidget `Fidget`, run `Run`, sprint `Sprint`.
- Durations in seconds: Standing 4, Walk 1.033, Hit 0.5, Fidget 0.5, Death 0.75, Corpse 0.125, Run 0.74, Sprint 0.6.
- Material variants: `m400_a`, `m400_b`, `m400_c`.
- Attachments: none.
- Regression case: `mm8_lizardman_peasant_actor_model_keeps_native_roles` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm8_lizardman_peasant_astra before --world mm8 --ids 1,2,3
```
