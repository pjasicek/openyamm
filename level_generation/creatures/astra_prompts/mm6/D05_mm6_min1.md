# MM6 · Minotaur with axe (`mm6_min1`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/D05_mm6_min1.md and do it.`

---

You are the lead for one character: **the MM6 minotaur with axe**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_min1_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** Already good.
- **Watch:** Bull head and neck, fur, hooves with reversed lower legs. Two-handed axe.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 3 maps (Castle Kriegspire, Kriegspire, Temple of the Sun); 1 placed by hand on 1 map.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 580 | Minotaur | BMinotaur A | `min1_a` |
| 581 | Minotaur Mage | BMinotaur B | `min1_b` |
| 582 | Minotaur King | BMinotaur C | `min1_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_min1/native/` (tier recolours in `level_generation/creatures/mm6_min1/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_min1_codex/references_hd/`.
- HD head views: none found as a separate set. Make them.
- History, newest decisions first: `mm6_min1_r3_reduce_claude/`, `mm6_min1_reduce_claude/`, `mm6_min1_codex/`, `mm6_min1/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_min1.glb`: 6,393 triangles, 82 joints (own bone names), mesh `Minotaur`.
- Scale 100.92261513, z offset 0. Strides: walk 1.678 m, run 3.0383 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Run2`, sprint `Sprint`, cast `Cast`.
- Durations in seconds: Attack 0.979, Cast 0.979, Dead 1, Death 1.2, Fidget 2, Hit 0.5, Running 0.6, Standing 2, Walking 0.8, Run2 0.7, Sprint 0.58.
- Material variants: `min1_a`, `min1_b`, `min1_c`.
- Attachments: `mm6_min1_axe.glb` on `Axe`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_min1_opus before --world mm6 --ids 580,581,582
```
