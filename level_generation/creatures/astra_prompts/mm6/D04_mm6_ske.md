# MM6 · Skeleton with sword (`mm6_ske`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/D04_mm6_ske.md and do it.`

---

You are the lead for one character: **the MM6 skeleton with sword**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_ske_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** Already good.
- **Watch:** Bones only: no skin, no cloth. Many thin parts, so watch triangles and far LODs. Keep the hand-made body motion in the attack.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 4 maps (Corlagon's Estate, Mire of the Damned, Temple of Baa, Tomb of Ethric the Mad).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 628 | Skeleton | Skeleton A | `ske_a` |
| 629 | Skeleton Knight | Skeleton B | `ske_b` |
| 630 | Skeleton Lord | Skeleton C | `ske_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_ske/native/` (tier recolours in `level_generation/creatures/mm6_ske/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_ske_claude/references_hd/`, `level_generation/creatures/mm6_ske_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_ske_claude/references_head/`, `level_generation/creatures/mm6_ske_texpass_claude/references_head/`.
- History, newest decisions first: `mm6_ske_lodrepair_claude/`, `mm6_ske_texpass_claude/`, `mm6_ske_reduce_claude/`, `mm6_ske_claude/`, `mm6_ske/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_ske.glb`: 6,292 triangles, 54 joints (Mixamo names), mesh `Skeleton`.
- Scale 123.6, z offset 0. Strides: walk 1.5398 m, run 2.5469 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Attack`.
- Durations in seconds: Attack 1.5, Dead 1, Death 2.833, Fidget 1.208, Hit 0.75, Running 0.708, Standing 2.5, Walking 1.083, Walk2 0.92, Jog 0.76, Sprint 0.62.
- Material variants: `ske_a`, `ske_b`, `ske_c`.
- Attachments: `mm6_ske_sword.glb` on `Sword`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: `mm6_gua_actor_models_bind_new_sorpigal_guards` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_ske_opus before --world mm6 --ids 628,629,630
```
