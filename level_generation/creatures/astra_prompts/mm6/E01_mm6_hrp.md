# MM6 · Harpy (`mm6_hrp`)

Section E. Poor fit. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/E01_mm6_hrp.md and do it.`

---

You are the lead for one character: **the MM6 harpy**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_hrp_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Poor fit for this route.** Human clips do not fit this body. Keep the installed skeleton layout and clips as the starting point and say in stage 1 what is really gained. If the trial body is not clearly better than the installed one, tell the user and stop before textures.

## The character

- **Today:** Good. Wings instead of a normal upper back; bird legs.
- **Watch:** Wings need their own chains and flight clips. Feathers as layered strips.
- **Closest finished example:** `level_generation/creatures/mm6_pfem_astra/`.
- **In the game:** can spawn on 2 maps (Frozen Highlands, Mire of the Damned).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 556 | Harpy | BHarpy A | `hrp_a` |
| 557 | Harpy Hag | BHarpy B | `hrp_b` |
| 558 | Harpy Witch | BHarpy C | `hrp_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_hrp/native/` (tier recolours in `level_generation/creatures/mm6_hrp/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_hrp_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_hrp_claude/references_head/`.
- History, newest decisions first: `mm6_hrp_rework_codex/`, `mm6_hrp_reduce_claude/`, `mm6_hrp_claude/`, `mm6_hrp/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_hrp.glb`: 9,528 triangles, 59 joints (own bone names), mesh `Body.002`.
- Scale 100.0, z offset 0. Strides: walk 2.2 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Running`, cast `Cast`.
- Durations in seconds: Attack 1.75, Cast 1.625, Dead 1, Death 1.875, Fidget 2.25, Hit 1.125, Running 0.875, Standing 1.125, Walking 1.125.
- Material variants: `hrp_a`, `hrp_b`, `hrp_c`.
- Attachments: none.
- Regression case: `mm6_harpy_actor_model_tiers_and_flight_clips` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_hrp_opus before --world mm6 --ids 556,557,558
```
