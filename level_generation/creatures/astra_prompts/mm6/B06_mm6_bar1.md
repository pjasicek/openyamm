# MM6 · Magyar swordswoman (`mm6_bar1`)

Section B. Good candidates. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/B06_mm6_bar1.md and do it.`

---

You are the lead for one character: **the MM6 magyar swordswoman**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_bar1_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Bare skin shows the old body: hard shoulders, flat stomach, stiff hair.
- **Watch:** Skin shading, shoulder and hip deformation, fur boots, sword grip. Tasteful, as the original sprite.
- **Closest finished example:** `level_generation/creatures/mm6_pfem_astra/`.
- **In the game:** can spawn on 2 maps (Castle Alamos, Frozen Highlands).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 478 | Magyar | Barbarian A | `bar1_a` |
| 479 | Magyar Soldier | Barbarian B | `bar1_b` |
| 480 | Magyar Matron | Barbarian C | `bar1_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_bar1/native/` (tier recolours in `level_generation/creatures/mm6_bar1/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_bar1_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_bar1_claude/references_head/`.
- History, newest decisions first: `mm6_bar1_reduce_claude/`, `mm6_bar1_claude/`, `mm6_bar1/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_bar1.glb`: 7,262 triangles, 57 joints (own bone names), mesh `Barbarian`.
- Scale 98.9, z offset 0. Strides: walk 1.65 m, run 3.2856 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Attack`.
- Durations in seconds: Attack 1.5, Dead 1, Death 1.067, Fidget 2.833, Hit 0.5, Running 0.733, Standing 3, Walking 0.8, Jog 0.68, Sprint 0.56.
- Material variants: `bar1_a`, `bar1_b`, `bar1_c`.
- Attachments: `mm6_bar1_sword.glb` on `Sword`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_bar1_opus before --world mm6 --ids 478,479,480
```
