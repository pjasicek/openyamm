# MM6 · Devil (flying) (`mm6_wdm`)

Section E. Poor fit. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/E04_mm6_wdm.md and do it.`

---

You are the lead for one character: **the MM6 devil (flying)**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_wdm_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Poor fit for this route.** Human clips do not fit this body. Keep the installed skeleton layout and clips as the starting point and say in stage 1 what is really gained. If the trial body is not clearly better than the installed one, tell the user and stop before textures.

## The character

- **Today:** Good, and other work depends on it.
- **Watch:** Same warning as the walking devil: Kreegan castes are built on it. Ask the user first. Wings and flight clips.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 2 maps (Sweet Water, The Hive).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 499 | Devil Captain | DemonFly A | `wdm_a` |
| 500 | Devil Master | DemonFly B | `wdm_b` |
| 501 | Devil King | DemonFly C | `wdm_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_wdm/native/` (tier recolours in `level_generation/creatures/mm6_wdm/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_wdm_claude/references_hd/`, `level_generation/creatures/mm6_wdm_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_wdm_claude/references_head/`, `level_generation/creatures/mm6_wdm_texpass_claude/references_head/`.
- History, newest decisions first: `mm6_wdm_texpass_claude/`, `mm6_wdm_reduce_claude/`, `mm6_wdm_claude/`, `mm6_wdm/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_wdm.glb`: 8,846 triangles, 34 joints (Mixamo names), mesh `Demon.002`.
- Scale 130.0, z offset 0. Strides: walk 5.6 m.
- Clips by role: standing `Flight`, walking `Flight`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Flight`, run `Flight`, cast `Cast`.
- Durations in seconds: Attack 1.083, Cast 1.292, Dead 1, Death 1.25, Flight 3, Hit 0.75.
- Material variants: `wdm_a`, `wdm_b`, `wdm_c`.
- Attachments: none.
- Regression case: `mm6_wdm_actor_model_tiers_follow_sprite_scales` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_wdm_opus before --world mm6 --ids 499,500,501
```
