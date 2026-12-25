# Install list, mm7_m222 (installed 25 Dec 2026)

**User, 25 Dec: may be installed after the reduction; the lead installs.** All commands from the repository root.

1. Back up into `level_generation/creatures/mm7_m222_opus/work/before_install/`: `assets_source/worlds/mm7/models/mm7_m222.glb`, `assets_dev/worlds/mm7/models/mm7_m222.glb`, `assets_dev/worlds/mm7/models/actors.yml`.
2. Check the two exports:
   - `export/mm7_m222.glb` sha256 `236b6e063f8ba16ffd455a5b35b29da3190fb326c355becb65b4bc3cd513d226`
   - `export/mm7_m222_sword_opus.glb` sha256 `2d3fe9999e0e8cc1a9a1e1f6014472a1f73ff59ff40eb352d52213333888848a`

   Triangles of `mm7_m222.glb`: Soldier 11,887, Soldier_LOD1 3,399, Soldier_LOD2 1,349, Soldier_LOD3 789, Soldier_Shadow 1,199, Soldier_LOD1_Shadow 999, Soldier_LOD2_Shadow 600, Soldier_LOD3_Shadow 350.
   Triangles of `mm7_m222_sword_opus.glb`: Sword 712, Sword_LOD1 210, Sword_LOD2 148, Sword_LOD3 94.
   The body has two more clip names for published mods: `Walk2` plays `Walking`, `Jog` plays `Running` (`lods.sh` adds them).
3. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm7_m222_opus/export/mm7_m222_sword_opus.glb --world mm7` (a new file; the old `mm7_m222_sword.glb` stays until nothing names it)
4. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm7_m222_opus/export/mm7_m222.glb --world mm7` (replaces the old model)
5. Right after it, the three rows: `python3 level_generation/creatures/mm7_m222_opus/scripts/bind.py assets_dev/worlds/mm7/models/actors.yml level_generation/creatures/mm7_m222_opus/work/tmp/actors_new.yml`, look at the difference (only `Fighter Chain A`, `B` and `C`, as in `proposed_rows.yml`), copy it to a temporary name beside `actors.yml` and rename it (`assets_dev` files are hard-linked: never write in place). Steps 4 and 5 belong together: the old rows hold the old sword, strides and blow time.
6. `game/outdoor/HeadlessOutdoorDiagnostics.cpp` has no regression case that names this model or its three monster ids; the values for a new one are in `README.md`, "For the lead: regression case".
7. After the install: `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game. `bind.py` works on the old rows only and stops with an error if they were changed meanwhile.

## Installed 25 Dec 2026 by the lead

- Body `236b6e06...`, sword `mm7_m222_sword_opus.glb` `2d3fe999...`, three rows (`Fighter Chain A` to `C`) in `assets_dev/worlds/mm7/models/actors.yml`. Back: `work/before_install/` (the old sword file is still installed too).
- Checked: every cooked texture present, foot-slip and speed gate passed for all tiers in both rulesets, head and sway gate ok, standing height 160.9 (old model 163.8), standing and fighting in the game without load errors (`review/ingame/inst`, `inst_fight`).
- No regression case names her; co-op uses `Fighter Chain A` by its name for women warriors and gets the new body.
