# MM6 · Cleric of Baa with staff (`mm6_cle`)

Section A. Do first. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/A03_mm6_cle.md and do it.`

---

You are the lead for one character: **the MM6 cleric of Baa with staff**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_cle_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Flat green outfit, shapeless legs, plain mantle.
- **Watch:** Hands first. Cloak as its own layer that does not stick to the legs, readable cloth folds, belt and amulet as real geometry. Keep the library cast and attack that were chosen for staff plus one free hand.
- **What the user said before (binding):** "I want the hands re-done - both look plain bad. The right hand not holding the staff can be a normal hand beside the body ... and then some best fitting library animations for the cast and attack (he has the staff and one hand free)."
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 4 maps (Free Haven Sewer, Superior Temple of Baa, Supreme Temple of Baa, Temple of Baa); 3 placed by hand on 2 maps.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 490 | Acolyte of Baa | Cleric A | `cle_a` |
| 491 | Cleric of Baa | Cleric B | `cle_b` |
| 492 | Priest of Baa | Cleric C | `cle_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_cle/native/` (tier recolours in `level_generation/creatures/mm6_cle/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_cle_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_cle_claude/references_head/`.
- History, newest decisions first: `mm6_cle_rework_codex/`, `mm6_cle_reduce_claude/`, `mm6_cle_claude/`, `mm6_cle/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_cle.glb`: 7,361 triangles, 79 joints (own bone names), mesh `Cleric.005`.
- Scale 110.0, z offset 0. Strides: walk 1.428 m, run 2.1277 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, cast `Cast`.
- Durations in seconds: Attack 1.125, Cast 1.125, Dead 0.042, Death 1.75, Fidget 0.75, Hit 0.75, Running 0.625, Standing 4, Walking 1.042, Jog 0.64.
- Material variants: `cle_a`, `cle_b`, `cle_c`.
- Attachments: `mm6_cle_staff.glb` on `Staff`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_cle_astra before --world mm6 --ids 490,491,492
```
