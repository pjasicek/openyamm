# MM6 · Dwarf (`mm6_dwa1`)

Section B. Good candidates. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/B09_mm6_dwa1.md and do it.`

---

You are the lead for one character: **the MM6 dwarf**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_dwa1_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

## The character

- **Today:** Good already; hands and beard are simple.
- **Watch:** Dwarf proportions, not a shrunken man: take them from the masters. Beard as a separate shell that moves with the head and does not sink into the chest. Axe grip.
- **Closest finished example:** `level_generation/creatures/mm6_pman_astra/`.
- **In the game:** can spawn on 2 maps (Snergle's Caverns, Snergle's Iron Mines); 1 placed by hand on 1 map.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 520 | Dwarf | BDwarf A | `dwa1_a` |
| 521 | Dwarf Warrior | BDwarf B | `dwa1_b` |
| 522 | Dwarf Lord | BDwarf C | `dwa1_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_dwa1/native/` (tier recolours in `level_generation/creatures/mm6_dwa1/native_variants/`).
- HD body masters to gate and reuse: `level_generation/creatures/mm6_dwa1_codex/references_hd/`.
- HD head views: none found as a separate set. Make them.
- History, newest decisions first: `mm6_dwa1_reduce_claude/`, `mm6_dwa1_codex/`, `mm6_dwa1/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_dwa1.glb`: 8,785 triangles, 57 joints (own bone names), mesh `Body`.
- Scale 101.657985, z offset 0. Strides: walk 1.0824 m, run 2.1061 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Run2`, sprint `Sprint`, cast `Attack`.
- Durations in seconds: Attack 1.5, Dead 1, Death 1.067, Fidget 2.833, Hit 0.5, Running 0.8, Standing 3, Walking 0.8, Walk2 0.76, Run2 0.64, Sprint 0.53.
- Material variants: `dwa1_a`, `dwa1_b`, `dwa1_c`.
- Attachments: `mm6_dwa1_axe.glb` on `Axe`. Keep them unless you find them poor; then rebuild them in the same frame.
- Regression case: none names this model directly; `mm6_mm7_mm8_actor_models_build_every_binding` covers the binding.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_dwa1_opus before --world mm6 --ids 520,521,522
```
