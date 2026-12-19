# MM6 · Follower of Baa with turban and staff (`mm6_mep`)

Section B. Good candidates. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/B05_mm6_mep.md and do it.`

---

You are the lead for one character: **the MM6 follower of Baa with turban and staff**. Rebuild this model with Astra (Codex `gpt-6.3-astra`) on the Astra Blender route, the way the MM6 peasant woman and the New Sorpigal guard were made.

This session does this one character and nothing else, with one Codex session.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_mep_astra/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run Astra for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Good identity, thin arms, staff floats beside the hand.
- **Watch:** Turban, long beard, rolled trousers, bare feet in sandals. Staff grip.
- **What the user said before (binding):** You found smeared eyes, nose and mouth on an earlier face of this man. Check the face at 2 m before anything else.
- **Closest finished example:** `level_generation/creatures/mm6_pman_astra/`.
- **In the game:** can spawn on 2 maps (Castle Ironfist, Misty Islands).

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 613 | Follower of Baa | PeasantM3 A | `mep_a` |
| 614 | Mystic of Baa | PeasantM3 B | `mep_b` |
| 615 | Fanatic of Baa | PeasantM3 C | `mep_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_mep/native/` (tier recolours in `level_generation/creatures/mm6_mep/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_mep_codex/references_hd/`, `level_generation/creatures/mm6_mep_texpass_claude/references_hd/`.
- HD head views: `level_generation/creatures/mm6_mep_codex/references_head/`, `level_generation/creatures/mm6_mep_reduce_claude/references_head/`.
- History, newest decisions first: `mm6_mep_texpass_claude/`, `mm6_mep_reduce_claude/`, `mm6_mep_codex/`, `mm6_mep/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_mep.glb`: 6,236 triangles, 62 joints (own bone names), mesh `Mep`.
- Scale 103.127492, z offset 0. Strides: walk 1.374 m, run 2.205 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Cast`.
- Durations in seconds: Attack 1.433, Cast 1.433, Dead 1, Death 1.817, Fidget 4, Hit 0.5, Running 0.6, Standing 2, Walking 0.8, Walk2 0.9, Jog 0.72, Sprint 0.6.
- Material variants: `mep_a`, `mep_b`, `mep_c`.
- Attachments: `mm6_mep_staff.glb` on `Staff`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_mep_astra before --world mm6 --ids 613,614,615
```
