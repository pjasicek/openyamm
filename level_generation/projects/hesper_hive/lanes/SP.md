# Lane SP: monsters stuck inside props (2026-11-27)

User reports: "Kreegfall1 - some monsters are getting stuck inside the props" (save157, copy
`output/hesper_hive/SP/kreegfall1_user_2122.oysav`); "SP_1" D04 "monsters stuck in the pits" (save160, copy
`sp1_user.oysav`); D04 party "cant move forward" at (-1720.9, 2660.8, -384) facing north.

## Causes

- **Outdoor placement (Map Studio):** `OutdoorBuild.cpp` raised the decorations' collision models (glass spires, horn
  spires, skulls, fire bowls, leviathan ribs) after placing the sketch's actors and spawn points, and only checked
  those against the drawn models. 13 Kreegfall and 17 Vharakesh actors (and 1 spawn point) started in a solid. In the
  user's save Pyre-Gog #12 stood in glass spire `collision:scatter_153` 535 from the party: "pursuing" for 15 s
  without moving, shooting from inside (AI trace in `output/hesper_hive/SP/run/save_trace.log`).
- **Outdoor runtime spawns:** the spawn-point ring (`calculateEncounterSpawnPosition`, also Lua SummonMonsters)
  placed members without any collision test (MM8/OpenEnroth spawn at the point itself); in the save Brood (spawn 22),
  Troopers (spawn 29, leviathan rib) and Hellmaws (spawn 19) stood in props.
- **D04 egg pits:** four 8-gon pits 96 deep with a 32 rim, no way out; hatchlings stayed on the pit floor (20 of 22).
- **D04 Slime Stair:** the tread y 2660-2820 was classified a wall (facet 1): its first three corners lay on one line
  (a corner repeated), and `IndoorSourceGeometryCompiler.cpp faceNormalZ` used only those. D07 had one more.
- Indoor dungeons: 9 placements in decoration solids or cylinders (D04, D05, D08, D09, D12, D14).

## Fixes

- Studio `core/OutdoorBuild.cpp` (`stepAsideFromSolids`): actors and spawn points in a solid (collision model, wall
  cut > 8, decoration cylinder; walkers at the game's radius 40, flyers their own) step aside to the nearest free
  place on rings of 48 (to 1,152, same level +-64, dry land), with a warning; none free is an issue.
  `OutdoorThings` records `flies`.
- `core/compile/IndoorSourceGeometryCompiler.cpp`: face type from Newell's normal over every corner.
- Engine `game/outdoor/OutdoorWorldRuntime.cpp/.h`: `freeEncounterSpawnPosition` / `outdoorBodySpotFree`: a ring
  place whose body would stand in a solid takes the member's next later ring place (up to 16), else the first.
- D04 `gen.py`: each hall pit's rim opens toward the hall's middle and a 3-riser flight leads out (`pit_flight`);
  spawn `run_b` moved. D05 (pyre), D08 (lancer, spawn bay_w), D09 (spawn seep), D12 (hound, spawn egal), D14 (two
  Gloamers, spawn marrow1) moved in `gen.py` to the audit's nearest free place.
- New check `tests/actor_prop_overlap.py` (all built Hesper maps; `--positions` for a save's `actor remaining`
  listing, `--suggest`, `--notes`); run first by `lanes/ES/hesper_suite.sh`. D04 playtest walks the stair and a pit.

## Left as they are

- `hh_cinder` (retired test field, H-45/MAP2_PLAN; orchestrator 22:1x): 7 findings (Spawn Pods 7 and 10 and spawn
  points 13, 14, 45 in collision scatter, an Ashkite and spawn 25 cut by scatter walls). Not rebuilt; the audit
  exempts it with that reason.
- Indoor wall contacts against room walls (and flyers over solids) are listed with `--notes`, not failed: the game
  settles them as the map loads (D05, D08, D12 placements moved there at load; D09's whelps fly out).
- D11's egg clusters inside their spawning cradles are by design (`inside=` in d11/gen.py) and stationary: the audit
  skips stationary monsters.

## Log

- 21:2x-21:4x audit, save probes, Studio fix; Kreegfall/Vharakesh rebuilt on ST's stage (`output/hesper_hive/SP/
  stage_<key>`), audit 0; bakes started.
- 21:5x D04 reports: pits and stair diagnosed; compiler fix; D04/D07 staged; D07 dropped (BT owns it).
- 22:0x D04, D08, D09, D12, D14 staged (`stage_d`, BT's button textures copied in), audit 0, bakes started; D05 waits
  for TY (Ward Heart keys only in objects.yml). oymap_tests 565/565; parity 4/11 identical, the same as the Nov 24
  build (land_v1 fixtures stale). D04 playtest passes on the stage.
- 22:1x-22:3x engine fix built into build-hesper (cmake_build.lock); ring places tested at foot, middle and head and
  against steep faces of any type (a glass spire's facets are type 4/6): 12 Pyre-Gogs summoned on a spire all clear
  (2 of 12 in it before). Unit tests 3,291/3,295: EffectDefinitionLoader count 259, ward links (TY), mm6 mmmerge delta
  overlays and the PathMap steep-stair probe; the PathMap one passed once its lane's PathMap.cpp (22:22) was built
  in (the test builds facets directly and never uses the compiler).
- 22:4x bakes done (Kreegfall 22:12, D04/D08 22:22, D09/D12/D14 22:38, Vharakesh 22:43); seams: outdoor joins as
  ST's (0 FAIL), BLV 0 FAIL (D04's 16 rim-gap ends allowed in d04/seams_allow.yml). Check root
  `output/hesper_hive/SP/check` (assets_dev + the seven staged maps + BT's button textures): audit 0 but D05 (TY).
  Suites: ES/SP_dungeons, ES/SP_check.
- 23:1x suites: SP_dungeons (D04, D08, D09, D12, D14 playtests: pass) and SP_check (whole suite on the check root):
  failures tests_actor_prop_overlap (D05 only), mk_entrance_markers, slice_route, vw_bosses, d03_playtest,
  d05_playtest; the same six fail on assets_dev without SP's maps (ES/SP_baseline). Kreegfall walk/encounter,
  Vharakesh route, st_stairs pass.
- 23:24:42 installed Kreegfall, Vharakesh, D04, D08, D09, D12, D14 with their bakes (`output/hesper_hive/SP/
  install.sh`, world_install.lock); BT's button textures were already in assets_dev (21:52). Audit on assets_dev: 0
  but D05. Campaign routes (full, then map2) started.
- D05 built 23:21 with TY's ward_link, audit 0, seams 0 FAIL, bake running; held for TY's rib-cage check.

- 23:38:54 installed D05 (rebuilt with TY's hung cage and ward_link, baked): audit on assets_dev 0 findings on all 16
  maps (Cinder exempt). d05_playtest's step 42 (the cage blocks the southwest bolt) no longer holds by TY's design:
  TY's to update. SP's campaign route run (started on the pre-TY binary) stopped at the orchestrator's word; TY's
  final checks run both routes.
