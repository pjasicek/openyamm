# Install list, mm7_m270 (lich with staff, monsters 289 to 291: Lich, Power Lich, Lich King)

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

The lead installs. NOT INSTALLED: nothing here is in `assets_source` or `assets_dev`. All commands from the repository root; `D=level_generation/creatures/mm7_m270_opus`.

1. Back up into `$D/work/before_install/`: `mm7_m270.glb` from `assets_source/worlds/mm7/models/` and `assets_dev/worlds/mm7/models/`, and `assets_dev/worlds/mm7/models/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`

   Triangles: body 11,932 / LOD1 3,397 / LOD2 1,348 / LOD3 699; shadows 1,167 / 881 / 504 / 335; staff 759 / 388 / 204 / 108.
3. `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm7_m270.glb --world mm7`, then the same with `$D/ready/mm7_m270_staff_opus.glb`.
   The old `mm7_m270_staff.glb` can stay; only the three rows below use it, afterwards none does.
4. Right after it the rows; body, staff and rows belong together (the new body has no clip `Walk2`). `assets_dev` files are hard links: first
   `patch --dry-run -p1 < $D/ready/actors_rows.patch` (clean on 28 December 2026), then write the patched text as a new file and move it over `actors.yml`.
   By hand, if the dry run fails, in the three rows Lich, Power Lich, Lich King: `walking: Walking`, strides 1.23 / 1.55, `staff_head` offset `[0, 0.546, 0]`, impact 0.633 for `attack_melee`, `attack_ranged`, `cast`, the last two also `release: staff_head`, attachment
   `worlds/mm7/models/mm7_m270_staff_opus.glb`. Scale, yaw, look and skins stay.
5. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game by day and in a dungeon.
6. Tests and other files that hold old values (searched 28 December 2026 in `tests/`, `game/`, `core/`, `tools/`, `docs/`, `assets_dev/`): no unit test and no scenario names this model or its strides, impact or staff offset.
   The old values 1.7572, 2.2601, 0.906 and 0.575 stand only in the three rows of `actors.yml`. After the install run `openyamm_unit_tests --test-case='*odel*'` all the same (binding and model checks read the real files).
7. New in the materials: the head has three materials (`LichHead`, `LichHead_B`, `LichHead_C`, one per tier) with a region mask of their own (the wall of the hood takes the colour of the tier's mail). `merge_head_material.py` leaves the file unchanged (the eyes are a primitive of their own).
8. Changed after the first delivery (28 December 2026, 12:30): 78 faces inside the head (block behind the teeth, bar in the nose, wall of the hood) have UVs and paint of their own (`scripts/throat_uv.py`), so the head has 2,889 vertices instead of 2,947; the bar in the nose stands 12 mm further back. Triangles, clips, skeleton, staff, rows and the shapes of all far levels are the same as before. If the earlier file is already installed, only `mm7_m270.glb` has to be installed again.
