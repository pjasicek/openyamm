# Install list, mm7_m430 (wight with dagger, monsters 421 to 423, three looks)

INSTALLED 27 December 2026, committed 28 December; backup in `$D/work/before_install/`. All commands from the repository root; `D=level_generation/creatures/mm7_m430_astra`.

1. Back up into `$D/work/before_install/`: `mm7_m430.glb` from `assets_source/worlds/mm7/models/` and from `assets_dev/worlds/mm7/models/`, and `assets_dev/worlds/mm7/models/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`
   - `mm7_m430.glb` `e8576cff282fd08feaea46267fd983000b1d04574b0d5fc3b53be0402cce8f97`
   - `mm7_m430_dagger_astra.glb` `e7009ae16e689cf0947c70e190593af903f7aaa8dabc37f435938027a55a74ff`
   - `actors_rows.patch` `c326053105c571353066d5dbcc4e9ef74271636ec9e9d707600510f58c54bee2`

   Triangles: Wight 11,993, LOD1 3,924, LOD2 1,571, LOD3 888; shadows 1,204 / 954 / 590 / 323. Dagger 354 / 176 / 88 / 42.
3. `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm7_m430.glb --world mm7`, then the same with `$D/ready/mm7_m430_dagger_astra.glb` (a new file name). Both together with the rows: the new clips need the new dagger grip and the new hit time.
4. Right after it the rows: `patch --dry-run -p1 < $D/ready/actors_rows.patch` first (clean on 27 December 2026). `assets_dev` files are hard links: write the patched text as a new file and move it over `actors.yml`, never patch in place.
   If the dry run fails, set by hand in the rows Wight A, B and C: `impact: 0.600` for `attack_melee` and `attack_ranged`, attachment `worlds/mm7/models/mm7_m430_dagger_astra.glb` at node `Dagger`. Everything else stays (strides 1.82 / 2.399 / 3.795, look limits 45 / 25, skins m430_a to c).
5. **Do not remove the old `mm7_m430_dagger.glb`:** the three wraiths of the Rise of Baa layer (`engine/models/rob_wraith.glb`, `assets_dev/engine/layers/rise_of_baa/actors.yml`) are a model of their own and still hold it. They keep the old look.
6. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, standing height (LOD0 1.769 m, LOD1 1.767 m, LOD2 1.771 m, LOD3 1.758 m), one look in the game by day and in a dungeon.
