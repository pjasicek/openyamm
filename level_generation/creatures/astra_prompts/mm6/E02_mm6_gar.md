# MM6 · Gargoyle (`mm6_gar`)

Section E. Poor fit. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/E02_mm6_gar.md and do it.`

---

You are the lead for one character: **the MM6 gargoyle**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_gar_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Poor fit for this route.** Human clips do not fit this body. Keep the installed skeleton layout and clips as the starting point and say in stage 1 what is really gained. If the trial body is not clearly better than the installed one, tell the user and stop before textures.

## The character

- **Today:** Good. Stone skin, large bat wings.
- **Watch:** Wings and reversed legs. Stone must not stretch like skin.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 1 map (Silver Cove).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 541 | Stone Gargoyle | BGargoyle A | `gar_a` |
| 542 | Marble Gargoyle | BGargoyle B | `gar_b` |
| 543 | Diamond Gargoyle | BGargoyle C | `gar_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_gar/native/` (tier recolours in `level_generation/creatures/mm6_gar/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_gar_codex/references_hd/`, `level_generation/creatures/mm6_gar_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_gar_codex/references_head/`, `level_generation/creatures/mm6_gar_texpass_claude/references_head/`.
- History, newest decisions first: `mm6_gar_texpass_claude/`, `mm6_gar_codex/`, `mm6_gar_reduce_claude/`, `mm6_gar/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_gar.glb`: 7,249 triangles, 102 joints (own bone names), mesh `BodyReduced`.
- Scale 94.29, z offset 0. Strides: walk 2.4 m.
- Clips by role: standing `Flight`, walking `Flight`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Attack`, run `Flight`, cast `Attack`.
- Durations in seconds: Attack 1.5, Dead 0.033, Death 0.95, Flight 0.75, Hit 0.75.
- Material variants: `gar_a`, `gar_b`, `gar_c`.
- Attachments: none.
- Regression case: `mm6_gargoyle_actor_model_tiers_clips_and_rubble` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_gar_opus before --world mm6 --ids 541,542,543
```
