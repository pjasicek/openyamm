# Lane HR: Hesper into assets_dev, cooked and release-ready

Brief: `lanes/HR_brief.md` (2026-11-27, session openyamm-b4). Records DECISIONS H-104 (reverses H-1 and H-67's "not in
the release", MAP2_PLAN's "Hesper stays out of shipped releases").

## State

Done 2026-11-28 ~01:30 (report below). Steps 0-9 complete after every fix lane (IL, ST, TP, SP, GI, BT, TY, SD, MK).

## Release-prep report (2026-11-28)

### In assets_dev now

- `assets_dev/worlds/hesper` (2.1 GB): the world package, written by `build.py` from this project (world/, art/,
  maps/, sounds); 214 model GLBs + 39 ground items, each with its source in `assets_source/worlds/hesper` (none
  without); 37 collision shells are package data from `world/models/collision`. Its own liquids file
  `liquids/liquids.yml`. `output/hesper_hive/root` links every entry to assets_dev.
- Engine rows (opt-in, Hesper's alone): `icon_packages.txt` (`worlds/hesper x2`), `terrain_materials/library.yml`
  (8 rows) + 6 layer folders, `data_tables/texture_frame_data.txt` (20 rows after the stock rows),
  `rulesets/maw/worlds/hesper/{balance,item_bases}.yml`, `hesper` in MAW's `ruleset.yml worlds:`.
- Sources added to `assets_source` (submodule): `worlds/hesper/textures_x4` (60 x4 masters under runtime names, for
  the bake audit and the colour cook check), `engine/terrain_materials/hh_*` (4 derived layer sources).
- `assets_cooked/android/worlds/hesper` (420 MB): 1,343 model, 138 ground-item, 60 x2 face and 6 sky textures, plus
  the 12 Hesper terrain layers in `assets_cooked/android/engine/terrain_materials`.

### Cooks

Desktop: Hesper models from assets_source (217 then GI's), 168 stale cooked textures removed, terrain layers
byte-identical to the art deliveries. Android: every world's model cook (Hesper's 1,351 + Xeen's 24 missing), Hesper
surface x2 60, sky 6, terrain 12, BT's 2 new x2 faces at the end. Final verifies, 0 problems each: models 3,198 /
12,035 textures per profile; surface 5,150 + 5,150, Xeen 212, Hesper 60 (desktop colour 60/60); Hesper sky 6 + 6;
effects, UI, sky as before. `stale_bakes.py --check` 0 (D03-D14 re-baked by HR; ST, SP, BT re-baked theirs).
`build.py --check` clean. Not a standard check: Hesper's surface material maps come from its own pipeline
(`hh_tex.py` + `hh_faces.py` publish), so `cook_surface_textures.py --world hesper` reports their names as orphans.

### Packs (local, as CI: all worlds, `--report`; deleted after reading)

| Profile | All | Hesper | Largest Hesper pack |
|---|---|---|---|
| desktop | 386 packs, 12,462.9 MiB (incl. 624.4 optional language packs) | 62 packs, 1,717.2 MiB (models 48: 1,366.5; lighting 5: 125.8; music 57.3; textures_x4 54.0; audio 31.1; icons 26.0; surface maps 24.5; world items 12.7; core 11.1) | models.23 82.0 MiB |
| android | 315 packs, 7,296.9 MiB (language audio/videos included locally; CI leaves them out) | 61 packs, 763.8 MiB | lighting.1 66.9 MiB |

Sharing: 1.36 MB (desktop) / 1.05 MB (Android) of Hesper model textures ship from MM6-MM8. No pack over 128 MiB;
every Android profile texture present. Indexes kept: `HR/logs/final_{desktop,android}_index.json`.

### Tests (final binaries: build-hesper game 22:59, unit 23:03, runtime rebuilt 00:21; plain assets_dev)

- Release scenarios 16/16 (timings as before the mount), MM6 new game pass; `implants_hidden_without_hesper` passes
  on the no-planet root (`tests/run_without_hesper.sh`).
- Unit 3,294/3,295: the one failure, "mm6 remaining mmmerge delta overlays port map event fixes", also fails with
  the 17:06 binary: three MM6 `*_mmmerge.lua` files another session changed at 18:18 (not Hesper's). Runtime 130/130.
- MM7/Xeen parity against the pre-Hesper baseline: 24/27 identical, the same 3 Xeen inn shots (grass motion).
- Hesper suite 73/75 (`ES/HR_suite_final`): includes st_stairs, mk_entrance_markers, bt_tyrant_reach, ki_evolution;
  `actor_prop_overlap.py` 0 findings on 16 maps. Failures: `es_shield_no_flinch` (hit rate 0.25 < 0.5 once; passes
  2/2 rerun alone: a flaky threshold); `decoration_collision` step 54 "Ward cage pedestal" on D05 (the party now walks
  through: TY hung the cage by design; the step needs TY's update, deterministic).
- Campaign routes on assets_dev: full 2130/2130, map 2 1376/1376.
- Windowed Kreegfall, Vharakesh, D08, D14: exit 0, 0 "load failed".
- `ki_evolution` 5/5 under gdb, no signal.

## What I found (read 2026-11-27)

- **Mounting.** A world mounts by being present: `assets_dev/worlds/<id>/world.yml` (ContentManifest, GameDataLoader,
  MapAssetLoader enumerate `worlds/`). No campaign or base list names Xeen; Hesper's world.yml already has no
  `new_game_continents` contribution and a `start` used only by `--world hesper`. So step 1 is the copy itself plus
  the doc edits in world.yml's header ("never assets_dev").
- **Private-engine additions** (build.py `ensure_links`), none of which the engine reads from a world:
  | Addition | Target in assets_dev | Risk found |
  |---|---|---|
  | `icon_packages.txt` + `worlds/hesper x2` | one line after `worlds/xeen x2` | none |
  | `terrain_materials/library.yml` + 8 rows (2 over stock layers) and 6 cooked layer folders | rows merged with the file's own writer (it is machine-written, sorted); layers into `engine/terrain_materials/<id>/` | `terrain_materials.py cook` (cook_android.sh) reads `assets_source/engine/terrain_materials/<row id>/`: the 4 derived hh_* sources live in `art/terrain/work/src`, and the 2 stock-layer rows have no folder of their own, so the shared Android cook would crash. Fix: put the derived sources in `assets_source/engine/terrain_materials/hh_*` (hh_terrain.py writes there) and make `cook` skip/dedupe rows whose layer paths name another row's folder (small shared-tool change, listed) |
  | `liquids/liquids.yml` + `liquids_hesper.yml` (`worlds: [hesper]`) | now `worlds/hesper/liquids/liquids.yml`, read by the engine as a world contribution (decision 1) | (a) Xeen's 13 outdoor bakes record `engine/liquids/liquids.yml`: they go stale (see Decide). (b) `cook_surface_textures.py liquid_face_matcher` ignores `worlds`; checked: the only new face names are `hh_bile`, `hh_ichor`, `hh_lavafl`, `hh_tar` (`lavatyl` is already a stock liquid), so no other world's cook changes |
  | `data_tables/texture_frame_data.txt` + 20 rows | appended after the last stock row (row indices kept), marked | none known; shared table, listed |
  | MAW `rulesets/maw/worlds/hesper/{balance,item_bases}.yml` | the same paths in `assets_dev/engine/rulesets/maw/` (as mm9, xeen), written by build.py | MAW's `ruleset.yml worlds:` lacks `hesper`, and `GameplayUiRuntime` offers the Web of Worlds only for planets whose world the ruleset supports: under MAW no Web button today. Add `hesper` (shared file; see Decide) |
- **Models.** 214 GLBs in the root, 214 sources in `assets_source/worlds/hesper/models` (plus 16 `.cook.yml`
  sidecars) and 3 ground items: every GLB has a source by name. `models/collision/*.gltf` (37) and the binding YAMLs
  are package files from `world/models/` (written by `hh_kit_claude/scripts/collision.py`), not installed models:
  listed as derived data, not copied back.
- **Cooks the root holds:** models 1,503 textures (BC desktop), world items 8, surface x4 58 BC7 + 116 surface
  material maps, x2 PNGs 58 (Xeen-style, cook ships instead of PNGs on Android), world sky 6 BC7 (hh_sky.py), terrain
  layers 6 (engine). Android has nothing for Hesper yet. The packager's Android overlay check requires an ASTC/ETC copy
  of every model, terrain, sky (`rendering/sky/**`, worlds too) texture: `cook_sky_textures.py` only knows the engine
  sky, so Hesper's sky needs an Android cook (hh_sky.py `--profile android`, or a `--world` option in
  cook_sky_textures.py).
- **Bakes:** Hesper's 17 bakes depend on stock engine files (decoration_data, terrain_tile_data, decorations.yml,
  sprite_frame_data_common.yml) and the private liquids.yml.
- **l10n:** `tools/l10n.py` enumerates `assets_dev/worlds/*`, so `hesper.pot` appears by itself; `collect_languages`
  ships only `mm<N>.po` as world catalogs gated by world (a `text/hesper.po` ships always: harmless, as Xeen's).
- **Packaging:** packs.yml `worlds:` and a `hesper:` entry (models ~1.7 GB: about 27 buckets; maps 323 MB, mostly
  lighting) and the workflow's sparse checkout (`/assets_dev/worlds/hesper/`, Android `assets_cooked/android/worlds/
  hesper/`) are shared files. Disk: 106 GB free (97 %): a local desktop pack is ~11 GB, Android ~6.5 GB; one at a time,
  deleted after reading sizes.

## Plan (after "go"; order set so the model and texture cooks can wait for a possible reduction lane)

0. **Baselines on plain assets_dev before Hesper mounts:** release scenarios, MM7/Xeen parity tours (KI's,
   `ES/parity.sh` as BEFORE), an MM6 new game and an MM6 map load, startup and map-load times, `stale_bakes.py
   --check`, every `cook_*.py --verify` (so later failures are attributable).
1. **World liquids (decision 1), engine:** `MapAssetLoader` (the loader at "engine/liquids/liquids.yml", line ~887)
   also reads the active world's `worlds/<id>/liquids/liquids.yml` when present and puts its entries before the
   engine's, each limited to that world (an entry naming another world is refused); no file, no change. A doctest in
   the liquid tests. The bake's reader (`tools/lighting/bake_assets.py` ~line 90) reads the same file and records it as
   a dependency only when it exists, so MM6-MM9 and Xeen bakes keep their recorded sources (no Xeen bake goes stale).
   Documented in `devdocs/WORLD_DECORATION_CONTRIBUTIONS.md`'s sibling section or the liquids file header. Build
   `build-hesper` (`heavy.sh 24`, `locks/build.lock`, copy-and-rename binary install as lane ES did). Hesper's 12
   bakes that recorded the private liquids.yml are re-baked in step 6.
2. **Shared tool fixes:** terrain cook sources (`assets_source/engine/terrain_materials/hh_*`) and dedupe of rows over
   another row's layers; a sky `--world` cook for Android; each with its test.
3. **Engine entries and build.py retarget** (`flock output/hesper_hive/world_install.lock` + `locks/package.lock`;
   every write temp file + rename): icon policy line, terrain library rows + layer folders, frame rows after the
   stock rows, MAW Hesper files + `hesper` in `ruleset.yml worlds:` (decision 2); liquids go to
   `worlds/hesper/liquids/liquids.yml` (package file). build.py: `WORLD = assets_dev/worlds/hesper`,
   `engine_contributions()` replaces `ensure_links`; the root's `engine` and `worlds/hesper` become links to assets_dev.
4. **Mount:** one line to the orchestrator, "mounting Hesper on assets_dev now" (no wait). Package synced into a new
   folder, maps and bakes copied from the root (new inodes), models cooked from assets_source as they stand
   (`cook_models.py --profile desktop --only 'worlds/hesper/*'`, `heavy.sh 16`), rename into place; `build.py --check`
   clean; one oymap rebuild (d01) through the new target.
5. **Texts:** `l10n.py extract` and `check` (hesper.pot, engine.pot lines such as "Cut from the {monster}:
   {implant}." and the Lantern lines).
6. **Gated on the reduction lane (if the user says yes):** after its installs, the model and texture cooks: desktop
   model re-cook of `worlds/hesper/*` (incremental), surface x4 verify/re-cook, terrain, sky; Android models, surface
   x2, terrain, sky; every `--verify` of `cook_android.sh` plus Hesper's new lines. Non-Hesper staleness reported, not
   cooked. Then Hesper's re-bakes and `stale_bakes.py --check` = 0. Steps 0-5 never wait for this.
7. **Packaging:** packs.yml `hesper` entry and `worlds:`, the workflow's sparse lists, packaging tests, `--world hesper`
   packs of both profiles with `--report`, then one full desktop and one full Android pack as CI does, one at a time,
   deleted after reading the sizes (decision 4).
8. **Checks on plain assets_dev** (check sub-agent, `build-hesper`): release scenarios, unit/runtime tests, parity vs
   step 0, the Hesper suite and both campaign routes, windowed loads of Kreegfall, Vharakesh, D08, D14 (0 load
   failures), MM6-MM8 new game + MM6 map load + timings vs step 0, scenarios from the packed content.
9. **Docs and report:** README, HANDOFF, MAP2_PLAN, world.yml header, H-104; the report and the commit split.

## Decisions (orchestrator, 2026-11-27)

1. Liquids: the engine reads a world's own liquids file (minimal, opt-in, unit test, documented). No Xeen re-bake.
2. MAW: add `hesper` to `ruleset.yml worlds:`.
3. Before the mount: one line "mounting Hesper on assets_dev now" to the orchestrator, no wait.
4. Local packs one at a time, sizes read, then deleted.
5. Pending: a possible triangle-reduction lane on the heavy Hesper monsters; its installs land before step 6.

Still the user's call at commit: `assets_dev/worlds/hesper` (~2.3 GB, plain git like Xeen) and its Android cook.

## Proposed commit split (for the user; grouped as the v3.5 commits 2c90a9df4d..e563f64d40)

1. **Engine code** (one commit per feature, as v3.5): HR's "World liquids: a world's own liquids file applies to
   that world alone" (`game/tables/LiquidTable.*`, `game/maps/MapAssetLoader.cpp`, `game/indoor/IndoorBakeSceneExport.cpp`,
   doctest in `tests/GameplayRuleRegressionTests.cpp`) and "Tests: a mounted planet in assets_dev"
   (`tests/WorldMissileTests.cpp`, `tests/GameplayUiRuntimeTests.cpp`); then the fix lanes' own (IL, TY, TP, MK, ES ...).
2. **Map Studio**: `openyamm-studio/core/Project.*` `readLiquidTable`, used by `IndoorBuild.cpp`, `Service.cpp`,
   `OutdoorBuildings.cpp` (those three also hold another session's uncommitted studio work: split by hunk).
3. **Tools and packaging**: `tools/liquid_files.py` (new), `tools/lighting/bake_assets.py`, `bake_indoor.py`,
   `bake_outdoor.py`, `test_bake_assets.py`, `tools/terrain_materials.py`, `tools/cook_surface_textures.py`,
   `tools/cook_android.sh`, `tools/packaging/packs.yml`, `.github/workflows/packages.yml`.
4. **Engine data for Hesper**: `assets_dev/engine/icon_packages.txt`, `terrain_materials/library.yml` + the six
   layer folders, `data_tables/texture_frame_data.txt`, `rulesets/maw/ruleset.yml` + `rulesets/maw/worlds/hesper/`,
   `ui/gameplay/town_portal.yml` (ES, TP).
5. **The Hesper world package**: `assets_dev/worlds/hesper/` (2.1 GB, plain git like Xeen; leave out
   `.package_files`, which the packager skips anyway).
6. **Android cooks**: `assets_cooked/android/worlds/hesper/`, the six Hesper layers in
   `assets_cooked/android/engine/terrain_materials/`, Xeen's 24 model textures in `assets_cooked/android/worlds/xeen/`.
7. **Languages**: `assets_dev/languages/templates/hesper.pot` (new, 765 texts) and `engine.pot` (xeen.pot carries
   another session's Xeen text: its own commit).
8. **assets_source** (submodule, its own commit, then the pointer): `worlds/hesper/textures_x4/` (60 masters),
   `engine/terrain_materials/hh_*` (4), the fix lanes' model sources.
9. **Hesper project and guides**: `level_generation/projects/hesper_hive/` (run `level_generation/update_gitignore.py`
   first: 0 files tracked today), `devdocs/hesper/` (untracked), `devdocs/WORLD_DECORATION_CONTRIBUTIONS.md`,
   `tests/scenarios/implants_hidden_without_hesper.yml`.

## Open

- `decoration_collision` step 54 (D05 ward cage pedestal) needs TY's update after the hung cage.
- `es_shield_no_flinch`'s hit-rate window fails about 1 run in 3 (0.25 < 0.5): widen the sample or the window.
- The MM6 mmmerge unit test (three `*_mmmerge.lua` changed by another session at 18:18).
- Today's oymap changes door and bridge geometry on rebuild (MAP2_PLAN final state; ST.md for the outdoor maps).
- Stale size text: `packaging/RELEASE.md` and the release text in packages.yml (about 10.5 GB / 6.1 GB) now read
  about 12.4 GB desktop (11,838.5 MiB base without the optional language packs, counted as 3.0's 10,018 MiB was) and
  about 7 GB Android (CI's checkout leaves out the language audio and videos this local run packed).

## Log

- 2026-11-27: read the brief, build.py, packaging, cook tools, MAW layout, l10n, bake dependencies; wrote this plan.
- 2026-11-27: orchestrator decisions 1-4 recorded; plan reordered so the cooks wait for a possible reduction lane.
- 2026-11-27 ~17:00 step 0 baselines (pre-HR binary copy `HR/bin/openyamm.before`, plain assets_dev): release
  scenarios 16/16 + MM6 new game (smoke_new_game_letter) + implants_hidden_without_hesper pass (`HR/release/before/`);
  parity 24/27 identical (3 Xeen inn drift; `HR/captures/parity_before/`); unit 3284/3284, runtime 129/129;
  `stale_bakes.py --check` 0; cook verifies all 0 except `cook_models.py --verify` 24 problems, all Xeen Android model
  textures missing (another session's, not Hesper's; `HR/logs/before_verify.log`).
- Step 1 code: `LiquidTable::appendWorldLiquids` + `loadMountedLiquidTable` (game/tables/LiquidTable.*), used by
  MapAssetLoader and IndoorBakeSceneExport; studio `readLiquidTable` (openyamm-studio/core/Project.*) used by
  IndoorBuild, Service, OutdoorBuildings; tools `tools/liquid_files.py` used by cook_surface_textures (matcher),
  terrain_materials (edges/weights, the world's own file only), lighting/bake_assets (records the file that gave each
  liquid colour, so Xeen's bakes keep `engine/liquids/liquids.yml`). Doctest "a world's own liquids file applies to that
  world alone ..." in tests/GameplayRuleRegressionTests.cpp. Build `HR/build.sh` (build-hesper + studio build-hesper).
- Step 2 code: `terrain_materials.py cook` skips rows over another row's layers; the four derived Hesper layer sources
  copied to `assets_source/engine/terrain_materials/hh_*` (hh_terrain.py `DERIVED` now points there); `hh_sky.py cook
  --profile android` and `verify`; cook_android.sh gains Hesper's surface x2 and sky lines.
- Old binaries (`build/` of 11-26, `build-xeen/` of 11-27 10:49) start MM6 with Hesper mounted (root): OK.
- 17:06 build-hesper (game, unit, runtime) and the studio's build-hesper (oymap, oymap_tests) built with step 1;
  oymap_tests 565/565; the liquids doctests pass.
- 17:07 **mounted** (`HR/mount.sh`, both locks; orchestrator told first): MAW `worlds:` + hesper; the six Hesper-owned
  terrain layers copied from `art/terrain/work/cooked` (the step-6 cook re-cooks them); the root's real
  `worlds/hesper` copied to `assets_dev/worlds/hesper` (new inodes, 2.3 GB) and moved to `HR/root_hesper_before`
  (rollback, compare); build.py wrote the engine rows (icon line, 8 library rows, 20 frame rows after the stock rows,
  MAW's two Hesper files) and turned root/engine and root/worlds/hesper into links. Fault found and fixed at once:
  build_world.py checked models against `output/hesper_hive/root` (moved away for a moment), dropped 15 bindings from
  actors.yml, and the sync copied that; build_world.py now checks `assets_dev`, a second build.py restored
  actors.yml (equal to the pre-mount file), `build.py --check` clean.
- Hesper's x4 face masters copied into `assets_source/worlds/hesper/textures_x4` under their runtime names (58,
  78 MB; maps/bake.py `prepare_sources` does it now and bakes `assets_dev` by default): stale bakes 17 -> 12, the 12
  indoor D03-D14 bakes stale only by `engine/liquids/liquids.yml` (they recorded the private copy): re-bake in step 6.
- Texts: `l10n.py extract`: new `templates/hesper.pot` (756 texts, incl. "Cut from the {monster}: {implant}." and the
  Lantern lines); engine.pot changes are reference lines; xeen.pot re-extracted with another session's Xeen text.
  `check`: 11 problems, all font coverage of language-name and combat-number fonts (as before); 7 Hesper Lua lines in
  D05, D08, D11, D13 join a count into a sentence (`" .. n .. " of 4)"`), like 198 other worlds' (open item).
- Packaging config: packs.yml `worlds:` + `hesper` and its package entry (models 28 buckets, maps + 4 lighting);
  the workflow's sparse lists + `/assets_dev/worlds/hesper/` and the Android exclusion of world sky BC7.
  Packaging tests pass (test_package_runtime_assets, test_runtime_packs 11, test_cook_model_scope, publisher 9),
  test_bake_assets 3 (new world-liquids case).
- Interim checks with Hesper mounted (binary hr1): release 16/16 + MM6 new game pass, timings as step 0 (map
  lifecycles 3.3/3.3/3.8 s vs 3.2/3.4/3.8); parity against step 0: 24/27 identical, the same 3 Xeen inn shots (grass
  motion). `implants_hidden_without_hesper` fails by design now (Hesper is mounted). Unit: 2 tests assumed no world
  add-on in assets_dev (WorldMissileTests: MM's missile count; the old hesper_stage mounted beside it) and runtime: 1
  (town portal page count without the Web page); the three tests now account for a mounted planet and pass.
  Windowed loads Kreegfall, Vharakesh, D08: exit 0, 0 "load failed".

- 17:2x-17:5x interim (cont.): Hesper suite on assets_dev (hr1): 71/71 pass (`ES/HR_suite_mounted/summary.txt`);
  campaign route full 2128/2128 pass on assets_dev (with RT's cure; `V-Q/campaign/full.1795796445.log`); windowed
  D14 load exit 0, 0 "load failed" (all four now).
- Joined Lua sentences fixed at their generators: D05 (`wings.py`), D08, D11, D13 (`gen.py`) now pass whole
  sentences through `tr("... ({count} of 4)", {count = n})`; `gen.py` + `oymap fmt` reproduce the old project files
  exactly before the edit (checked), the diff after is only those lines. `l10n.py check`: 0 Hesper lines; templates
  re-extracted. **Map Studio drift found:** `build.py --maps d05 d08 d11 d13` with today's studio binary rebuilt the
  geometry too (doors gain 4 vertices, face ids renumbered, D08's BLV 2.12 -> 2.03 MB), unrelated to the text change.
  Not taken: the four maps' `.blv`, `.scene.yml`, `.studio.yml` were restored from the pre-mount snapshot (copy and
  rename, under the map locks); only the four maps' Lua (the `tr` lines, nothing else) is new. Any later rebuild of a
  Hesper BLV brings that door change: for the orchestrator.
- 18:0x the four rebuilt-Lua maps' playtests (D05, D08, D11, D13 + D13 exit) pass on assets_dev; the counter reads
  "... cables flicker. (1 of 4)". Campaign route map 2 1376/1376 pass on assets_dev (`V-Q/campaign/map2.1795798184.log`).
- Waiting for lane MR before step 6 (`HR/step6_cooks.sh`, `HR/step6_bakes.sh` ready; the cooks remove the 160 cooked
  Hesper model textures no model references, found by `cook_models.py --verify` after the mount).
- 18:10 orchestrator: `implants_hidden_without_hesper.yml` keeps its purpose on a root without a planet. Done the
  cheap way: `tests/run_without_hesper.sh [binary] [scenarios]` builds `output/hesper_hive/no_planet_root` (symbolic
  links to assets_dev's engine, campaigns, languages and every world but hesper; assets_dev untouched) and runs the
  scenarios there; the scenario's header names the runner. Passes (hr1). MAP2_PLAN's final state has the door-drift
  line; no BLV rebuilds.
- 18:2x trial desktop pack (engine, MM6-MM8, Hesper; before the final cooks, with the 160 unreferenced textures):
  first try refused `hesper.models.15` at 170.5 MiB with 28 buckets; packs.yml now has models 48 buckets, maps 2 +
  lighting 5 (Vharakesh's bake alone is 98 MB). Second try passes: Hesper 62 packs, 1,916.5 MiB (models 48 packs, the
  largest 95.5 MiB; core 11.1 MiB; 0.8 MB of model textures shared with MM6-MM8). Scratch deleted.
- 18:4x orchestrator: step 6 also cooks Xeen's 24 missing Android model textures (`xeen_m484.glb` 13,
  `xeen_deco_statue_mermaid.glb` 11; both unchanged for 16 h, no Xeen lock held, no cook running at 18:4x).
  `step6_cooks.sh` runs cook_android.sh's cook lines without its cmake line (the full, incremental Android model cook),
  after re-checking those two models' times and the Xeen locks; if busy it cooks Hesper alone and lists them.
- 18:57 MR done; step 6 started (`HR/logs/step6_cooks.log`, `step6_bakes.log`). Desktop: Hesper model cook (217
  models, 27 textures cooked for MR's installs), terrain layers re-cooked byte-identical to the copies, 168
  unreferenced Hesper model textures removed. Android model cook of every world (Xeen's two models included) running,
  about 16 textures a minute beside the bakes.
- 19:4x orchestrator: lanes IL (implant drops; engine + Lua, new binary) and ST (stairs on Kreegfall/Vharakesh; map
  rebuilds and outdoor re-bakes) started. Step 6 finishes as planned; the final packs and checks wait for both
  installs. Note for ST: today's oymap changes BLV door geometry (MAP2_PLAN final state); check whether an ODM
  rebuild brings similar drift.
- 20:xx orchestrator: in the final checks run ki_evolution 5 times alone; a crash is a release blocker (keep core/backtrace and log, no rerun-until-pass).
- 20:47 re-bakes D03-D14 done (12 x OUTPUT, `HR/logs/step6_bakes.log`); `stale_bakes.py --check`: 0.
- 20:48 Android model cook of every world: 3,162 models, 1,378 textures cooked (Hesper's and Xeen's 24; Xeen's two
  models were unchanged for 16 h and no Xeen lock was held), 105 min beside the bakes. Then Android surface (stock,
  Xeen, Hesper 58), Hesper sky 6, terrain (12 Hesper layers), effects, UI, sky: all current.
- 20:52 verifies, all 0 problems: models 3,162 / 11,905 textures per profile; surface desktop 5,150 + materials,
  Android 5,150, Xeen 212, Hesper 58; Hesper sky 6 + 6; effects 15 + 15; UI 283 + 336; sky 32 + 32.
  `build.py --check`: only lane IL's in-progress `hesper_common.lua` (not installed yet; IL's, not HR's).
- 21:0x orchestrator: IL installed 21:05; ST installs about 21:35; lane TP (Town Portal tabs, Web of Worlds title)
  rebuilds build/ and build-hesper. Steps 7-9 wait for "IL, ST and TP installed".
- Orchestrator: lane SP (monsters stuck inside props on Kreegfall, maybe other maps; may rebuild and re-bake maps).
  Steps 7-9 wait for "IL, ST, TP and SP installed".
- Orchestrator: lane GI (ground-item 3D models for every Hesper item; cooks and verifies its own models for both
  profiles). Steps 7-9 wait for "IL, ST, TP, SP and GI installed"; the packs then also need Hesper's world_items
  domain re-checked (packs.yml has 1 bucket for it, sized for 3 models).
- Orchestrator: lane BT (MM6 Hive-style wall buttons instead of levers and switches, clearer locked-gate texts; map
  rebuilds and re-bakes). Steps 7-9 wait for "IL, ST, TP, SP, GI and BT installed"; BT's new texts mean a fresh
  `l10n.py extract` and `check` before the report.
- Orchestrator: lane TY (the Ossuary Tyrant's Ward shield never drops; may change Hesper data, Lua or the engine).
  Steps 7-9 now wait for "all fix lanes installed".
- Orchestrator: lane SD (a new energy attack sound for the corrupted drone) joins the fix lanes.
- Orchestrator: lane MK (dungeon entrance markers on the minimap and map; engine UI, maybe a save version) joins the
  fix lanes. A save version bump means the final checks also load an older save (the finished MM6 save the suite uses).
- 2026-11-28 00:1x-01:3x steps 7-9 after "all fix lanes installed": runtime tests rebuilt (three sources newer),
  game and unit binaries current; BT's 2 x2 faces cooked for Android; l10n extract (hesper.pot 765) + check (11, all
  font coverage, 0 Hesper); verifies 0, stale 0, build.py --check clean; world_items 15 MB (1 bucket enough);
  packs, tests and report as above.

