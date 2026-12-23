# MM6 · Thief in a hooded cloak (`mm6_thf`)

Section B. Good candidates. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/B02_mm6_thf.md and do it.`

---

You are the lead for one character: **the MM6 thief in a hooded cloak**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_thf_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Cloak and hood hide most of him; the body texture is weak.
- **Watch:** Face in the hood shadow must still read. Cloak open in front, over bent arms. Two daggers.
- **What the user said before (binding):** Three body retextures were rejected earlier (REDUCTION_LEDGER.md). Show the texture on the model early.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 3 maps (Free Haven Sewer, Shadow Guild, Shadow Guild Hideout); 1 placed by hand on 1 map.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 637 | Thief | BThief A | `thf_a` |
| 638 | Burglar | BThief B | `thf_b` |
| 639 | Rogue | BThief C | `thf_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_thf/native/` (tier recolours in `level_generation/creatures/mm6_thf/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_thf_claude/references_hd/`, `level_generation/creatures/mm6_thf_rebuild_claude/references_hd/`, `level_generation/creatures/mm6_thf_reduce_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_thf_claude/references_head/`, `level_generation/creatures/mm6_thf_rebuild_claude/references_head/`.
- History, newest decisions first: `mm6_thf_rebuild_claude/`, `mm6_thf_reduce_claude/`, `mm6_thf_claude/`, `mm6_thf/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_thf.glb`: 9,638 triangles, 128 joints (MM9 skeleton names), mesh `Thief`.
- Scale 93.26, z offset 0. Strides: walk 1.9178 m, run 2.666 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `AttackRanged`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Running`, cast `Attack`, attack2 `Attack2`.
- Durations in seconds: Standing 1.5, Walking 1.1, Running 0.4, Fidget 3, Attack 0.733, Attack2 0.6, AttackRanged 0.733, Hit 0.733, Death 1.3, Walk2 0.8, Jog 0.5, Dead 1.
- Material variants: `thf_a`, `thf_b`, `thf_c`.
- Attachments: none.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_thf_opus before --world mm6 --ids 637,638,639
```
