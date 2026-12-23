# MM6 · Guardian of VARN (`mm6_jak1`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/D09_mm6_jak1.md and do it.`

---

You are the lead for one character: **the MM6 guardian of VARN**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_jak1_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** One of the best of MM6.
- **Watch:** Little to win. Jackal head, gold collar, kilt, two-handed spear.
- **What the user said before (binding):** Earlier you asked for a texture-only revision of him (mm6_jak1_codex). Look there before changing the shape.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 1 map (Tomb of VARN); 2 placed by hand on 2 maps.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 562 | Defender of VARN | Jackalman A | `jak1_a` |
| 563 | Sentinel of VARN | Jackalman B | `jak1_b` |
| 564 | Guardian of VARN | Jackalman C | `jak1_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_jak1/native/` (tier recolours in `level_generation/creatures/mm6_jak1/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_jak1_codex/references_hd/`.
- HD head views: `level_generation/creatures/mm6_jak1_codex/references_head/`.
- History, newest decisions first: `mm6_jak1_codex/`, `mm6_jak1/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_jak1.glb`: 7,480 triangles, 58 joints (own bone names), mesh `Body.002`.
- Scale 109.233628, z offset 0. Strides: walk 1.7152 m, run 3.2027 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Run`, sprint `Sprint`, cast `Cast`.
- Durations in seconds: Attack 2.513, Cast 1.708, Dead 1, Death 1.958, Fidget 3.288, Hit 0.5, Standing 3, Walking 0.8, Walk2 0.82, Run 0.74, Sprint 0.62.
- Material variants: `jak1_a`, `jak1_b`, `jak1_c`.
- Attachments: `mm6_jak1_staff.glb` on `Staff`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_jak1_opus before --world mm6 --ids 562,563,564
```
