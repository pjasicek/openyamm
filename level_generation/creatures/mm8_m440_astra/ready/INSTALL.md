# Install list, mm8_m440 (ogre with spiked club, Ogre Warrior A, B, C: monsters 31 to 33)

INSTALLED 27 December 2026, committed 28 December; backup in `$D/work/before_install/`. All commands from the repository root; `D=level_generation/creatures/mm8_m440_astra`.

1. Back up into `$D/work/before_install/`: `mm8_m440.glb` and `mm8_m440_club.glb` from `assets_source/worlds/mm8/models/` and from `assets_dev/worlds/mm8/models/`, and `assets_dev/worlds/mm8/models/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`
   - `mm8_m440.glb` `c1a5b63378bcfd49bf8b72a326fa58177a98066b4d197f65d119a6ba3eba8515`
   - `mm8_m440_club_astra.glb` `6d67f46ed925aacdd141fda98a2d74fba522dbeaaa0579d5679f5fcc04162a5a`
   - `actors_rows.patch` `8b675f4f7870b8499d556ca94f349cb81b01110983940c81e11d9dbadebdcbc7`

   Triangles: M440 11,986, M440_LOD1 3,399, M440_LOD2 1,421, M440_LOD3 808, M440_Shadow 1,050, M440_LOD1_Shadow 879, M440_LOD2_Shadow 510, M440_LOD3_Shadow 299. Club: Club 1,612, Club_LOD1 400, Club_LOD2 180, Club_LOD3 100, Club_Shadow 150, Club_LOD1_Shadow 120, Club_LOD2_Shadow 90, Club_LOD3_Shadow 66.
3. `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm8_m440.glb --world mm8`, then the same with `$D/ready/mm8_m440_club_astra.glb`. The club has a new name; the old `mm8_m440_club.glb` stays in place and is no longer used by the rows. Both together with step 4: the new hand needs the new club.
4. Right after it the rows: three lines in `assets_dev/worlds/mm8/models/actors.yml` (Ogre Warrior A, B, C), only the name of the club changes. `assets_dev` files are hard links: `patch --dry-run -p1 < $D/ready/actors_rows.patch` first (clean on 27 December 2026), then write the patched text as a new file and move it over `actors.yml`.
   Everything else in the rows stays right: strides 1.654336 / 2.7509 / 3.5983, hit at 0.955 s, look limits 25 / 15 degrees, scale.
5. Tests that hold old facts and fail after the install until they are changed (not changed here):
   - `tests/ModelAnimationTests.cpp`, "ModelAnimation mm8 Ogre keeps club motion and recovery in the cooked asset": expects the attack to end 0.5 s after 26/30 s (1.367 s); the new one is 1.6 s long with the hit at 0.955 s. It also loads the old club file.
   - `tests/ScriptedMapRegressionTests.cpp`, the ogre rows (monsters 31 to 33): expects `worlds/mm8/models/mm8_m440_club.glb`.
6. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, standing height (LOD0 1.456 m, LOD1 1.453 m, LOD2 1.450 m, LOD3 1.419 m), one look in the game by day and in a dungeon.
