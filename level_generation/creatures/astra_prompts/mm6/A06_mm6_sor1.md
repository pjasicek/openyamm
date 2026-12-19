# MM6 · Sorcerer with staff (`mm6_sor1`)

Section A. Do first. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/A06_mm6_sor1.md and do it.`

---

You are the lead for one character: **the MM6 sorcerer with staff**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_sor1_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Decent already, but common: soft face, flat robe front, stiff sleeves.
- **Watch:** Long open robe with a gold-trimmed front band, high collar, beard. Robe needs chains so the knees do not cut through it. Staff grip.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 4 maps (Castle Alamos, Gharik's Forge, Silver Helm Stronghold, Superior Temple of Baa); 12 placed by hand on 3 maps.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 631 | Sorcerer | Sorcerer A | `sor1_a` |
| 632 | Magician | Sorcerer B | `sor1_b` |
| 633 | Warlock | Sorcerer C | `sor1_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_sor1/native/` (tier recolours in `level_generation/creatures/mm6_sor1/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_sor1_codex/references_hd/`.
- HD head views: `level_generation/creatures/mm6_sor1_codex/references_head/`.
- History, newest decisions first: `mm6_sor1_followup2_claude/`, `mm6_sor1_codex/`, `mm6_sor1_animfix_claude/`, `mm6_sor1/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_sor1.glb`: 7,753 triangles, 124 joints (own bone names), mesh `Sorcerer`.
- Scale 106.121, z offset 0. Strides: walk 1.426 m, run 2.0 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, cast `Cast`.
- Durations in seconds: Attack 2.5, Cast 2.05, Dead 1, Death 1.3, Fidget 2.4, Hit 0.75, Standing 2, Walking 0.8, Jog 0.56.
- Material variants: `sor1_a`, `sor1_b`, `sor1_c`.
- Attachments: `mm6_sor1_staff.glb` on `B_Staff`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_sor1_astra before --world mm6 --ids 631,632,633
```
