# MM6 · Thug with spiked mace (`mm6_fgt`)

Section C. Little to gain. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/C03_mm6_fgt.md and do it.`

---

You are the lead for one character: **the MM6 thug with spiked mace**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_fgt_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Low priority.** The installed model is already good. Before you start modelling, compare it with the masters and write down three things that would clearly get better. If you cannot, tell the user so and stop.

## The character

- **Today:** Reworked and installed on 2026-12-02 (`mm6_fgt_rework_codex`).
- **Watch:** There are **uncommitted changes** by another session in `mm6_fgt.glb` and that project (seen 2026-12-18). Ask the user whether that work is finished before you start.
- **What the user said before (binding):** You found his head bobbing too much while running and asked for a walk instead. He was later re-animated; read the newest record.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 3 maps (Dragoons' Caverns, Shadow Guild Hideout, Warlord's Fortress).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 538 | Thug | FighterLeath A | `fgt_a` |
| 539 | Ruffian | FighterLeath B | `fgt_b` |
| 540 | Brigand | FighterLeath C | `fgt_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_fgt/native/` (tier recolours in `level_generation/creatures/mm6_fgt/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_fgt_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_fgt_claude/references_head/`.
- History, newest decisions first: `mm6_fgt_rework_codex/`, `mm6_fgt_claude/`, `mm6_fgt_reduce_claude/`, `mm6_fgt/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_fgt.glb`: 6,871 triangles, 59 joints (MM9 skeleton names), mesh `Thug`.
- Scale 122.8, z offset 0. Strides: walk 1.602 m, run 1.602 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Walking`, sprint `Sprint`, cast `Attack`.
- Durations in seconds: Attack 1.34, Dead 1, Death 0.625, Fidget 1.5, Hit 0.75, Running 0.8, Standing 2, Walking 0.8, Sprint 0.57.
- Material variants: `fgt_a`, `fgt_b`, `fgt_c`.
- Attachments: `mm6_fgt_mace.glb` on `Mace`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: `mm6_thug_actor_model_tiers_and_mace` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_fgt_opus before --world mm6 --ids 538,539,540
```
