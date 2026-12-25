# Install list, mm8_m432 (files final 2026-12-25, not installed yet)

The hold of 2026-12-24 is lifted (user: "you can then install to assets_dev"); the lead installs. All commands from the repository root.

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| body | 11,810 | 3,449 | 1,399 | 799 |
| shadow | 1,200 | 1,000 | 600 | 350 |
| sword | 440 | 114 | 75 | 46 |

Installed names: body `mm8_m432.glb` (replaces the old one), sword `mm8_m432_sword_opus.glb` (a new file). Clips: Attack, Cast, Dead, Death, Fidget, Hit, Running, Sprint, Standing, Walking, Walk2, Jog. `Walk2` plays Walking and `Jog` plays Running, for published mods that bind the old names. Sockets have no second names: `Socket_Sword` and `Socket_Spell` are now `Sword` and `Spell`. None of the mods in this folder or beside it binds this model (searched 2026-12-25).

1. Back up into `level_generation/creatures/mm8_m432_opus/work/before_install/`: `mm8_m432.glb` from both `assets_source/worlds/mm8/models/` and `assets_dev/worlds/mm8/models/` (two folders), and `assets_dev/worlds/mm8/models/actors.yml`.
2. Check the two exports:
   - `export/mm8_m432.glb` sha256 `0e5423af2a314395a49afc489e0ffc8d02edb1882e855ff7b3d6b50300ed02a0`
   - `export/mm8_m432_sword_opus.glb` sha256 `361cd6506766aa6412dce275204c75d285753df9b697e684a3dedb9580fd7e4f`
3. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm8_m432_opus/export/mm8_m432_sword_opus.glb --world mm8` (a new file; the old `mm8_m432_sword.glb` stays installed)
4. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm8_m432_opus/export/mm8_m432.glb --world mm8` (replaces the old model)
5. Right after it, the three rows: `python3 level_generation/creatures/mm8_m432_opus/scripts/bind.py assets_dev/worlds/mm8/models/actors.yml level_generation/creatures/mm8_m432_opus/work/tmp/actors_new.yml`, look at the difference (only `Dark Elf Warrior A`, `B` and `C`, as in `proposed_rows.yml`), copy it to a temporary name beside `actors.yml` and rename it (`assets_dev` files are hard-linked: never write in place). Steps 4 and 5 belong together: the old rows name sockets the new model does not have, and then the game refuses the row.
6. Regression case `mm8_dark_elf_warrior_actor_models_keep_native_roles` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`: old and new values in `README.md`, "For the lead: regression case".
7. After the install: that case, `tools/cook_models.py --verify`, `scripts/gait_rows.py assets_dev/worlds/mm8/models/actors.yml assets_dev/worlds/mm8/models/mm8_m432.glb` (gait gate with the scale of the rows), one look in the game. `bind.py` works on the old rows only and stops with an error if they were changed meanwhile.
8. For the commit, force-add what git ignores: `proposed_rows.yml` and `scripts/face_ids.json`, `scripts/face_targets.json`, `scripts/grip.json`, `scripts/hair_backs.txt`, `scripts/rays.c`, `scripts/shape.json`, `scripts/tune.json`. Leave `work/donors.txt` out.
