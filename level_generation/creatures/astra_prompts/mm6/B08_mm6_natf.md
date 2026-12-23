# MM6 · Cannibal woman with curved blade and long shield (`mm6_natf`)

Section B. Good candidates. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/B08_mm6_natf.md and do it.`

---

You are the lead for one character: **the MM6 cannibal woman with curved blade and long shield**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_natf_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Reads well from afar; face and hands are simple.
- **Watch:** Skin, feathers and shield must match the installed cannibal man (`mm6_natm`); do not rework him here. Short hair as one shell.
- **Closest finished example:** `level_generation/creatures/mm6_pfem_astra/`.
- **In the game:** can spawn on 2 maps (Bootleg Bay, Temple of Tsantsa).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 604 | Cannibal | PeasantF4 A | `natf_a` |
| 605 | Head Hunter | PeasantF4 B | `natf_b` |
| 606 | Witch Doctor | PeasantF4 C | `natf_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_natf/native/` (tier recolours in `level_generation/creatures/mm6_natf/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_natf_texpass_claude/references_hd/`.
- HD head views: none found as a separate set. Make them.
- History, newest decisions first: `mm6_natf_texpass_claude/`, `mm6_natf_reduce_claude/`, `mm6_natf_anim_claude/`, `mm6_natf_codex/`, `mm6_natf/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_natf.glb`: 8,613 triangles, 122 joints (own bone names), mesh `Natf`.
- Scale 107.88625268173915, z offset 0. Strides: walk 1.8 m, run 2.85 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Cast`.
- Durations in seconds: Attack 0.933, Cast 1.433, Dead 1, Death 1.3, Fidget 3, Hit 0.7, Running 0.8, Standing 3, Walking 0.8, Walk2 0.83, Jog 0.66, Sprint 0.56.
- Material variants: `natf_a`, `natf_b`, `natf_c`.
- Attachments: `mm6_natf_blade.glb` on `ForearmBlade`, `mm6_natf_shield.glb` on `LeafShield`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_natf_opus before --world mm6 --ids 604,605,606
```
