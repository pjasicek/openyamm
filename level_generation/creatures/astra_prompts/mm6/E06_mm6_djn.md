# MM6 · Genie (`mm6_djn`)

Section E. Poor fit. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/E06_mm6_djn.md and do it.`

---

You are the lead for one character: **the MM6 genie**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_djn_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Poor fit for this route.** Human clips do not fit this body. Keep the installed skeleton layout and clips as the starting point and say in stage 1 what is really gained. If the trial body is not clearly better than the installed one, tell the user and stop before textures.

## The character

- **Today:** Good. Smoke tail instead of legs.
- **Watch:** No legs. Only torso, arms and face gain from this route.
- **What the user said before (binding):** You disliked the left forearm bracer texture and accepted it only for now. Fix it here.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 2 maps (Shadow Guild, Tomb of VARN); 1 placed by hand on 1 map.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 544 | Genie | BGenie A | `djn_a` |
| 545 | Djinn | BGenie B | `djn_b` |
| 546 | Efreet | BGenie C | `djn_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_djn/native/` (tier recolours in `level_generation/creatures/mm6_djn/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_djn_claude/references_hd/`, `level_generation/creatures/mm6_djn_texpass_claude/references_hd/`, `level_generation/creatures/mm6_djn_reduce_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_djn_claude/references_head/`, `level_generation/creatures/mm6_djn_texpass_claude/references_head/`.
- History, newest decisions first: `mm6_djn_texpass_claude/`, `mm6_djn_reduce_claude/`, `mm6_djn_claude/`, `mm6_djn/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_djn.glb`: 8,443 triangles, 60 joints (own bone names), mesh `Body.002`.
- Scale 72.1, z offset 0. Strides: walk 1.65 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Running`, cast `Cast`.
- Durations in seconds: Attack 1.5, Cast 1.5, Dead 1, Death 1.8, Fidget 2.4, Hit 0.733, Running 0.8, Standing 3, Walking 1.2.
- Material variants: `djn_a`, `djn_b`, `djn_c`.
- Attachments: none.
- Regression case: `mm6_genie_actor_model_tiers_and_cast_clips` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_djn_opus before --world mm6 --ids 544,545,546
```
