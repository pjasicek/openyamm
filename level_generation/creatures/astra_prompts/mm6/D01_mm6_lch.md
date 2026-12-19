# MM6 · Lich (`mm6_lch`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/D01_mm6_lch.md and do it.`

---

You are the lead for one character: **the MM6 lich**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_lch_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** Thin bones in oversized red boots; looks clownish.
- **Watch:** Best monster pick of MM6. Skeleton limbs, torn robe, crown, chest armour. Give him boots or wrappings that fit the legs, as the sprite allows.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 4 maps (Agar's Laboratory, Castle Darkmoor, Corlagon's Estate, Tomb of Ethric the Mad); 3 placed by hand on 3 maps.
- **Also used in:** XEEN (3 rows in `assets_dev/worlds/xeen/models/actors*.yml`). Update those rows with the install and check one of them in the game.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 568 | Lich | BLich A | `lch_a` |
| 569 | Greater Lich | BLich B | `lch_b` |
| 570 | Power Lich | BLich C | `lch_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_lch/native/` (tier recolours in `level_generation/creatures/mm6_lch/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_lch_codex/references_hd/`, `level_generation/creatures/mm6_lch_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_lch_codex/references_head/`, `level_generation/creatures/mm6_lch_texpass_claude/references_head/`.
- History, newest decisions first: `mm6_lch_lodrepair_claude/`, `mm6_lch_texpass_claude/`, `mm6_lch_codex/`, `mm6_lch/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_lch.glb`: 6,290 triangles, 54 joints (own bone names), mesh `Lich_LOD0`.
- Scale 111.6, z offset 0. Strides: walk 1.588 m, run 2.5016 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, cast `Cast`.
- Durations in seconds: Attack 1.267, Cast 1.267, Dead 1, Death 1.3, Fidget 1.4, Hit 0.733, Standing 2, Walking 0.8, Jog 0.7.
- Material variants: `lch_a`, `lch_b`, `lch_c`.
- Attachments: none.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_lch_astra before --world mm6 --ids 568,569,570
```
