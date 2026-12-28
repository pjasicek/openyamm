# Install list, rob_wraith (Rise of Baa wraiths A, B, C: monsters 14113 to 14115)

INSTALLED 28 December 2026 (steps 1 to 4). All commands from the repository root; `D=level_generation/creatures/rob_wraith_opus`.

1. Back up into `$D/work/before_install/`: `rob_wraith.glb` from `assets_source/engine/models/` and from `assets_dev/engine/models/`, and `assets_dev/engine/layers/rise_of_baa/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`

   Triangles (A / B / C): near 11,363 / 10,247 / 12,163; LOD1 3,788 / 3,650 / 3,984; LOD2 1,506 / 1,498 / 1,603; LOD3 851 / 841 / 912; shadows, one for all, 1,092 / 866 / 514 / 323.
3. `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/rob_wraith.glb --engine`. The cook settings `assets_source/engine/models/rob_wraith.cook.yml` stay as they are. No new attachment: the dagger `worlds/mm7/models/mm7_m430_dagger_astra.glb` is installed since the wight.
4. Right after it the rows (the new clips need the new dagger and the hit at 0.600 s): `patch --dry-run -p1 < $D/ready/actors_rows.patch` (clean on 28 December 2026). `assets_dev` files are hard links: write the patched text as a new file and move it over `actors.yml`, never patch in place.
   If the dry run fails, set by hand in the rows BaaWraith A, B and C: `impact: 0.600` for `attack_melee` and `attack_ranged`, attachment `mm7_m430_dagger_astra.glb` instead of `mm7_m430_dagger.glb`. Nothing else changes.
5. These three rows were the last known users of the old `mm7_m430_dagger.glb`; search for other users before anybody removes it.
6. After it: `tools/cook_models.py --verify`, one look by day, in a dungeon and at a corpse (`mmerge:rise_of_baa`).
