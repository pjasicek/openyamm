# Lane K1S: Map Studio for ODM v2 and GLB BModels

## State
2026-11-25 13:40: both features done and checked. ODM v2 in Studio and the GLB-to-BModel import are in the shared
tree; oymap_tests 548/548 in build-hesper (`output/hesper_hive/K1S/tests4.log`); parity 33/33 byte-identical against a
baseline from the tree with d2's D-170 hunks and without mine (`parity/compare_s2.log`); build_map_parity 4 of 11 in
both (the 7 stale land_v1 fingerprints, `parity/bmp_*.log`). Waiting on nothing; K8/K9 can use them.

## Scope
1. ODM v2 in Map Studio (K1's "Studio request"): project.yml `terrain: {side: 160}` (default 128), every 128 and
   19..109 constant in Studio core reads the side; rim generator for 23-cell rims; int16 UV and footing clamps;
   web editor bounds and heightmap import/export.
2. `kind: model` with `from: {glb: ...}` (H-44).

## Done
- Parity harness: `output/hesper_hive/K1S/parity/projects.sh <oymap> <out> [snapshot]` builds 33 projects (15 Xeen
  x/d briefs, 6 map_studio rebuilds, the examples, dd01/xd10/p1) from one snapshot of their sources;
  `compare.sh <a> <b>` compares every file (odm, scene, lua, walk, build.json). Baseline binary from the tree with
  d2's hunks and without mine: `output/hesper_hive/K1S/baseline/oymap` (my own changes are
  `output/hesper_hive/K1S/mine_step1.patch`; a later baseline = tree copy with that patch reversed).
- ODM v2 (step 1): `core/OutdoorGrid.{h,cpp}` (side, walked square, scope), project.yml `terrain: {side}`; every
  128/19..109 in the lowering, ground, rim, places, ways in, falls, things, buildings, sketch checks, sketch picture,
  map readers (view, walk pack, preview, export, audit, texture audit, interactive, terrain query) reads the map's
  side; build writes `map.terrainSide` (ODM v2 by the engine's writer), build.json `terrain_side`/`outdoor_bounds`
  (only when not 128); texel wrap by 4096 for faces past int16; bridge footing clamp to the map frame; rim crest
  default and limit scaled; web editor (cells.ts live side, PlanView, Viewport, outdoortools, sketch, walk status).
  Parity 33/33 identical (`parity/compare` of base_s1 vs step2_s1), build_map_parity 4 of 11 before and after (the 7
  stale land_v1 fingerprints), oymap_tests 541/541 (`output/hesper_hive/K1S/tests2.log`), web tsc clean, vitest
  3 failures that are not mine (schema lint allow list, keys test, corpus).
- Example `openyamm-studio/examples/odm_v2_vale` (160): `output/hesper_hive/K1S/vale/` (sketch.png, iso.png); in the
  game (build-hesper/game/openyamm, root `vale_root`, materials at 2560 px): `vale/vale_sheet.jpg` (town, the tower
  past the classic frame with the east ridge, the north edge, the corner overview).
- GLB import (step 2): `core/OutdoorGlb.{h,cpp}` (cgltf: meshes, materials, UV 0, +Y up or z, scale, turn/move; joins
  coplanar same-material triangles with one affine picture into convex faces of up to 20 corners; refuses slivers,
  tiny, concave, over-budget faces with the face named), OutdoorThings `raiseGlb` (`from: {glb}`, path beside the
  project or in the world folder, `textures` per material with `invisible`/`untouchable`/liquid, texels from the
  game's picture size, `at` puts the foot on the land, one BModel per mesh, `click`/`hint` by mesh); schema words.
  Fixture `openyamm-studio/tests/fixtures/glb/box_arch.glb` from `make_box_arch.py` (Blender 5.3, default export):
  the gate joins into 33 faces (quads, pentagons, a hexagon), the box into 5 quads. Example `openyamm-studio/examples/glb_gate`. Tests `tests/GlbModelTests.cpp` (3 cases,
  run first in the private runner).
- README: "A Blender model" bullet and "A larger map: ODM v2" paragraph in Outdoor projects.
- KD's TRIGGER_roomtop bug: two low blocks of one name (every parapet is PARAPET) under a room's step event made two
  nodes `TRIGGER_roomtop_PARAPET`; the indoor compiler renames every node of a repeated name (` [1]`, ` [2]`), so the
  room's own reference went missing. Fix in IndoorLowering.cpp (beside d2's lid hunks, untouched): the second and
  later get `_2`, `_3`. Case `tests/RoomTopTests.cpp` (failed before the fix, passes after, in the private runner
  first). D04 with `source: room:gallery` instead of its floor plate builds (`output/hesper_hive/K1S/roomtop/`).
  Not the cause of GLB's missing `trigger: step` (that is the importer's own limit, by design for now).
- My changes as one patch against the tree: `output/hesper_hive/K1S/mine_all.patch` (reverse it on a copy for a
  baseline, as `base2/` was made).

## Next
- Nothing open in the lane. Possible follow-ups: `oymap compare` for two ODM v2 maps; GLB `trigger: step`; web
  editor import of a GLB structure (the sketch word works through the YAML today).

## Notes and choices (cheapest to undo)
- The side reaches the code through a thread-local scope (`OutdoorGridScope`) opened at each entry point, not through
  every signature (150+ uses): classic by default, so code outside a scope (tests, readers of classic maps) is as
  before.
- Walked square at side s: 23143 x s / 128 (28928 at 160), nodes 24..136. The game takes a map's bounds from a
  map_navigation row (or 23143 for every outdoor_travels map, MapStats.cpp MergedOutdoorBounds): a 160 map with a
  travel row is held at 23143 until the engine or K10 gives it its own bounds (see Requests).
- Texels past int16 move by whole 4096-texel periods (every power-of-two picture repeats in it); the builder does not
  know texture sizes.
- `oymap compare` reads classic maps only (says so for an ODM v2 map); GroundTerrain.cpp's 128 is the open-air BLV
  ground (MM9), not ODM terrain: left.
- GLB: `up: y` default (Blender's default glTF export), `scale` 1 (model in map units); with `at` the foot stands on
  the land.

## Rules learnt
- A new test goes into tests/ only after it passes in the private runner `output/hesper_hive/K1S/pending/build.sh
  <test.cpp>` (links build-hesper's libraries): an unverified GLB test once blocked d2's Xeen release.

## Requests
- K1/K10: game/tables/MapStats.cpp gives every map in outdoor_travels.txt the classic +/-23143 bounds; a 160 map
  needs 28928 (build.json `outdoor_bounds`), by a world map_navigation row or by the engine scaling the merged bounds
  with the map's side.

## Commit note (2026-11-25, from session openyamm-32)

Commit 4a5dcfd26b (Xeen D-170 Studio code) wrote two spots that use the uncommitted ODM v2 API with HEAD's
classic constants so it compiles without ODM v2: `groundRangeUnder` in `core/OutdoorLowering.cpp` and the D-170
doctests in `tests/OutdoorTests.cpp` (`Nodes` / `OutdoorNodeCount` in place of `sideNodes()`, `outdoorNodeCount()`
and a `gridScope` line). The working tree keeps the ODM v2 forms. When ODM v2 is committed, commit those lines in
their ODM v2 form (as the tree has them). Still uncommitted and ours: OutdoorGrid, OutdoorGlb, raiseGlb,
hintEventOf, m_roomTopNames, RoomTopTests, GlbModelTests and the decoration-chest hunks.
