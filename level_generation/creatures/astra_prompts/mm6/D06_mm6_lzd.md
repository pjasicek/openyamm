# MM6 · Lizard man archer (`mm6_lzd`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/D06_mm6_lzd.md and do it.`

---

You are the lead for one character: **the MM6 lizard man archer**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_lzd_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** Good; face and scales are simple.
- **Watch:** Reptile head, scales that do not shimmer, clawed feet, bow and arrow release. Check for a tail in the sprite.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 2 maps (Bootleg Bay, Castle Ironfist).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 571 | Lizard Man | LizardArch A | `lzd_a` |
| 572 | Lizard Archer | LizardArch B | `lzd_b` |
| 573 | Lizard Wizard | LizardArch C | `lzd_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_lzd/native/` (tier recolours in `level_generation/creatures/mm6_lzd/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_lzd_codex/references_hd/`, `level_generation/creatures/mm6_lzd_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_lzd_codex/references_head/`, `level_generation/creatures/mm6_lzd_texpass_claude/references_head/`.
- History, newest decisions first: `mm6_lzd_lodrepair_claude/`, `mm6_lzd_texpass_claude/`, `mm6_lzd_reduce_claude/`, `mm6_lzd_codex/`, `mm6_lzd/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_lzd.glb`: 6,888 triangles, 66 joints (own bone names), mesh `Lizard`.
- Scale 105.473370075, z offset 0. Strides: walk 1.2426 m, run 2.2999 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, cast `Cast`.
- Durations in seconds: Attack 1.133, Cast 1.133, Dead 1, Death 2, Fidget 2, Hit 0.5, Running 0.8, Standing 2, Walking 0.8, Walk2 0.9, Jog 0.83.
- Material variants: `lzd_a`, `lzd_b`, `lzd_c`.
- Attachments: `mm6_lzd_bow.glb` on `Bow`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_lzd_opus before --world mm6 --ids 571,572,573
```
