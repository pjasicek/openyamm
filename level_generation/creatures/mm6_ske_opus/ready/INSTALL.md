# Install list, mm6_ske (skeleton with cutlass, monsters 628 to 630, three looks)

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

The lead installs. NOT INSTALLED: nothing here is in `assets_source` or `assets_dev`. All commands from the repository root; `D=level_generation/creatures/mm6_ske_opus`.

1. Back up into `$D/work/before_install/`: `mm6_ske.glb` from `assets_source/worlds/mm6/models/` and `assets_dev/worlds/mm6/models/`, and `assets_dev/worlds/mm6/models/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`

   Triangles: body 12,000 / LOD1 3,712 / LOD2 1,406 / LOD3 767; shadows 1,240 / 1,050 / 552 / 338; cutlass 1,189 / 589 / 290 / 140.
3. `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm6_ske.glb --world mm6`, then the same with `$D/ready/mm6_ske_sword_opus.glb`.
   The old `mm6_ske_sword.glb` STAYS: three rows of the Xeen world use it (`assets_dev/worlds/xeen/models/actors.yml`). The cutlass is a new file beside it.
4. Right after it the rows; body, cutlass and rows belong together (the new body has no clips `Walk2` and `Jog`). `assets_dev` files are hard links: first
   `patch --dry-run -p1 < $D/ready/actors_rows.patch` (clean on 28 December 2026), then write the patched text as a new file and move it over `actors.yml`.
   By hand, if the dry run fails, in the three rows Skeleton A, B, C: `walking: Walking`, `run: Running`, `sprint: Sprint`, strides 1.52 / 2.75 / 3.45, `attack_melee: {impact: 0.60}`, attachment `worlds/mm6/models/mm6_ske_sword_opus.glb` with `skin: ske_a` / `ske_b` / `ske_c`. Scale, yaw and look stay.
5. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game by day and in a tomb.

Tests with old values: none found. `tests/`, `game/`, `engine/` and `core/` name neither `mm6_ske` nor its strides, triangle counts or clips. `tools/verify_reviewed_creatures.py` lists the
three sprite rows of `mm6_ske` (names only, no numbers). The unit tests that load `worlds/mm6/models/actors.yml` (`ScriptedMapRegressionTests`, `ContentMod*Tests`) read the whole file: run them once after the rows are in.
