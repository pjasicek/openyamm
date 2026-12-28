# Install list, mm8_m628 (skeleton archer, monsters 172 to 174, three looks)

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

The lead installs. NOT INSTALLED: nothing here is in `assets_source` or `assets_dev`. All commands from the repository root; `D=level_generation/creatures/mm8_m628_opus`.

1. Back up into `$D/work/before_install/`: `mm8_m628.glb` from `assets_source/worlds/mm8/models/` and `assets_dev/worlds/mm8/models/`, and `assets_dev/worlds/mm8/models/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`

   Triangles: body with bow 11,964 / LOD1 3,885 / LOD2 1,563 / LOD3 774; shadows 1,158 / 861 / 586 / 349. One file, no attachment: the bow and its arrow are part of the skin.
3. `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm8_m628.glb --world mm8`
4. Right after it the rows; model and rows belong together (the new body has no clips `Walk2` and `WalkFast` and no node `Socket_Arrow`). `assets_dev` files are hard links: first
   `patch --dry-run -p1 < $D/ready/actors_rows.patch` (clean on 28 December 2026), then write the patched text as a new file and move it over `actors.yml`.
   By hand, if the dry run fails, in the three rows with `skin: m628_a`, `m628_b`, `m628_c`: `walking: Walk`, `run: Run`, `stride_length: 1.36` (was 1.2501), `run_stride_length: 2.34` (was 1.8966), both `impact: 0.900` (was 0.903), socket `bow: {node: Bow, offset: [-0.035, -0.030, 0.0835]}` (was `[-0.0001, -0.0154, 0.005]`). Scale, yaw, `upper_body_root: B_Spine` and look (35 / 20) stay.
5. **An engine test holds old names and FAILS with this model until it is changed**: `game/outdoor/HeadlessOutdoorDiagnostics.cpp`, case `mm8_skeleton_archer_actor_models_keep_tiers_and_arrow_release`:
   line 12286: `findNode("Socket_Arrow")` goes (the socket is node `Bow`, checked on the same lines by `BowUpper`, `BowLower`, `Arrow`); line 12291: `findNode("SkeletonArcher")` becomes `findNode("M628")`.
   Tried in a private copy with the files really in place: as it stands FAIL "... animated bow component is missing"; with only these two names satisfied PASS (native heights, one shared model, three LODs, all eight roles, arrow release). It runs alone with `OPENYAMM_REGRESSION_FILTER=skeleton_archer ./build/game/openyamm --headless-run-regression-suite actors` (this suite ignores `--extra-mount`, so it tells nothing before the install).
   Pass already with the new files: `actor_models_build_every_binding` (both), `tests/scenarios/mm8/skeleton_archers_keep_range.yml`, `tests/scenarios/mm8/necromancers_guild_skeleton_archers.yml`. No other test, tool or table in the repository names this model, its clips, strides, impact or socket.
6. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, the two scenarios of step 5, one look in the game by day and in a tomb.
