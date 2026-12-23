# MM6 · Titan (`mm6_ttn`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/D08_mm6_ttn.md and do it.`

---

You are the lead for one character: **the MM6 titan**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_ttn_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** Good; very large, so textures are seen close to the feet.
- **Watch:** A giant: the player looks at knees and sandals. Put texture density and detail there. Use `--size 3` for captures.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 2 maps (Hermit's Isle, Paradise Valley).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 640 | Titan | BTitan A | `ttn_a` |
| 641 | Noble Titan | BTitan B | `ttn_b` |
| 642 | Supreme Titan | BTitan C | `ttn_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_ttn1/native/`.
- HD body masters to gate and reuse: `level_generation/creatures/mm6_ttn1_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_ttn1_claude/references_head/`.
- History, newest decisions first: `mm6_ttn_rebuild_claude/`, `mm6_ttn_reduce_claude/`, `mm6_ttn1_claude/`, `mm6_ttn1/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_ttn.glb`: 10,736 triangles, 56 joints (own bone names), mesh `Titan.010`.
- Scale 331.8, z offset 0. Strides: walk 0.902 m, run 1.255 m.
- Clips by role: standing `Standing`, walking `WalkHeavy`, attack_melee `Cast`, attack_ranged `Cast`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Walking`, cast `Cast`.
- Durations in seconds: Cast 2.25, Dead 0.042, Death 2.208, Fidget 0.625, Hit 0.75, Ranged 1.458, Running 0.625, Standing 2, Walking 1.042, WalkHeavy 1.5.
- Material variants: `ttn_a`, `ttn_b`, `ttn_c`.
- Attachments: none.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_ttn_opus before --world mm6 --ids 640,641,642 --size 3
```
