# MM6 · Medusa (`mm6_med`)

Section E. Poor fit. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/E05_mm6_med.md and do it.`

---

You are the lead for one character: **the MM6 medusa**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_med_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Poor fit for this route.** Human clips do not fit this body. Keep the installed skeleton layout and clips as the starting point and say in stage 1 what is really gained. If the trial body is not clearly better than the installed one, tell the user and stop before textures.

## The character

- **Today:** Good. Snake tail instead of legs, snakes for hair.
- **Watch:** Human upper body on a long tail: no leg clips fit. Tail chain and snake hair need authored motion.
- **Closest finished example:** `level_generation/creatures/mm6_pfem_astra/`.
- **In the game:** can spawn on 2 maps (Temple of the Moon, Temple of the Snake).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 574 | Medusa | BMedusa A | `med_a` |
| 575 | Medusa Enchantress | BMedusa B | `med_b` |
| 576 | Gorgon | BMedusa C | `med_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_med/native/` (tier recolours in `level_generation/creatures/mm6_med/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_med_claude/references_hd/`, `level_generation/creatures/mm6_med_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_med_claude/references_head/`, `level_generation/creatures/mm6_med_texpass_claude/references_head/`.
- History, newest decisions first: `mm6_med_texpass_claude/`, `mm6_med_reduce_claude/`, `mm6_med_claude/`, `mm6_med/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_med.glb`: 9,684 triangles, 107 joints (own bone names), mesh `Body`.
- Scale 90.1, z offset 0. Strides: walk 0.75 m.
- Clips by role: standing `Standing`, walking `Walk`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Running`, cast `Cast`.
- Durations in seconds: Attack 1.267, Cast 1.5, Dead 1, Death 1.6, Fidget 2.4, Hit 0.733, Running 0.667, Standing 3, Walk 0.9.
- Material variants: `med_a`, `med_b`, `med_c`.
- Attachments: none.
- Regression case: `mm6_medusa_actor_model_tiers_follow_sprite_scales` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_med_opus before --world mm6 --ids 574,575,576
```
