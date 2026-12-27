# Install list, mm8_m456 (installed 25 Dec 2026)

User, 25 Dec: may be installed after the reduction; the lead installs. All commands from the repository root.

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| body | 10,073 | 3,699 | 1,380 | 799 |
| shadow | 1,200 | 1,000 | 600 | 349 |
| sword | 624 | 180 | 84 | 62 |

Clips of the body: Attack, Dead, Death, Fidget, Hit, Running, Sprint, Standing, Walking, Jog. `Jog` is a second name of `Running`, for published mods that bind the old name.

1. Back up into `level_generation/creatures/mm8_m456_opus/work/before_install/`: `mm8_m456.glb` and `mm8_m456_sword.glb` from both `assets_source/worlds/mm8/models/` and `assets_dev/worlds/mm8/models/` (two folders), and `assets_dev/worlds/mm8/models/actors.yml`.
2. Check the two exports:
   - `export/mm8_m456_opus.glb` sha256 `9cbb8dd9f2f2b707bc9a3de413cb4f6869054eb8b18a0d7c28bb91690b2a2469` (new steel, 25 Dec; the first install had `916ed032...`)
   - `export/mm8_m456_sword_opus.glb` sha256 `41238b7b4b8ca620d8761133cac90bc10f96f72fdeb5c191b4c33e0190d6e893`
3. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm8_m456_opus/export/mm8_m456_sword_opus.glb --name mm8_m456_sword.glb --world mm8` (replaces the old sword under its old name)
4. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm8_m456_opus/export/mm8_m456_opus.glb --name mm8_m456.glb --world mm8` (replaces the old model)
5. Right after it, the three rows: `python3 level_generation/creatures/mm8_m456_opus/scripts/bind.py assets_dev/worlds/mm8/models/actors.yml level_generation/creatures/mm8_m456_opus/work/tmp/actors_new.yml`, look at the difference (only `Dragon Hunter A`, `B` and `C`, as in `proposed_rows.yml`), copy it to a temporary name beside `actors.yml` and rename it (`assets_dev` files are hard-linked: never write in place). Steps 4 and 5 belong together: the old rows do load with the new model (it still answers to `Jog`), but their strides, look limits and blow time are those of the old one.
6. Regression case `mm8_dragon_hunter_actor_models_keep_native_roles` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`: new clip lengths and values in `README.md`, "For the lead: regression case". File names, node names and the three LODs stay as the case has them.
7. After the install: that case, `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game. `bind.py` lets rows that are already at scale 111.76 pass and stops with an error on any others that are not the old ones.
8. For the commit, force-add what git ignores: `proposed_rows.yml` and `scripts/shape.json`, `face_targets.json`, `face_ids.json`, `grip.json`, `fist_free.json`, `tune.json`, `rays.c` and `scripts/reduce/first/LOD1.npz`, `LOD2.npz`, `LOD3.npz`. Leave `work/donors.txt` out.

## New steel, 25 Dec 2026: only the body again

- Only images changed: step 4 with body `9cbb8dd9...`, then `tools/cook_models.py --verify` and one look in the game. Steps 3, 5 and 6 fall away (sword, rows, clips and node names are the same).
- Back up the installed body to a new folder first; `work/before_install/` holds the model from before the first install and must not be overwritten.
- Copied by the lead on 25 Dec at 11:54: `assets_source` holds `9cbb8dd9...`. His checks after the install are not recorded here.
- The way back to the old steel: `work/steel4/export_before_steel4.glb` (`916ed032...`), to be kept until the user has accepted.

## First install, 25 Dec 2026, by the lead (old steel)

- Body `916ed032...`, sword `41238b7b...`, three rows in `assets_dev/worlds/mm8/models/actors.yml`. Back: `work/before_install/` (`assets_source`, `assets_dev` with `actors.yml`).
- The regression case found him 205.5 units tall instead of 196.9 (the change of proportions made the body longer, the scale was not adjusted): scale 116.6105 -> **111.76** in `actors.yml`, `proposed_rows.yml`, `bind.py`, `final_gates.sh`.
- Accepted: the smaller scale makes Dragon Hunter C (Standard) wander at 1.54 times the walk's speed, limit 1.5. Stride 1.64 would pass, but then Dragon Hunter A under MAW walks at 2.0 with 10 % foot sliding instead of running. The true stride 1.60 stays.
- Clip lengths in `mm8_dragon_hunter_actor_models_keep_native_roles` changed in the source, checked after the next build. Checked now: `cooked_check.py` 3,407 ok, 0 stale; head and sway gate ok; pictures in the game, standing and fighting: `review/ingame/inst2`, `inst_fight`.
