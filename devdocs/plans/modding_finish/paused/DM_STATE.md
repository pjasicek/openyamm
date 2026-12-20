# DM Walkable decorations outdoors: paused state (2026-12-20)

The tree is consistent: game, `openyamm_unit_tests` and Map Studio (`oymap`, `oymap_tests`) build with every DM change.
Nothing of DM is half edited, and no process of DM is running. Everything is uncommitted on main.

## Done

Runtime (outdoor maps only):
- `game/outdoor/OutdoorDecorationMeshCollision.{h,cpp}` (new, in `core/CMakeLists.txt`). It reads the cooked
  `asset.extras.openyamm_collision` polygons from a GLB (header and JSON only) and enforces the caps: 512 per model,
  8192 per map, 3 to 32 corners, and it refuses degenerate polygons. It places them as `OutdoorFaceGeometryData`
  under the synthetic model index `0x60000 + entity`, always `Invisible` (so picking and event faces skip them),
  split into floors, walls and ceilings by `OutdoorWalkableNormalZ`. `applyHiddenDecorationMeshFaces` toggles
  `Untouchable` for decorations that are hidden.
- `game/maps/DecorationGroundPlacement.{h,cpp}` (new, in core). It holds the binding's ground placement
  (`decorationGroundPlacementOf`), `decorationPlacementRandom`, `decorationHeightJitter`, and
  `decorationGroundMatrix` (double) / `decorationGroundPlacement` (float). The renderer (`DecorationModelSet`), the
  game's mesh placement, the Studio audit and Studio's `collision: model` builder
  (`openyamm-studio/core/OutdoorDecorationCollision.{h,cpp}`) now all use them. This is the orchestrator's "share
  Studio's placement" request. The extraction is not shared: it runs at different stages. Cooking extracts the
  `collision_*` nodes (`tools/cook_model_collision.py`), while Studio reads the drawn triangles or LOD/proxy
  triangles when it builds a map.
- `DecorationModelManifest` handles `collision: model|mesh` (`decorationModelCollisionOf`, `DecorationMeshCollisionBinding`).
  `DecorationModelSet` reads it too.
- `MapAssetLoader` (`placeOutdoorDecorationMeshes`, `buildOutdoorDecorationCollisionSet`): when a decoration places
  a mesh, its cylinder is skipped. The load log says when a mesh is refused ("... it keeps its cylinder"). The
  function returns early when no binding opts in.
- The faces are appended after the BModel faces in `OutdoorMovementController` (party and actors) and in
  `OutdoorWorldRuntime::m_outdoorFaces` (projectiles, LOS, path maps). When a decoration's hidden state changes, the
  faces follow it and the path maps are invalidated.
- `OutdoorPathfindingBuilder`: on BModelWorld maps (cooked navigation) the decoration mesh faces are appended to the
  cooked facets. This is the orchestrator's cooked-navigation request.
- `GameDataLoader::checkContentModDecorationModels` (game preflight) and `openyamm-studio/core/Mods.cpp` (`oymap mod
  check`) refuse unknown `collision` values, meshes that are indoor, `mount: wall` or `swing`, a missing or
  uncooked mesh, broken caps and degenerate polygons, plus the per-map sum over additions.
- Studio audit (`Audit.{h,cpp}`, `cli/Commands.cpp`): `finish.*` treats a mesh decoration by its placed walls, not
  its cylinder.
- Tools: `tools/cook_model_collision.py` (new) and `tools/cook_models.py`, which extracts at plan time and checks with
  `--verify`. Changing the cook script's hash forced one full re-plan of all models.

Tests:
- `tests/DecorationMeshCollisionTests.cpp` (new, registered in `tests/CMakeLists.txt`), 7 cases: transform, matching
  the renderer's placement, the walkable split, extras and caps, the binding opt-in, the party blocked / on the deck /
  passing a hidden decoration, and cooked navigation (decoration faces join it and stop blocking once hidden).
  `./build/tests/openyamm_unit_tests --test-case='*decoration collision mesh*,*decoration ground placement*,*decoration model binding*,*party movement meets a decoration*'`
  gives 7/7 passed, 138 assertions.
- `--test-case='*content mod*,*named mod*,*Named mod*'` gives 102/102 passed.
- `--test-case='*ecoration*,*outdoor*,*Outdoor*,*path*,*Path*'` gives 340/340 passed.
- Fixture `tests/scenarios/mods/fixtures/content_walkable/` (mod `fc_walkable`, decorations `fc_walkable_gatehouse`
  and `fc_walkable_bridge` on 7out02, models cooked with `install_model.py --mod`; the Blender script is
  `source/build_models.py`).
- Scenario `tests/scenarios/mods/content_walkable.yml` now **passes** (exit 0, 59 steps). It covers the arch (pass),
  the tower (blocked), the bridge deck (z +100), save/reload, hiding through `evt.SetSprite(570,0)` (the party
  passes, also after save/reload) and showing it again, arrows (6 from behind the tower: none hit; 6 from the open
  side: they hit), and a goblin pathing round the gatehouse. Cylinder suppression is shown by the arch pass: the
  row's 500-radius cylinder would block it.
- All 18 `tests/scenarios/mods/*.yml` pass (each run via `tools/heavy.sh 6`).
- `oymap mod check` on the fixture reports clean. A broken copy is refused: the `mount: wall` case and the uncooked
  GLB with a leftover `collision_gatehouse` node.
- `oymap_tests` (full): 601/602. The one failure is `ModReleaseTests.cpp:105` (the example mod's zip/install
  comparison). It is package V's `examples/mods/bloodmoon_isle`, which was changing during the run; it is not DM.
- Tour shots (HUD off, vsync, isolated, viewed at full size): `output/dm_walkable/01-on-bridge.png`,
  `02-bridge-side.png`, `03-gatehouse.png`.
- Docs: `devdocs/modding/TEXTURES_AND_PROPS.md` "Walkable decorations (collision meshes)", the Decorations bullet in
  `devdocs/NAMED_MODS.md`, and the modding README, whose "Not yet" bullet is removed and which links to
  TEXTURES_AND_PROPS.

## Remains

Measured and written up on 2026-12-20 (the numbers are in FINISH_PLAN.md's "DM done" note and the "As built (DM)"
paragraph of `devdocs/plans/MODDING_IMPLEMENTATION.md`). Only one thing is left, and it is the user's:

1. Frame rate with the mod against without it, `--visible` and vsync off on a quiet machine (7out02, the party at
   the fixture's gatehouse, `--mods tests/scenarios/mods/fixtures/content_walkable`). The headless-minimized runs
   showed no change in per-update cost, and their frame time is vsync-bound.

Size: the orchestrator's additions (shared placement, cooked navigation, hide/save coverage) added about half a day.
DM is about 2.5 agent-days in total, within the plan's 2-3.

## Must know

- The geometry-only `movement_segment` replay (`actor_ai: false`) does not refresh which decorations are hidden.
  That also holds for cylinders, and it predates DM. Hide checks run with `actor_ai: true`.
- Harmondale's dimensional-travel overlay adds 2 entities, so the mod's gatehouse is entity/cog 570 (the bridge is 571).
- The default scenario party (2042 HP) dodges arrows, so the scenario uses a lone level-1 knight.
- Not DM, for its owner: mod additions write a decoration entity's facing with `contentModYawUnits` (2048 units) in
  `MapAssetLoader.cpp` `appendContentModAdditions` (outdoor and indoor), but decorations read facing in degrees.
  The fixture uses facing 0.
- The build failure seen once in `tests/ContentModCookTests.cpp` (another package) is gone now.
