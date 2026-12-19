# MM6 · Swordsman with cape (`mm6_nobl`)

Section B. Good candidates. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/B01_mm6_nobl.md and do it.`

---

You are the lead for one character: **the MM6 swordsman with cape**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_nobl_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Good design, weak detail in face and hands; the cape is stiff.
- **Watch:** Cape layer, plumed grey hair, knee armour, long sword. Keep the blade shape and the shortened attack wind-up.
- **What the user said before (binding):** You supplied a concept drawing for the blade: narrow middle, small flare under the guard, broader diamond point. You also chose the attack timing: first 0.4 s twice as fast. Keep both.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 3 maps (Lair of the Wolf, Silver Helm Outpost, Silver Helm Stronghold); 13 placed by hand on 2 maps.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 586 | Swordsman | Nobleman A | `nobl_a` |
| 587 | Expert Swordsman | Nobleman B | `nobl_b` |
| 588 | Master Swordsman | Nobleman C | `nobl_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_nobl/native/` (tier recolours in `level_generation/creatures/mm6_nobl/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_nobl_codex/references_hd/`, `level_generation/creatures/mm6_nobl_texpass_claude/references_hd/`, `level_generation/creatures/mm6_nobl_reduce_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_nobl_codex/references_head/`, `level_generation/creatures/mm6_nobl_texpass_claude/references_head/`.
- History, newest decisions first: `mm6_nobl_texpass_claude/`, `mm6_nobl_reduce_claude/`, `mm6_nobl_codex/`, `mm6_nobl/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_nobl.glb`: 6,603 triangles, 141 joints (own bone names), mesh `Swordsman`.
- Scale 109.874099, z offset 0. Strides: walk 1.75 m, run 2.8 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Attack`.
- Durations in seconds: Attack 1.019, Dead 1, Death 1.833, Fidget 2, Hit 0.433, Running 0.833, Standing 2, Walking 0.8, Walk2 0.82, Jog 0.66, Sprint 0.56.
- Material variants: `nobl_a`, `nobl_b`, `nobl_c`.
- Attachments: `mm6_nobl_sword.glb` on `Sword`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_nobl_astra before --world mm6 --ids 586,587,588
```
