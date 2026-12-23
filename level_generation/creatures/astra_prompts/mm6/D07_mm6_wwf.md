# MM6 · Werewolf (`mm6_wwf`)

Section D. Human-shaped monsters. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/D07_mm6_wwf.md and do it.`

---

You are the lead for one character: **the MM6 werewolf**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_wwf_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Not a human body.** Take proportions from the sprite and masters, not from a human base mesh. Audition clips on a proxy of this body in stage 2 before building the rig, and keep the installed clips where they win (they were fitted to this body).

## The character

- **Today:** Fine, and **you chose to keep it**.
- **Watch:** Ask the user before starting: a new body goes against an earlier decision.
- **What the user said before (binding):** "I preferred the old werewolf I think, just maybe do the retexture on the model again? and keep the model and anims as they were." A rebuilt model was taken out again for this.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 2 maps (Blackshire, Lair of the Wolf); 1 placed by hand on 1 map.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 643 | Wolfman | Werewolf A | `wwf_a` |
| 644 | Werewolf | Werewolf B | `wwf_b` |
| 645 | Greater Werewolf | Werewolf C | `wwf_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_wfigt1/native/`.
- HD body masters to gate and reuse: `level_generation/creatures/mm6_wwf_rebuild_claude/references_hd/`, `level_generation/creatures/mm6_wwf_texpass_claude/references_hd/`.
- HD head views: none found as a separate set. Make them.
- History, newest decisions first: `mm6_wwf_texpass_claude/`, `mm6_wwf_rebuild_claude/`, `mm6_wwf_reduce_claude/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_wwf.glb`: 6,489 triangles, 25 joints (own bone names), mesh `Werewolf.003`.
- Scale 145.1, z offset 0. Strides: walk 1.7988 m, run 2.8999 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Run2`, sprint `Sprint`, cast `Attack`.
- Durations in seconds: Attack 0.5, Dead 0.042, Death 2.875, Fidget 1, Hit 0.75, Running 0.875, Standing 4.042, Walking 1.417, Walk2 0.9, Run2 0.69, Sprint 0.63.
- Material variants: `wwf_a`, `wwf_b`, `wwf_c`.
- Attachments: none.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_wwf_opus before --world mm6 --ids 643,644,645
```
