# MM6 · Devil (walking) (`mm6_demon`)

Section E. Poor fit. Paste this whole file into a new Claude session, or tell it: `Read level_generation/creatures/astra_prompts/mm6/E03_mm6_demon.md and do it.`

---

You are the lead for one character: **the MM6 devil (walking)**. Rebuild this model with one **Claude subagent** on the hand-modelled Blender route, the way the 14 characters of the December wave were made (`level_generation/creatures/opus_wave/BRIEF.md`). No Astra unless the user asks for it.

One subagent does this one character and nothing else. The lead may run a few characters side by side when the user gave it several.

**First read `level_generation/creatures/astra_prompts/ORCHESTRATOR.md` completely and follow it.** It has the steps, commands, gates and limits. This prompt only adds what is special about this character.

- Project folder: `level_generation/creatures/mm6_demon_opus/` (if it exists, read its `README.md` and continue there).
- You may, without asking again: run one Claude subagent for this model, spend up to 60 Meshy credits on it, and install it over the current model in `assets_source` and `assets_dev` with `tools/install_model.py` after backing the old one up.
- You may not commit or push, or replace any other model.

**Poor fit for this route.** Human clips do not fit this body. Keep the installed skeleton layout and clips as the starting point and say in stage 1 what is really gained. If the trial body is not clearly better than the installed one, tell the user and stop before textures.

## The character

- **Today:** Good, and other work depends on it.
- **Watch:** Project notes say the Kreegan castes of Hesper and the Kreegan campaign reuse this body. Ask the user before replacing it, and check `docs/hesper/README.md` and `docs/kreegan/README.md`.
- **Closest finished example:** `level_generation/creatures/mm6_gua_astra/`.
- **In the game:** can spawn on 5 maps (Devil Outpost, Snergle's Iron Mines, Supreme Temple of Baa, Sweet Water, The Hive); 1 placed by hand on 1 map.

| Id | Monster | Descriptor | Skin |
|---:|---|---|---|
| 502 | Devil Spawn | Demon A | `demon_a` |
| 503 | Devil Worker | Demon B | `demon_b` |
| 504 | Devil Warrior | Demon C | `demon_c` |

## Inputs

- Original sprites: `level_generation/creatures/mm6_dmn/native/`.
- HD body masters to gate and reuse: `level_generation/creatures/mm6_demon_texpass_claude/references_hd/`.
- HD head views: none found as a separate set. Make them.
- History, newest decisions first: `mm6_demon_texpass_claude/`, `mm6_demon_reduce_claude/` (each with a `README.md`, in `level_generation/creatures/`).

## Installed model (2026-12-18): the contract to keep

- Source `assets_source/worlds/mm6/models/mm6_demon.glb`: 9,060 triangles, 85 joints (Mixamo names), mesh `Demon_Revision7_Meshy_UV.019`.
- Scale 104.8623316, z offset 0. Strides: walk 1.466 m, run 2.7038 m.
- Clips by role: standing `Standing`, walking `Walk2`, attack_melee `Attack`, attack_ranged `Attack`, hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`, run `Jog`, sprint `Sprint`, cast `Cast_FireBolt`.
- Durations in seconds: Death 1.562, Walking 1.042, Running 0.667, Standing 0.125, Walk_Native 1.125, Hit 0.75, Fidget 0.625, Attack 0.75, Cast_FireBolt 1, Dead 1, Walk2 0.72, Jog 0.66, Sprint 0.52.
- Material variants: `demon_a`, `demon_b`, `demon_c`.
- Attachments: none.
- Regression case: `mm6_demon_actor_models_keep_simulation_and_death_rules`, `mm6_demon_actor_models_variants_share_asset_and_native_stats`, `mm6_demon_actor_models_sorpigal_crowd`, `mm6_demon_actor_models_indoor_binding`, `mm6_demon_actor_models_hive_placed_actors` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`.

## Captures

```sh
python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_demon_opus before --world mm6 --ids 502,503,504
```
