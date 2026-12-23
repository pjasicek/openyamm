# MM8 · Centaur archer (`mm8_centaur`)

Section E. Poor fit. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm8/E03_mm8_centaur.md and do it.`

---

You are the lead for one character: **the MM8 centaur archer**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm8_centaur_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Poor fit for this route.** Human clips do not fit this body. Keep the installed skeleton layout and clips as the starting point and say in stage 1 what is really gained. If the trial body is not clearly better than the installed one, tell the user and stop before textures.

## The character

- **Today:** Good. Horse body.
- **Watch:** Human torso on a horse. Legs and gaits belong to the quadruped playbook.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 1 map (Ravenshore).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 100 | Centaur | Centaur A | `centaur_a` |
| 101 | Centaur Warrior | Centaur B | `centaur_b` |
| 102 | Centaur Warlord | Centaur C | `centaur_c` |

## Inputs

- Original sprites: `assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites/m532*.bmp`, `assets_legacy/sprites_monsters_remaining_20261021/assets_dev/engine/sprites/m532*.bmp`.
- HD body masters to gate and reuse: `level_generation/creatures/mm8_centaur_texpass_claude/references_hd/`.
- HD head views: none found as a separate set. Make them.
- History, newest decisions first: `mm8_centaur_lodrepair_claude/`, `mm8_centaur_texpass_claude/`, `mm8_centaur_reduce_claude/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm8/models/mm8_centaur.glb`: 9,149 triangles, 72 joints (own bone names), mesh `Centaur`.
- Scale 102.49905384615383, z offset 0. Strides: walk 1.776 m, run 3.0656 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Run2`, cast `Attack`.
- Durations in seconds: Attack 1.5, Cast 1.5, Dead 1, Death 1.75, Fidget 1.25, Hit 0.875, Running 0.667, Standing 2, Walking 0.75, Walk2 0.646, Run2 0.562.
- Material variants: `centaur_a`, `centaur_b`, `centaur_c`.
- Attachments: `mm8_centaur_bow.glb` on `Bow`, `mm8_centaur_quiver.glb` on `Quiver`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: `mm8_centaur_actor_models_keep_native_roles` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm8_centaur_opus before --world mm8 --ids 100,101,102
```
