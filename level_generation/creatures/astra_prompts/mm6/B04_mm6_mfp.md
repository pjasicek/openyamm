# MM6 · Cutpurse woman in a sari (`mm6_mfp`)

Section B. Good candidates. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/B04_mm6_mfp.md and do it.`

---

You are the lead for one character: **the MM6 cutpurse woman in a sari**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_mfp_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Flat tube of a skirt with a stamped pattern.
- **Watch:** Draped cloth with real folds; the dot pattern must follow them and must not shimmer far away. Jewellery as geometry only where it shows.
- **Closest finished example:** `level_generation/creatures/mm6_pfem_astra/`.
- **In the game:** can spawn on 2 maps (Misty Islands, Shadow Guild).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 601 | Cutpurse | PeasantF3 A | `mfp_a` |
| 602 | Bounty Hunter | PeasantF3 B | `mfp_b` |
| 603 | Assassin | PeasantF3 C | `mfp_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_mfp/native/` (tier recolours in `level_generation/creatures/mm6_mfp/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_mfp_codex/references_hd/`, `level_generation/creatures/mm6_mfp_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_mfp_codex/references_head/`, `level_generation/creatures/mm6_mfp_texpass_claude/references_head/`.
- History, newest decisions first: `mm6_mfp_attacks_claude/`, `mm6_mfp_texpass_claude/`, `mm6_mfp_reduce_claude/`, `mm6_mfp_animfix_claude/`, `mm6_mfp_codex/`, `mm6_mfp/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_mfp.glb`: 7,939 triangles, 121 joints (own bone names), mesh `PeasantF3`.
- Scale 107.495710585, z offset 0. Strides: walk 1.6 m, run 2.05 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Attack`.
- Durations in seconds: Attack 1, Dead 1, Death 2.144, Fidget 2, Hit 0.812, Running 0.8, Standing 2, Walking 1.2, Walk2 0.84, Jog 0.58, Sprint 0.46.
- Material variants: `mfp_a`, `mfp_b`, `mfp_c`.
- Attachments: `mm6_mfp_knife.glb` on `Knife`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_mfp_opus before --world mm6 --ids 601,602,603
```
