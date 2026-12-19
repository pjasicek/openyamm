# MM6 · Archer woman (`mm6_arc1`)

Section B. Good candidates. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/B03_mm6_arc1.md and do it.`

---

You are the lead for one character: **the MM6 archer woman**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_arc1_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Very thin legs, doll-like outline, flat hair.
- **Watch:** Real legs and hips, bow in the left hand, quiver, string and arrow release. Puffed sleeves and laced bodice as in the first peasant woman.
- **Closest finished example:** `level_generation/creatures/mm6_pfem_astra/`.
- **In the game:** can spawn on 2 maps (Free Haven, Frozen Highlands); 6 placed by hand on 2 maps.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 475 | Archer | BArcher A | `arc1_a` |
| 476 | Master Archer | BArcher B | `arc1_b` |
| 477 | Fire Archer | BArcher C | `arc1_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_arc1/native/` (tier recolours in `level_generation/creatures/mm6_arc1/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_arc1_codex/references_hd/`, `level_generation/creatures/mm6_arc1_reduce_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_arc1_codex/references_head/`.
- History, newest decisions first: `mm6_arc1_reduce_claude/`, `mm6_arc1_codex/`, `mm6_arc1/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_arc1.glb`: 6,289 triangles, 63 joints (own bone names), mesh `Archer`.
- Scale 106.382287, z offset 0. Strides: walk 0.866 m, run 2.1358 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, cast `Cast`.
- Durations in seconds: Attack 1.156, Cast 1.156, Dead 1, Death 1.033, Fidget 2, Hit 0.5, Standing 2, Walking 0.8, Jog 0.74.
- Material variants: `arc1_a`, `arc1_b`, `arc1_c`.
- Attachments: `mm6_arc1_bow.glb` on `Bow`, `mm6_arc1_arrow.glb` on `Arrow`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_arc1_astra before --world mm6 --ids 475,476,477
```
