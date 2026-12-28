# Install list, mm7_m470 (Ghoul, monsters 454 to 456)

INSTALLED 27 December 2026, committed 28 December; backup in `$D/work/before_install/`. All commands from the repository root; `D=level_generation/creatures/mm7_m470_astra`.

1. Back up into `$D/work/before_install/`: `mm7_m470.glb` from `assets_source/worlds/mm7/models/` and from `assets_dev/worlds/mm7/models/` and `assets_dev/worlds/mm7/models/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`
   - `mm7_m470.glb` `b02fd110f0695ff3c0942993e620bcd839c7159e7616556c14c61c3bc2c308ff`
   - `actors_rows.patch` `9efee3197fc65bbdf29cf38a44952dccfc767a7bf5652f867be3bb184c3b7e4e`

   Triangles: Ghoul 11,948, Ghoul_LOD1 3,531, Ghoul_LOD2 1,416, Ghoul_LOD3 724, Ghoul_Shadow 1,166, Ghoul_LOD1_Shadow 974, Ghoul_LOD2_Shadow 588, Ghoul_LOD3_Shadow 349.
3. `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm7_m470.glb --world mm7`
4. Right after it the three rows. `assets_dev` files are hard links: `patch --dry-run -p1 < $D/ready/actors_rows.patch` first, then write the patched text as a new file and move it over `actors.yml`.
   If the dry run fails, the rows were changed meanwhile: take the values by hand: strides 1.55 (walk), 2.21 (run), 3.919 (sprint), look limits 35 / 15 degrees, impact 0.63333 s; everything else stays.
5. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, standing height (200.6 units, LOD3 200.5), one look in the game by day and in a dungeon.
