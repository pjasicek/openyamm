# MM6 · Ghost (`mm6_gst`)

Section E. Poor fit. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/E07_mm6_gst.md and do it.`

---

You are the lead for one character: **the MM6 ghost**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_gst_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Poor fit for this route.** Human clips do not fit this body. Keep the installed skeleton layout and clips as the starting point and say in stage 1 what is really gained. If the trial body is not clearly better than the installed one, tell the user and stop before textures.

## The character

- **Today:** Good. Torn shroud, skull and bone hands.
- **Watch:** No legs, see-through ragged cloth. Mostly cloth motion and transparency, little anatomy.
- **Closest finished example:** `level_generation/creatures/mm6_pfem_astra/`.
- **In the game:** can spawn on 3 maps (Corlagon's Estate, Mire of the Damned, Tomb of Ethric the Mad).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 547 | Ghost | BGhost A | `gst_a` |
| 548 | Evil Spirit | BGhost B | `gst_b` |
| 549 | Specter | BGhost C | `gst_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_gst/native/` (tier recolours in `level_generation/creatures/mm6_gst/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_gst_codex/references_hd/`, `level_generation/creatures/mm6_gst_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_gst_codex/references_head/`, `level_generation/creatures/mm6_gst_reduce_claude/references_head/`.
- History, newest decisions first: `mm6_gst_texpass_claude/`, `mm6_gst_reduce_claude/`, `mm6_gst_codex/`, `mm6_gst/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_gst.glb`: 9,625 triangles, 77 joints (own bone names), mesh `Body.001`.
- Scale 75.7268261, z offset 0. Strides: walk 2.05 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Running`, cast `Attack`.
- Durations in seconds: Attack 1.4, Dead 1, Death 1.8, Fidget 3, Hit 0.75, Running 1, Standing 3, Walking 1.4.
- Material variants: `gst_a`, `gst_b`, `gst_c`.
- Attachments: none.
- Regression case: `mm6_ghost_actor_model_tiers_and_hover_clips` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_gst_opus before --world mm6 --ids 547,548,549
```
