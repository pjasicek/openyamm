# MM6 · Mage with staff (`mm6_pmn2`)

Section A. Do first. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/A02_mm6_pmn2.md and do it.`

---

You are the lead for one character: **the MM6 mage with staff**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_pmn2_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Stubby and cartoonish beside the new guard: short legs, big head, flat boots.
- **Watch:** Bare muscular arms, red shoulder mantle, belt pouches, beard. The staff must sit in the hand; a regression case checks the spell glow at the staff head, so keep the staff node and its tip. No full HD body set exists yet: make all masters.
- **Closest finished example:** `level_generation/creatures/mm6_pman_astra/`.
- **In the game:** can spawn on 2 maps (Free Haven, New Sorpigal); 5 placed by hand on 1 map.
- **Also used in:** XEEN (3 rows in `assets_dev/worlds/xeen/models/actors*.yml`). Update those rows with the install and check one of them in the game.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 610 | Apprentice Mage | PeasantM2 A | `pmn2_a` |
| 611 | Journeyman Mage | PeasantM2 B | `pmn2_b` |
| 612 | Mage | PeasantM2 C | `pmn2_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_pmn2/native/` (tier recolours in `level_generation/creatures/mm6_pmn2/native_variants/`).
- HD body masters: no complete set found. Make all five.
- HD head views: `level_generation/creatures/mm6_pmn2_claude/references_head/`.
- History, newest decisions first: `mm6_pmn2_reduce_claude/`, `mm6_pmn2_claude/`, `mm6_pmn2/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_pmn2.glb`: 5,721 triangles, 83 joints (Mixamo names), mesh `Mage.001`.
- Scale 105.8, z offset 0. Strides: walk 1.364 m, run 1.87 m.
- Clips by role: standing `Standing`, walking `Walking`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Standing`, run `Jog`, cast `Cast`.
- Durations in seconds: Attack 1.208, Cast 1.208, Dead 0.042, Death 1.417, Hit 0.75, Running 0.667, Standing 2, Walking 1.042, Jog 0.74.
- Material variants: `pmn2_a`, `pmn2_b`, `pmn2_c`, `pmn2_d`.
- Attachments: `mm6_pmn2_staff.glb` on `Staff`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: `mm6_pmn2_actor_models_bind_free_haven_mages`, `mm6_pmn2_actor_spell_charge_glows_at_staff_head` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_pmn2_astra before --world mm6 --ids 610,611,612
```
