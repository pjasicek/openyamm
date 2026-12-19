# MM6 · Fighter with axe and shield (`mm6_figc`)

Section A. Do first. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/A04_mm6_figc.md and do it.`

---

You are the lead for one character: **the MM6 fighter with axe and shield**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_figc_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Solid but blocky; smooth grey limbs and a flat tabard.
- **Watch:** Closest to the guard: reuse his mail, mail paint for far LODs and grip checks. Shield on the left arm, axe in the right, neither cutting the body in any clip.
- **What the user said before (binding):** duller grey steel, a better axe with surface detail, and a shield closer to the native coffin shape with a studded rim and star emblem (recorded in mm6_figc_codex). Keep that axe and shield.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 4 maps (Dragoons' Caverns, Dragoons' Keep, Silver Helm Stronghold, Warlord's Fortress).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 535 | Fighter | FighterChain A | `figc_a` |
| 536 | Soldier | FighterChain B | `figc_b` |
| 537 | Veteran | FighterChain C | `figc_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_figc/native/` (tier recolours in `level_generation/creatures/mm6_figc/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_figc_codex/references_hd/`, `level_generation/creatures/mm6_figc_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_figc_codex/references_head/`, `level_generation/creatures/mm6_figc_texpass_claude/references_head/`.
- History, newest decisions first: `mm6_figc_texpass_claude/`, `mm6_figc_reduce_claude/`, `mm6_figc_codex/`, `mm6_figc/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_figc.glb`: 6,797 triangles, 58 joints (own bone names), mesh `FighterChain`.
- Scale 126.027899, z offset -1.512415. Strides: walk 1.783 m, run 3.0072 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Attack`.
- Durations in seconds: Attack 1.5, Dead 1, Death 3.633, Fidget 2.833, Hit 0.5, Running 0.733, Standing 3, Walking 0.8, Jog 0.78, Sprint 0.6.
- Material variants: `figc_a`, `figc_b`, `figc_c`.
- Attachments: `mm6_figc_axe.glb` on `Axe`, `mm6_figc_shield.glb` on `Shield`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_figc_astra before --world mm6 --ids 535,536,537
```
