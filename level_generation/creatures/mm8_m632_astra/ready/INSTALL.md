# Install list, mm8_m632 dark dwarf (not installed)

All commands from the repository root. Nothing here has been installed or committed.

1. Back up into `level_generation/creatures/mm8_m632_astra/work/before_install/`: `mm8_m632.glb` and `mm8_m632_crossbow.glb` from `assets_source/worlds/mm8/models/`, and `assets_dev/worlds/mm8/models/actors.yml`.
2. Check the files: `cd level_generation/creatures/mm8_m632_astra/ready && sha256sum -c sha256.txt`
   - `mm8_m632.glb` `49774924e4fa3f500c4a82e2e448a297324ff19e3df5869138615760de8bb88a`: 12,000 / 3,993 / 1,598 / 900 triangles, shadows 1,189 / 984 / 590 / 343
   - `mm8_m632_crossbow_astra.glb` `454cf423d3e02f428b54ea6b11540071481943d95f652d1c6af9c4ea28da0c98`: 1,120 / 559 / 280 / 134 triangles
   - `actors_rows.patch` `c8bb9de14e4f25d4a17c2f1ea8cb333920722311417857b152197cd6f602eeb0`
3. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm8_m632_astra/ready/mm8_m632_crossbow_astra.glb --world mm8` (a new file; the old `mm8_m632_crossbow.glb` stays until nothing names it)
4. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm8_m632_astra/ready/mm8_m632.glb --world mm8` (replaces the old model)
5. Right after it the three rows `Dark Dwarf A`, `B`, `C`: strides 1.375 / 2.565 / 2.740 and the new crossbow. `assets_dev` files are hard links, so patch a copy and rename it over the old one:
   `cp assets_dev/worlds/mm8/models/actors.yml level_generation/creatures/mm8_m632_astra/work/tmp/actors_new.yml && patch level_generation/creatures/mm8_m632_astra/work/tmp/actors_new.yml level_generation/creatures/mm8_m632_astra/ready/actors_rows.patch`, look at the difference, copy it to a temporary name beside `actors.yml`, rename.
   If another install changed the file meanwhile and the patch does not fit, run `scripts/rows.py` again.
6. Regression case `mm8_dark_dwarf_actor_models_keep_tiers_crossbow_and_native_roles` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`: Attack 1.55 becomes **1.90**, Fidget 1.25 becomes **2.50**. Impact stays 1.05, height at every level within 166 +/- 3.
7. After the install: that case, `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game.

No clip alias is needed: the ten clip names are those of the installed model. Look nodes `B_Neck`, `B_Head`, root `B_Spine`, node `Crossbow`, skins `m632_a` to `m632_c` and scale are unchanged.

Way back: `tools/install_model.py` on the saved source GLBs and the three old rows from the saved `actors.yml`. Do not copy the runtime file back: a game build deletes the old cooked textures.

Remaining flaws: `HANDOFF.md`, "Remaining flaws".
