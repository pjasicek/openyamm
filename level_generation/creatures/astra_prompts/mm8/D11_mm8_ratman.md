# MM8 · Ratman with sword (`mm8_ratman`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm8/D11_mm8_ratman.md and do it.`

---

You are the lead for one character: **the MM8 ratman with sword**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm8_ratman_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** Good pose; body lost in brown.
- **Watch:** Rat head and tail, deep crouch. Human clips need a lot of work for this stance.
- **Closest finished example:** `level_generation/creatures/mm6_pman_astra/`.
- **In the game:** can spawn on 5 maps (Chapel of Eep, Church of Eep, Dire Wolf Den, Grand Temple of Eep, Smuggler's Cove); 2 placed by hand on 2 maps.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 37 | Ratman | Wererat Ratman Form Male A | `ratman_a` |
| 38 | Wererat | Wererat Ratman Form Male B | `ratman_b` |
| 39 | Greater Wererat | Wererat Ratman Form Male C | `ratman_c` |

## Inputs

- Original sprites: `assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites/m448*.bmp`, `assets_legacy/sprites_monsters_remaining_20261021/assets_dev/engine/sprites/m448*.bmp`.
- HD body masters to gate and reuse: `level_generation/creatures/mm8_ratman_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm8_ratman_texpass_claude/references_head/`.
- History, newest decisions first: `mm8_ratman_lodrepair_claude/`, `mm8_ratman_texpass_claude/`, `mm8_ratman_reduce_claude/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm8/models/mm8_ratman.glb`: 7,831 triangles, 59 joints (own bone names), mesh `Ratman`.
- Scale 103.0679, z offset 0. Strides: walk 1.867 m, run 3.438 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Running`, sprint `Sprint`.
- Durations in seconds: Attack 1.633, Dead 1, Death 1.067, Fidget 2, Hit 0.5, Running 0.8, Standing 2, Walking 0.8, Sprint 0.58.
- Material variants: `ratman_a`, `ratman_b`, `ratman_c`.
- Attachments: `mm8_ratman_sword.glb` on `Sword`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: `mm8_ratman_actor_models_keep_native_roles` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm8_ratman_opus before --world mm8 --ids 37,38,39
```
