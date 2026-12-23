# MM6 · Death Knight (`mm6_kni`)

Section C. Little to gain. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/C02_mm6_kni.md and do it.`

---

You are the lead for one character: **the MM6 death Knight**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_kni_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Low priority.** The installed model is already good. Before you start modelling, compare it with the masters and write down three things that would clearly get better. If you cannot, tell the user so and stop.

## The character

- **Today:** Already good: full black armour with blue glow.
- **Watch:** Little to win, and the spiky armour is expensive to model. Keep the glow and the plume.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 2 maps (Caves of the Dragon Riders, Warlord's Fortress).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 565 | Death Knight | KnightPlate A | `kni_a` |
| 566 | Doom Knight | KnightPlate B | `kni_b` |
| 567 | Cuisinart | KnightPlate C | `kni_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_kni/native/` (tier recolours in `level_generation/creatures/mm6_kni/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_kni_codex/references_hd/`, `level_generation/creatures/mm6_kni_reduce_claude/references_hd/`.
- HD head views: none found as a separate set. Make them.
- History, newest decisions first: `mm6_kni_animfix_claude/`, `mm6_kni_reduce_claude/`, `mm6_kni_codex/`, `mm6_kni/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_kni.glb`: 8,335 triangles, 58 joints (own bone names), mesh `Body`.
- Scale 106.671451, z offset 0. Strides: walk 1.767 m, run 3.3738 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Attack`.
- Durations in seconds: Attack 1.5, Dead 1, Death 1.067, Fidget 3.2, Hit 0.5, Running 0.8, Standing 3, Walking 0.8, Jog 0.74, Sprint 0.6.
- Material variants: `kni_a`, `kni_b`, `kni_c`.
- Attachments: `mm6_kni_sword.glb` on `Sword`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_kni_opus before --world mm6 --ids 565,566,567
```
