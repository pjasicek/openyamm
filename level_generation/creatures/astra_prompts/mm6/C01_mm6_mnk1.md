# MM6 · Hooded monk (`mm6_mnk1`)

Section C. Little to gain. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/C01_mm6_mnk1.md and do it.`

---

You are the lead for one character: **the MM6 hooded monk**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_mnk1_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Low priority.** The installed model is already good. Before you start modelling, compare it with the masters and write down three things that would clearly get better. If you cannot, tell the user so and stop.

## The character

- **Today:** Already good: robe and a black hood with no face.
- **Watch:** Little to win. If done: cleaner sleeves and folded arms, softer robe folds. The hood stays empty and dark.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 3 maps (Silver Helm Outpost, Temple of the Fist, Temple of the Sun); 1 placed by hand on 1 map.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 583 | Novice Monk | BMonk A | `mnk1_a` |
| 584 | Initiate Monk | BMonk B | `mnk1_b` |
| 585 | Master Monk | BMonk C | `mnk1_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_mnk1/native/` (tier recolours in `level_generation/creatures/mm6_mnk1/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_mnk1_codex/references_hd/`.
- HD head views: none found as a separate set. Make them.
- History, newest decisions first: `mm6_mnk1_robefix_claude/`, `mm6_mnk1_codex/`, `mm6_mnk1/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_mnk1.glb`: 7,047 triangles, 118 joints (own bone names), mesh `Monk`.
- Scale 105.142549, z offset 0. Strides: walk 1.7026 m, run 1.777 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Run2`, cast `Cast`.
- Durations in seconds: Attack 1.267, Cast 1, Dead 1, Death 2, Fidget 2, Hit 0.5, Running 0.8, Standing 2, Walking 0.8, Walk2 0.8, Run2 0.5.
- Material variants: `mnk1_a`, `mnk1_b`, `mnk1_c`.
- Attachments: none.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_mnk1_opus before --world mm6 --ids 583,584,585
```
