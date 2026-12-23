# MM6 · Cannibal man with spear and shield (`mm6_natm`)

Section B. Good candidates. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/B07_mm6_natm.md and do it.`

---

You are the lead for one character: **the MM6 cannibal man with spear and shield**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_natm_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Strong idea, weak anatomy in shoulders and knees.
- **Watch:** Bare torso: shoulders, chest and back must hold in the spear thrust. Feathers as clean clumps, not shards.
- **What the user said before (binding):** You compared an earlier reduced face with the installed one and the new one looked worse: pouting lips, broader nose, longer jaw. Keep his face.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 2 maps (Bootleg Bay, Temple of Tsantsa).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 616 | Cannibal | PeasantM4 A | `natm_a` |
| 617 | Head Hunter | PeasantM4 B | `natm_b` |
| 618 | Witch Doctor | PeasantM4 C | `natm_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_natm/native/` (tier recolours in `level_generation/creatures/mm6_natm/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_natm_claude/references_hd/`, `level_generation/creatures/mm6_natm_codex/references_hd/`, `level_generation/creatures/mm6_natm_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_natm_claude/references_head/`, `level_generation/creatures/mm6_natm_codex/references_head/`.
- History, newest decisions first: `mm6_natm_texpass_claude/`, `mm6_natm_reduce_claude/`, `mm6_natm_claude/`, `mm6_natm_codex/`, `mm6_natm/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_natm.glb`: 6,003 triangles, 59 joints (own bone names), mesh `Natm`.
- Scale 105.2, z offset 0. Strides: walk 1.8 m, run 2.9 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Cast`.
- Durations in seconds: Attack 1, Cast 1.3, Dead 1, Death 1.8, Fidget 2.367, Hit 0.5, Running 0.733, Standing 3, Walking 1, Walk2 0.82, Jog 0.66, Sprint 0.56.
- Material variants: `natm_a`, `natm_b`, `natm_c`.
- Attachments: `mm6_natm_spear.glb` on `Spear`, `mm6_natm_buckler.glb` on `Buckler`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_natm_opus before --world mm6 --ids 616,617,618
```
