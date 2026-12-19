# MM6 · Peasant woman with apron (`mm6_fmp`)

Section A. Do first. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/A01_mm6_fmp.md and do it.`

---

You are the lead for one character: **the MM6 peasant woman with apron**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_fmp_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Flat face, stiff arms hanging off the body, plain brown dress. She stands next to the finished peasant woman, who makes her look old.
- **Watch:** Same town and same set as `mm6_pfem_astra`: match her skin, hair quality and scale, but give this one her own face, hair and headwear. Skirt and apron move as two layers.
- **Closest finished example:** `level_generation/creatures/mm6_pfem_astra/`.
- **In the game:** 38 placed by hand on 5 maps.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 598 | Peasant | PeasantF2 A | `fmp_a` |
| 599 | Peasant | PeasantF2 B | `fmp_b` |
| 600 | Peasant | PeasantF2 C | `fmp_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_fmp/native/` (tier recolours in `level_generation/creatures/mm6_fmp/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_fmp_codex/references_hd/`.
- HD head views: `level_generation/creatures/mm6_fmp_codex/references_head/`.
- History, newest decisions first: `mm6_fmp_reduce_claude/`, `mm6_fmp_codex/`, `mm6_fmp/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_fmp.glb`: 7,622 triangles, 90 joints (own bone names), mesh `PeasantF2`.
- Scale 105.656395358897, z offset 0. Strides: walk 0.804319130253 m, run 1.6 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Standing`, attack_ranged `Standing`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, cast `Standing`.
- Durations in seconds: Dead 1, Death 2, Fidget 0.75, Hit 0.75, Run 0.8, Standing 2, Walking 0.8, Jog 0.68.
- Material variants: `fmp_a`, `fmp_b`, `fmp_c`.
- Attachments: none.
- Regression case: `mm6_fmp_actor_model_fleeing_peasant_tiers` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_fmp_astra before --world mm6 --ids 598,599,600
```
