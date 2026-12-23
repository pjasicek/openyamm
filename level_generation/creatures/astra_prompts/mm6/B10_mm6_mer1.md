# MM6 · Merchant (`mm6_mer1`)

Section B. Good candidates. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/B10_mm6_mer1.md and do it.`

---

You are the lead for one character: **the MM6 merchant**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_mer1_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Rebuilt on the MM9 rig and fine from afar, but you hardly ever meet him.
- **Watch:** Fat body with a real belly and a tunic skirt. Arms must clear the belly in every clip.
- **What the user said before (binding):** Earlier you asked for "head and hands too", not only the body.
- **Closest finished example:** `level_generation/creatures/mm6_pman_astra/`.
- **In the game:** 1 placed by hand on 1 map.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 577 | Peasant | Merchant A | `mer1_a` |
| 578 | Peasant | Merchant B | `mer1_b` |
| 579 | Peasant | Merchant C | `mer1_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_mer1/native/` (tier recolours in `level_generation/creatures/mm6_mer1/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_mer1_codex/references_hd/`, `level_generation/creatures/mm6_mer1_rebuild_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_mer1_codex/references_head/`, `level_generation/creatures/mm6_mer1_rebuild_claude/references_head/`.
- History, newest decisions first: `mm6_mer1_rebuild_claude/`, `mm6_mer1_reduce_claude/`, `mm6_mer1_codex/`, `mm6_mer1/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_mer1.glb`: 10,584 triangles, 137 joints (MM9 skeleton names), mesh `Merchant`.
- Scale 101.55, z offset 0. Strides: walk 1.7251 m, run 2.0628 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, cast `Attack`.
- Durations in seconds: Standing 1.033, Walking 1.367, Running 1, Fidget 3.867, Attack 0.667, Hit 1.033, Death 1.033, Walk2 1.133, Jog 1, Dead 1.
- Material variants: `mer1_a`, `mer1_b`, `mer1_c`.
- Attachments: `mm6_mer1_club.glb` on `Club`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_mer1_opus before --world mm6 --ids 577,578,579
```
