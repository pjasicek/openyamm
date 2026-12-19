# MM6 · Druidess (`mm6_dru1`)

Section A. Do first. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/A05_mm6_dru1.md and do it.`

---

You are the lead for one character: **the MM6 druidess**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_dru1_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Bare arms, legs and face on a simple body: exactly where this route helps most.
- **Watch:** Hood, braids and cloak need separate layers. Bare shoulders and hips must deform cleanly. Tasteful, as the original sprite, nothing more revealing.
- **What the user said before (binding):** "attack - I want I think something from library instead, like can be boxing, one handed punch or whatever. cast is fine now." Keep the attack and cast that came out of this.
- **Closest finished example:** `level_generation/creatures/mm6_pfem_astra/`.
- **In the game:** can spawn on 4 maps (Silver Cove, Superior Temple of Baa, Temple of the Moon, The Monolith).
- **Also used in:** XEEN (1 rows in `assets_dev/worlds/xeen/models/actors*.yml`). Update those rows with the install and check one of them in the game.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 517 | Druid | Druidess A | `dru1_a` |
| 518 | Great Druid | Druidess B | `dru1_b` |
| 519 | Grand Druid | Druidess C | `dru1_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_dru1/native/` (tier recolours in `level_generation/creatures/mm6_dru1/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_dru1_claude/references_hd/`, `level_generation/creatures/mm6_dru1_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_dru1_claude/references_head/`, `level_generation/creatures/mm6_dru1_reduce_claude/references_head/`.
- History, newest decisions first: `mm6_dru1_texpass_claude/`, `mm6_dru1_reduce_claude/`, `mm6_dru1_anim_claude/`, `mm6_dru1_claude/`, `mm6_dru1/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_dru1.glb`: 6,455 triangles, 118 joints (own bone names), mesh `Druidess`.
- Scale 110.4, z offset 0. Strides: walk 1.42 m, run 2.2475 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, cast `Cast`.
- Durations in seconds: Attack 1.333, Cast 1.267, Dead 1, Death 1, Fidget 1, Hit 0.5, Standing 2, Walking 0.8, Jog 0.7.
- Material variants: `dru1_a`, `dru1_b`, `dru1_c`.
- Attachments: none.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_dru1_astra before --world mm6 --ids 517,518,519
```
