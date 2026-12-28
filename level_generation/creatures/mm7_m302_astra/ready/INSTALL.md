# Install list, mm7_m302 (dwarf with club, monsters 322 to 330, nine looks)

The lead installs. Nothing here is installed yet. All commands from the repository root; `D=level_generation/creatures/mm7_m302_astra`.

1. Back up into `$D/work/before_install/`: `mm7_m302.glb` and `mm7_m302_club.glb` from `assets_source/worlds/mm7/models/` and from `assets_dev/worlds/mm7/models/`, `assets_dev/worlds/mm7/models/actors.yml` and `assets_dev/engine/layers/rise_of_baa/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`
   - `mm7_m302.glb` `393f3854e4b85c2de84ba550f5d3f72a37b3aff57b3670eaac23fb26cc09fc45`
   - `mm7_m302_club.glb` `a697aa5ca8e0b80c4dce3c6b82cd5f39effa15988e0fc60d62df6d7e93bf5abe`
   - `actors_rows.patch` `c96ce1a502cced6975f736d22e80057988b54fd6fa096d39c9f786aafc60329a`

   Triangles: Dwarf 11,952, Dwarf_LOD1 3,353, Dwarf_LOD2 1,381, Dwarf_LOD3 760, Dwarf_Shadow 1,190, Dwarf_LOD1_Shadow 990, Dwarf_LOD2_Shadow 590, Dwarf_LOD3_Shadow 344. Club: Sword 972, LOD1 486, LOD2 242, LOD3 116.
3. `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm7_m302.glb --world mm7`, then the same with `$D/ready/mm7_m302_club.glb`. Both together: the new clips need the new club grip and the new rows.
4. Right after it the rows, nine in each of the two files. `assets_dev` files are hard links: `patch --dry-run -p1 < $D/ready/actors_rows.patch` first (clean on 27 December 2026), then write each patched text as a new file and move it over `actors.yml`.
   If the dry run fails, the rows were changed meanwhile: take the values by hand from `mm7.rows.yml` and `rise_of_baa.rows.yml`: strides 1.0354 (walk) and 1.6052 (run), `attack_melee: Attack` with impact 0.667 s, look limits 30 / 15 degrees; everything else stays.
5. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, standing height (LOD0 1.288 m, LOD1 1.290 m, LOD2 1.288 m, LOD3 1.289 m), one look in the game by day and in a dungeon.
