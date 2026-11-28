# Lane V-O: Vharakesh outdoor build (hh_vharakesh.odm)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md). Builds map 2 as the Studio project `maps/vharakesh/`
(gen.py in the style of maps/kreegfall/gen.py) on the 160 grid from `concept/map2/layout.json`. Work files:
`output/hesper_hive/V-O/`.

## State

2026-11-26 10:3x (V-O2): round 10 installed with its bake (09:58), route 438/438 on the current binary,
look rounds 7-10 done ("V-O2" under "Look pass"), open calls under "Open questions", hand-offs under "Requests (V-O2)".

2026-11-26 01:5x: round 4 installed with its bake (staged cycle r4, 01:39); route 425/425 including the Geyser span
leg; travel from D08's exit passes; with KE's hook fix the dome and curtains are gone after the shield falls (l09-l12
in `output/hesper_hive/V-O/sheet_r4.jpg`, painting | r4 | r3b | r0).

Two slots per lane: game runs go through output/hesper_hive/V-O/vo_heavy.sh (two locks); output/hesper_hive/V-O/cycle.sh
runs build, bake, then route and capture, so the lane never holds more than two heavy jobs.
Cycle: `python3 build.py --maps vharakesh` (gen twice for cask cogs, materials), `python3 maps/bake.py vharakesh`,
`maps/vharakesh/tools/capture.sh <views dir>` + `tools/sheet.py`, `landmarks/tools/clearance.py`,
`tools/gen_playtests.py` + output/hesper_hive/K9/run.sh-style headless run of `maps/vharakesh/route.yml`.
V-L's GLBs are copied by gen.py into output/hesper_hive/V-O/vl_glb (finished files only), so a build never meets a
half-written GLB.

## Landmark contract with lane V-L (names, origins, footprints)

Every landmark is one or more parametric shells in gen.py `structures()` with a `thing:lm_*` id. V-L swaps them the way
K8 did on Kreegfall: gen.py `sketch()` calls V-L's `maps/vharakesh/landmarks/hook.py` `apply(things, base)` (V-L's
own cells and turns in lanes/V-L.md win where they differ from this table). Keep each door's cell, facing, `into` map and title
(gen.DUNGEONS), and the ids the Lua hides/shows (below). Cells are (x east, y south) on the 160 grid; footprints in
cells; "door" is the door cell, the party arrives one cell out along the facing.

| Id (thing:) | Landmark | Origin / footprint | Door, facing, into |
| --- | --- | --- | --- |
| lm_gap_mouth | Gap mouth gate (back to Kreegfall) | NW corner (24.5, 119.5), 2 x 5, across the canyon | east wall, click `Hesper.toKreegfall()` |
| lm_shelf_camp | Shelf relay post (two chimneys, brazier) | NW (37.5, 107.5), 3 x 3 | none |
| lm_ruins_tower_1..5, lm_ruins_hull | Ruins of the Eaten towers and broken hull wall | see gen.py RUIN_TOWERS / RUIN_HULL | none |
| lm_archive_spire | Archive spire (vault door) | base NW (86.5, 118.5) 3 x 3, round tower r 1.3 cells to 5,000 | vault door west; the chest `thing:archive_vault` before it |
| lm_hellforge | Hellforge (rib hall, three chimneys) | NW (34.5, 64.5), 6 x 7 on the forge shelf (2,240) | (40.5, 68) east, hh_d08.blv |
| lm_roost_mouth | Hellwyrm Roost cave mouth | doorway at (44, 32.5) in the Wyrm cliff foot | south, hh_d09.blv |
| lm_rib_causeway | Rib causeway (bridge) | line (112.5, 103) to (128, 103) over the bay | - |
| lm_storm_spire | Storm Spire on its island | NW (129.5, 100.5), 5 x 5 (island r 3.5 at (131.5, 103)) | (129.5, 103) west, hh_d10.blv |
| lm_crown_rim_N (1-16) | Horn spires on the caldera rim crest | ring r 25.5 round (102, 52) | none |
| lm_pass_s_*, lm_pass_w_* | Horn pillars at each pass | either side of the pass axis | none |
| crown_shield_s, crown_shield_w | The shield's curtain across each pass (solid) | across the notch at d 27 | hidden by the `crown` hook |
| crown_dome_N | Shield pylons round the rim (the dome stand-in) | ring r 26.5 | hidden by the `crown` hook |
| lm_hornholt_* | Hornholt halls, towers, gatehouse, treasury walls, iris | crescent round the crater's south half | sealed text; `hornholt_iris` hidden by `raze` |
| hornholt_spire_N / _broken (1-6) | Brood spires and their snapped twins | gen.SPIRES | `spire(n)` hides N, shows N_broken |
| lm_demon_gate | Demon Gate portal and yard walls | portal at (86, 42) | east, hh_d11.blv |
| lm_forsaken_palace | Forsaken Palace on the north-rim ledge (2,560) | NW (114, 29.5), 5 x 5 | (114, 32) west, hh_d12.blv |
| lm_hive_ship | Hive-ship hull in the crater | NW (101, 39), 6 x 12.5 | bow tear (104, 51.5) south, hh_d13.blv |
| lm_brood_shaft | Brood Throne shaft head and lift cage | NW (120, 42), 4 x 4 | (120, 44) west, hh_d14.blv (sealed until Kill the Ship) |

## Done

- `maps/vharakesh/gen.py` (land node by node, water, roads and bridges, districts, points, structures, actors, events),
  `tools/materials.py` (V-T's tile rules + crust and ember seams), `tools/minimap.py`, `tools/tour.py` +
  `tools/capture.sh` (the twelve painting cameras + two overviews), `tools/sheet.py` (painting | captures with
  look_metrics), `tools/gen_playtests.py` (route.yml and the arrival check).
- `build.py` (targeted): key `vharakesh`, gen twice for cask cogs, materials after install. `maps/bake.py`: profile
  `vharakesh` (sun 46 / 22, energies as Kreegfall's), work dir output/hesper_hive/V-O/bake.
- Published (V-W's files, targeted): `Hesper.GAP.vharakesh` = (-23552, -21504, 1408) yaw 0; Web beacon 3 at the same
  point, beacon 4 at (12390, -256, 1725) (cell 104.2, 80.5, in the south pass notch outside the curtain); maps.yml death2.
- Lua: the map's load event sets V-O's positions into V-W's tables (lightning circles and forbidden circles, meteors'
  forbidden, geysers, gate surge, Hornholt total 112 / beacon / fire points), defines `Hesper.VHARAKESH_HOOKS`
  (crown: hide both pass curtains and the shield pylons; spire n: spire to its snapped twin; raze: the treasury iris),
  then `Hesper.applyMap2State()`.

### Layout as built (cells)

- Shelf: terraces (160-unit steps, plates), Hellforge shelf at 2,240 with ramps from the south road, the north road
  and the forge path over the Geyser span; the Wyrm cliffs as two ledges under the Ashen Heights; the Sulphur Scarp a
  crest 900 over the Shelf then the lava; the Glass Teeth with the Gap's canyon at y 119-125 to the map edge.
- Lava: the runoff (forge to the Scarp, through the Ruins), the shelf river (gun ridges' foot to the causeway bay),
  the Burning Sea (east and south, a bay at x 110.5-119.5, y 100-106.5 for the causeway), the ring inside the rim.
- The Crown: rim crest 3,300 at d 23.4-26.8 round (102, 52), lava ring d 21.4-23.4 (level 1,664, broken under the
  palace ledge), floor terraces 1,408 at the crater lip rising 48 a cell, crater bowl to 896; passes: south x 102,
  west y ~50, each a graded notch with a bridge over the ring; palace ledge 2,560 with a ramp; four cannon bastions on
  the east crest; the outer heights east of the rim.
- Bridges: Ruins bridge (65.4, 103.9), Crust causeway (87.4, 95.6), Basalt bridge (61.2, 83.6), Geyser span
  (55.1, 73.1), the two pass bridges, the rib causeway (108, 103)-(126.9, 103).
- Encounters (design table): Gap watch 2 Lancers (group 2); terraces 32; Ruins 30 + the Ruin Warden; Hellforge 26;
  Wyrm 9; coast 26; gun ridges 6 turrets (group 60) + 18 crew; roads 22; cannons 4; Demon Gate yard 16; palace 12;
  crater 28; Vreth + 2; Hornholt 112 hidden in groups 150-171 + 6 brood hearts (141-146) at the spires; 8 Shelf pods
  (rows 10360-10367, groups 21-28) that hatch two of slot 1/2 every 40 s while the party is within 2,500.

- Later (22:xx): V-AU's items: world.yml musicAreas for Vharakesh fixed to the built map (Hornholt's battle 93006
  over cells 80-124 x 46-80 until 120057, the Crown 93005 over the caldera to its rim crest, cells 75-129 x 25-79);
  scene sounds `hh_amb_geyser` (geyser field) and `hh_amb_lavafall` at every lava step and the Scarp's falls; the
  crater shot (H-79) as `crater_shot` in `world/maps/hh_vharakesh.cinematics.yml` (written by gen.py), played once
  by a load event with 120060 set (map var hh_crater_shot), cue `hh_crater_shot`. The storm bed is the world's.
- Kreegfall rebuilt (V-W's `Hesper.gapGate()` on the jaw gate is in the installed Lua; its bake still matches).
- Route (`maps/vharakesh/route.yml`, 411 steps, runs via output/hesper_hive/V-O/run.sh): Kreegfall's jaw gate with
  Break the Gap Fort's bit -> Vharakesh's Gap mouth (120056 set), walk to the D08 door: passed on build 4.

- Round 1 (23:xx, build 6 + bake): sheet `output/hesper_hive/V-O/sheet_r1.jpg` (painting | r1 | r0). Stepped
  shallow lava rivers replaced the black gorges (l02/l03); fewer glass spires (l04). Route: reaches D08 and enters it.
- Round 2 (23:4x, cycle r2): V-L GLBs refreshed; lava falls as Studio waterfalls (the Hellforge's runoff over its
  shelf, two off the Wyrm cliffs, two off the palace ledge, each with a stream on top and a lava pool at the foot);
  flames on V-L's chimneys and bowls; ember-crust rings at the three terrace lightning circles; broader crust and more
  ember seams; bake sun 0.64 / sky 0.16 (from 0.5 / 0.11); l03 and l04 cameras on V-L's framing; beacon 4 per H-90;
  casks follow V-L's vault; Ward III hides `lm_storm_spire_beam` on load.

- **Map/bake mismatch (23:51-, V-O's fault):** a build installed Vharakesh without its bake, so travel into it failed
  ("cooked for different geometry") for V-D1/V-D2's exit steps. From now on `output/hesper_hive/V-O/stage_cycle.sh`
  builds and installs into a hard-linked staged root (output/hesper_hive/V-O/stage_root), bakes there
  (`HESPER_BAKE_ROOT`, opt-in in maps/bake.py), and only then copies the map, its Lua, terrain materials and bake into
  the root together. The fixed install lands with cycle r2 (00:3x); travel status is posted here when it does.
  The map matching the installed 23:27 bake is gone (output/hesper_hive/W/builds/vharakesh was rebuilt at 23:51), so
  nothing could be copied back meanwhile. Check: output/hesper_hive/V-O/travel_d08.yml (D08 -> entrance:d08).
- **2026-11-26 00:2x: travel into Vharakesh works again.** Map and bake installed together at 00:16 (staged cycle
  r2); `travel_d08.yml` (out through D08's horn gate as V-D1's playtest) passes: the party lands at entrance:d08
  (-19456, 6144). V-D1 and V-D2 can rerun their exit steps.

- Round 2 (staged r2, installed 00:16): sheet `output/hesper_hive/V-O/sheet_r2.jpg` (painting | r2 | r1). The forge
  and the Roost now framed as the paintings (V-L's cameras); the dome (props/hh_vharakesh_vo/binding.yml:
  hh_crown_shield_dome scaled to the rim crest, hh_crown_curtain_s/_w) reads over the rim in l02 and l08. The views
  inside the Crown were taken inside the dome (orange wash): from round 3 the tour sets Ward III and the shield's fall
  and reloads before the Crown shots, as the paintings show the Crown after the fall. Route r2: Kreegfall's gate ->
  Gap mouth, arrival, walk to the Hellforge, in through its door (events by id); the way back used a console
  `lua evt.MoveToMap`, which does not move the party (the console's own event runtime): now `goto 9206 x y z yaw`.
- Round 3 (staged r3, running): V-L snapshot refreshed (check_rows "rows ok"), my pass wall shells dropped (V-L's
  crown_wall rows), l01 camera at the arrival, Crown views after the fall, a second tour with
  `video.colored_lights=false` for the pink-face test, the route with `goto` returns and the hook asserts.

- Round 3 (staged r3, installed 00:43 with its bake; travel_d08 passes): sheet `output/hesper_hive/V-O/sheet_r3.jpg`
  (painting | r3 | r2 | r0; the Crown views taken after `qbit set 120071/120054` + `reload map`). Pink-face test
  `output/hesper_hive/V-O/pink_test_r3.jpg`: coloured lights off is pixel-identical, not the braziers' lights; it is
  the dome's orange wash (pre-fall views) over flesh textures. The dome decoration does not hide from Lua (the crown hook
  runs; engine lane KE, the orchestrator's ruling).
- **Route passes: 415/415 steps** (`maps/vharakesh/route.yml` from `tools/gen_playtests.py`; log
  output/hesper_hive/V-O/runs/route.log, 01:1x): Kreegfall's jaw gate with Break the Gap Fort's bit -> Gap mouth
  (beacon 3, 120056), the kind arrival (only the 2 Gap-watch Lancers within 7,500), D08 and D09 in (door events by
  id, the travel dialog) and back (save/load: console goto/MoveToMap do not change maps headless), the Ruins and
  Archive spire, the rib causeway to D10, the south pass shut by the shield, Silence the Guns (group 60), the three
  Wards and Break the Crown (hook:crown asserted), through the opened pass, the muster, Annihilate Hornholt (hook:spire
  x6 and hook:raze asserted, 120026), D13, D11, D12, D14 after Kill the Ship, back through the Gap gate to Kreegfall.
  Round 4 (staged r4, running): level pads at every bridge head and 768-wide decks (the route fell off the Geyser
  span's east head in r3b), the route's planned leg over the span restored.

- Round 4 (staged r4): level pads at all bridge heads, 768-wide decks; the route's planned leg over the Geyser span
  passes; KE's fix (hooks requested at load now run outdoors): after `qbit set 120071/120054` + `reload map` the
  dome and curtains are gone and the eclipse sky is up (l09-l12).

## Look pass (the orchestrator, 2026-11-26)

- Round 5 (staged r5): palette (V-L's `vlm.py` MAP2_PALETTE, re-exported; my shells likewise), hh_vhar_storm warmed
  (hh_sky.py, noted in V-T.md), warm fog, 66 hh_lava_glow lights (props/hh_vharakesh_vo/binding.yml) on the lava's
  banks, at the falls and round the ring, cliff/ash tints x0.78, V-P's props placed (geysers, coil stones, ruin
  pylons/panels/tips, gilt debris, banners, cages, racks, crown spikes, chitin growths, egg clutches), l03/l10
  cameras, the palace switchback (walkway), falls without crags. Sheet `output/hesper_hive/V-O/sheet_r5.jpg`: warm
  at last but flat and too bright (means 50-61 against 39-57); hh_obsgilt's gilt lattice read as a gold grid on big
  walls (l10).
- Round 6 (staged r6, running): chitpan -> hh_obsflr (plain near-black), storm ambient down to [0.78, 0.36, 0.24],
  lava-glow radius 1,800, bake back to 0.5 / 0.11, l03 from (54, 67); texture roles fixed for obelisks (`wall`) and
  the walkway, falls without dirt banks, bridge lengths whole tiles.
### V-O2 (2026-11-26, the new orchestrator's lane V-O2; resume here)

Work files `output/hesper_hive/V-O2/` (`proot` = private hard-linked root for sky/terrain experiments: break a file's
links before writing it; `tools/quick.sh`, `tools/cams.py` + `tools/run_tour.sh` for quick tours, `tools/pairs.py`
painting | new | old per view, `tools/bands.py` sky/ground means, `tools/grid.py`).

- 07:2x: r6 had finished (installed 03:09 with its bake; route 425/425, travel_d08 passes; sheet
  `output/hesper_hive/V-O/sheet_r6.jpg`). Shared root loads Kreegfall and Vharakesh headless (07:26).
- r6 by eye: sky twice the paintings' brightness and brown (top quarter [83, 49, 35] against [63, 22, 31]); cliffs
  tinted by the ground they break through (`cliff_tint` up to [1.4, 3.9, 0.8]: sulphur-yellow and olive steps);
  ash olive; lamp bands dotted lines; Hornholt, palace and shaft in a pink lattice (map 1's lilac hh_chitgir);
  l08 looked into the sky, l10 at barracks 1's wall, l11/l12 at the switchback and lift girders; no chimney fires.
- Round 7 (staged r7): storm sky darker and purple-red (`art/tools/hh_sky.py`; only hh_vhar_storm and its indoor
  twin change: D10's open roof gets darker too), ash ceiling layer 0.30 -> 0.12, storm ash haze dark red-violet
  (`world/rendering/weather/weather.yml`); terrain (`tools/materials.py`): every cliff the glass cliff's tint, ash,
  ash_basalt and rubble shifted violet; new face `hh_chitgdk` (map 2's dark twin of hh_chitgir,
  `art/tools/hh_dark_twin.py`, published by hh_faces.py) swapped in by vlm MAP2_PALETTE and V-O's shells; hh_alwin
  one repeat 512 x 128 (vlm), bands on 128 courses (archive_spire, ruins_core, storm_spire, ruin_fragments; all 44
  GLBs re-exported, 0 partial tiles); the palace stair off hh_obsgilt; `hh_chimney_fire` (V-O binding, the horn
  brazier at 760) on the three forge chimneys; cameras l03, l05, l06, l08, l10, l11, l12 moved (gen.VIEWS comment);
  tours with `render hud off`.
- Found during r7: gen.py's V-L snapshot (`output/hesper_hive/V-O/vl_glb`) is frozen unless the build runs with
  `VO_VL_REFRESH=1`, so r7 still draws the 02:28 GLBs; the re-exported ones (dark girder, 512 x 128 bands) go in r8
  (`VO_VL_REFRESH=1 output/hesper_hive/V-O/stage_cycle.sh r8`).
- Route (`tools/gen_playtests.py`, from r7): music asserts (93004 at the arrival, 93006 in Hornholt before the raze,
  93005 after it with 120057), the dome and both pass curtains `sprite_shown` before Break the Crown and
  `sprite_hidden` after the reload, the Geyser span leg ends with a position assert on its far side.
- Round 7 installed 08:45 with its bake (travel_d08 passes). Sheet `output/hesper_hive/V-O/sheet_r7.jpg` (painting |
  r7 | r6; pairs at 640 in `output/hesper_hive/V-O2/pairs_r7/`). Means now 35-60 against the paintings' 39-61 (r6
  46-70), sky red 1.5-2.9; skies read purple-black with red bellies, the HUD is off. Still wrong: the Ruins and the
  Archive spire are near black (35-38 against 57: their faces look away from the NE sun), the forge has no glow
  (hot 0.5 % against 7 %), l11's camera stood among the stair's ivory piers, l12 cluttered, the GLB changes not in
  (frozen snapshot).
- Round 8 (staged r8, `VO_VL_REFRESH=1`, started 09:0x): the r7 GLBs plus ruins towers veined to the cap, the
  Archive's round vault door (new face `hh_vault`, Codex picture `art/textures/raw/hh_alloy_vault_v1.png`, spec in
  specs.yml, published by hh_faces.py); V-P's remaining props (horn lanterns on the avenue, gatehouse, vault iris and
  ring lane; war carts; split and tall coil stones in every circle; banners at the square and gatehouse; racks and
  kennel cages; torn banners, burst eggs and 10 rubble heaps shown by the raze: `hook:raze` now also shows every
  `_razed` thing without an intact twin); `hh_ruin_glow` (V-O binding: warm light, radius 2,800) at the Ruins' and
  Archive's feet, 4 more lava glows at the forge, chimney fires at 1,100; l11 from (116, 43), l12 from (112.5, 50);
  the palace stair's piers in rough basalt; tiling: gap gate without its parapet (the 16 FAILs), barracks walls 768 /
  512 (whole tiles), the Crown beacon's shaft 1,536.
- r7 route: 436/436 passed (with the new music, shield and span asserts).
- Round 8 installed 09:13 (travel passes). Sheet `output/hesper_hive/V-O/sheet_r8.jpg` (painting | r8 | r7). The
  Ruins and Archive lit (55-57 against 57), towers veined pale, the round vault door in, window bands read as blue
  strips, the pink lattice gone (Hornholt, shaft, palace in dark girder). Still off: l03 from the gorge (forge small,
  38 against 51), l11's palace front in shadow (26 against 43), l04 too tight to show the Wyrm falls.
- Round 9 (staged r9, `VO_VL_REFRESH=1`, 09:3x): the gap gate 9 tiles long so its door falls on the grid (shell_joins
  r8 still had the 16 FAILs: the centred door sat half a tile off a 10-tile wall; the parapet was not the cause),
  the Roost's throat back in hh_molten, warm lights along the palace's front and the ledge's foot, cameras l03
  (48.5, 66) at 2,050 over the gorge, l04 (49, 42.5).
- r8 route: 436/436 passed. Props at fighting distance under the storm and the eclipse (`output/hesper_hive/V-O2/
  g_p7a.jpg`, `g_p7b.jpg`, `g_p8a.jpg`, `g_p8b.jpg`): lanterns glow on the avenue, square and gatehouse; banners,
  racks, cages, coil stones (green bands), ruin pylons (blue), eggs (orange glow) and the brood heart read; the
  geyser vents (5.5 m) vanished in the sulphur, their steam cards a thin wisp, fumaroles fine.
- Tiling close-ups on r8 (`output/hesper_hive/V-O2/g_close8a/b/c.jpg`, V-L's 22 close-ups + 6 of V-O's shells): door
  pictures whole and courses through jambs and lintels on the forge, Roost, spire hatch, Ruins doorway, Archive
  vault, Demon Gate, palace, Hornholt halls, kennel, niche, gate reveal, bridges, beacon, barracks. FAIL: the
  hive-ship's iris door was buried to its top edge (the model stands on the bowl floor at 896, the land at the bow
  door 1,376).
- Round 9 installed 09:31; sheet `output/hesper_hive/V-O/sheet_r9.jpg` (painting | r9 | r8). l11's palace lit and
  read as painted (36 against 43), l04 shows both Wyrm falls and the glowing throat, l03 the forge over its lava.
- Round 10 (staged r10, final): a graded trench from the crater lip down to the ship's bow door (gen.ramps, to 904),
  the eight geyser points on `hh_geyser_vent_large`.
- r9 route FAILED at step 113 (walk_to stuck at cell (76, 112) on the Ruins road): r9's camera moves changed the
  scatter's keep-clear zones, which redistributes every scatter entry, and put `hh_beast_skull_large` on the road at
  (77, 111.9). r10 stopped in its bake (own PIDs) and restarted with `keep_clear_zones()` also covering every
  ROADS segment (1.4 cells), so scatter never lands on a road again. The root holds r9 (playable; the skull can be
  walked round) until r10 installs.
- 09:4x (VD3 via the orchestrator): `hh_vharakesh.cinematics.yml` failed to load ("crater_shot shot 1: 'fov' belongs
  in each of its keys"). gen.py `cinematics()` now writes `fov` per camera key; file rewritten and synced to the root
  by build.py. `tests/vo_crater_shot.yml` (passes on the root): loads, plays once on the first load after 120060
  (8.4 s, no save meanwhile), sets hh_crater_shot, no replay. The route checks `cinematic list` at the arrival.
- Round 10 installed 09:58 with its bake (travel passes; arrival kind: the two Gap-watch Lancers only). Route
  438/438 passed (10:0x, before build-hesper's 10:03 rebuild). Sheet `output/hesper_hive/V-O/sheet_r10.jpg`
  (painting | r10 | r9 | r6), captured on the private root `output/hesper_hive/V-O2/proot10` (the r10 map with the
  09:44 creature GLBs: V-C2's 09:54 weapon GLBs closed every windowed Vharakesh load until 10:02). Means r10 against
  the paintings (r6 in brackets): l01 44/41 (52), l02 44/39 (51), l03 42/51 (46), l04 40/44 (54), l05 55/57 (49),
  l06 58/57 (60), l07 63/61 (70), l08 42/40 (55), l09 49/41 (47), l10 37/39 (29), l11 36/43 (38), l12 50/44 (49).
  shell_joins r10: the gap gate's door joins still report half-tile phase steps (26; shortening the wall did not
  help, so it is Studio's door-piece UV anchoring, judged in the close-up), bridges and the stair's partials are rough
  basalt and bone (no grid to break, judged by eye).
- 10:03-: build-hesper rebuilt by KI2 ahead of its data (implants `effect` column): no root loads until KI2's
  install (the orchestrator tracks it). Waiting to rerun the route on the final binary and the windowed close-ups of
  the ship's door trench and the gap gate.
- 10:1x-10:3x, final (after KI2's implants install): route 438/438 on the current build-hesper (log
  output/hesper_hive/V-O/runs/route.log); windowed Vharakesh load clean (0 "load failed", cinematics loaded);
  close-ups `output/hesper_hive/V-O2/g_close10.jpg`: the ship's iris door whole above the new trench, the gap gate's
  jaw door whole with no visible seam; tools/lighting/stale_bakes.py lists nothing for Vharakesh. V-O2 stops here:
  the remaining gaps to the paintings are landmark geometry (Requests).
- Shell joins: `maps/vharakesh/tools/shell_joins.py` (V-O's parametric BModels in the installed map: phase steps at
  coplanar joins, partial tiles); r5: 6 FAIL on gap_return's roof edge, partials mostly the falls' dirt banks (now off)
  and the obelisks' default texture (role fixed); rerun on r6.

## Next

- (V-O2) See "V-O2" under "Look pass" for the state; the old item: Rounds 7+: judge sheet r6 by eye; l05/l06's blue windows (the warm ambient hides hh_alwin's glow), l07's brightness,
  the green vortex (V-T), V-P's four missing rows once bound, the music assert (KE).

## Open questions (option taken, cheapest to undo)

- (H-85, ruled) The dome is V-L's translucent decoration; the crown hook hides `thing:lm_crown_dome` once V-L builds it
  (V-L waits for V-T's hh_shield texture). Hiding a decoration/model from the map's hook: checked by the route's
  hook asserts (hh_hook_crown_ran) only; the dome itself is not in the map yet, so its hide is unverified.
- Map hooks (V-W, 23:xx): `Hesper.on*`/table overrides in a map's load event never reach the world's Lua (separate
  states). The hooks are now three hidden decorations titled `hook:crown`, `hook:spire`, `hook:raze` (their events
  are what Hesper.callMapHook runs); each counts its runs in map var hh_hook_<name>_ran (the route asserts them). V-O's
  built positions are written straight into V-W's tables in hesper_crown.lua (lightning forbidden circles, geysers,
  gate surge, Hornholt beacon and fires; targeted edits marked V-O).

- **The shield dome (H-71) wants a translucent red dome.** BModel faces draw opaque, and an opaque dome over the
  caldera would hide the Crown from the Shelf (every painting shows the city through it). Taken: a ring of red
  `hh_wardray` pylons on the outer rim slope plus a red curtain wall across each pass (solid, hidden at Break the
  Crown). A real dome needs an engine change (alpha/additive BModel faces), V-L/V-T's call. Sent to the orchestrator.
- Moves from the design: road junction (62, 104) -> (70, 102.5) east of the runoff (both roads crossed it); bridges
  at the true crossings (above); casks: Hornholt's treasury 1.5 cells east (inside its walls), the forge's (36, 70) ->
  (33, 74) off the hall, the causeway's onto the island; F1 (39.5, 112), F4 (108.5, 107.2) beside V-L's camp and
  causeway; brood spire 2 (96, 72) -> (93.5, 70) and 3 (110, 74) -> (109, 71) off the lava ring; the Blooding Ring
  (90, 64) -> (89.5, 66.5); the Crown beacon (102, 74) -> (103.5, 77.5) in the pass outside the ring; the Gap's way
  back is its own gate `thing:gap_return` in the canyon (24.5-26.5, 119.5-124.5), so V-L's `lm_gap_mouth` model can
  stay decorative.
- Hornholt: 13 parametric halls and towers on two crescents stand in until V-L/hornholt's kit (H-80 asks about 24,
  lava gutters with three rib bridges, terraces); the gutters are not carved yet: V-L's city plan decides where.

- **V-O2 (2026-11-26), options taken, cheapest to undo:**
  1. Review cameras moved off the paintings' cells where those framed nothing (gen.VIEWS, comment there): l03 over
     the gorge (48.5, 66) at 2,050, l04 (49, 42.5), l05/l06 V-L's framings, l08 down at the ridges, l10 in the gate's
     yard (86, 46.3), l11 (116, 43), l12 (112.5, 50). Before/after sheets therefore compare different framings from
     r7 on.
  2. Barracks 1 (V-L's slot (85.5, 48)) stands across the Demon Gate's yard: the painting's open yard is blocked from
     the south. Kept; the l10 camera stands inside the yard. Moving barracks 1 is a layout call (deciders).
  3. Map 2's dark girder `hh_chitgdk` (a graded twin of map 1's hh_chitgir, `art/tools/hh_dark_twin.py`) instead of a
     new Codex texture; map 1 keeps hh_chitgir.
  4. The Archive's vault door is a new face `hh_vault` (Codex picture through V-T's pipeline, spec in specs.yml).
  5. Scatter keeps 1.4 cells off every road (gen.keep_clear_zones); the eight geyser points use the 8.5 m vent except
     the three on or beside roads (5.5 m).
  6. The shield dome does not show from l01 (decoration draw distance; view_distance_scale 2.5 made no difference);
     the painting's note already says it draws the dome nearer than the layout. Left as is.

## Requests (V-O2, 2026-11-26, for other lanes; none blocks the map)

- **Landmark geometry (V-L's generators; no V-L lane now):** the Hellforge reads small against l03 (the painting's
  hall fills the frame from its terrace); the Demon Gate's vortex is a square picture in a red block over the jaw door
  (l10 paints a round horn ring with the vortex inside it); long ribs and arches (Roost, causeway, Hornholt) read as
  flat ivory boards; the Gap mouth's crags read as smooth pyramids (l01's jagged glass with lava seams). Coplanar
  faces flagged by oymap: lm_demon_gate (8 pairs + 1 with fleshcm), lm_hive_ship (3), back-to-back pairs in the gate,
  ship and gatehouse.
- **V-T:** D10's open roof takes the darker storm too (hh_vhar_storm_indoor derives from hh_vhar_storm).
- **V-Q:** stale_bakes lists hh_kreegfall and hh_cinder by file date only (build.py rewrites the decoration tables on
  every run; no Kreegfall placement changed); tests/texture_joins.py covers slice 1 only (Vharakesh: shell_joins.py,
  V-L's GLB tile reports, the close-up tours in output/hesper_hive/V-O2/).
- **V-P repaints:** none needed. The geyser vents are small at fighting distance (the 8.5 m vent stands in where it is
  clear of roads); their steam cards read as a thin wisp.

## Requests

- **From V-T (2026-11-25 23:55):** the Crown Shield is not waiting on V-T: V-L made the picture and installed the
  dome and curtain decoration models in the root at 21:45-22:00 (`worlds/hesper/models/hh_crown_shield.glb`,
  `hh_crown_curtain_s.glb`, `hh_crown_curtain_w.glb`; one glTF BLEND material with the texture inside, emissive,
  `openyamm_uv_scroll`). Place them per lanes/V-L.md "The Crown Shield (H-85)" and judge l01/l08/s1. V-T reworked the
  picture (bright nodes, vein shimmer, exact wrap); it reaches the dome when V-L re-exports the three GLBs, with no
  change to names or placement.

- **From V-L/hornholt (H-90, 2026-11-25 23:5x):** the treasury vault moved off the avenue line: `thing:lm_hh_vault`
  and `thing:lm_hh_vault_iris` at cell (98, 61), turn 90 (iris gate facing west onto the avenue's north leg at x 96).
  Court box (walls incl. tusks) 97.4-101.3 x 56.9-65.1; open court inside the walls 98.5-100.5 x 58-64 with the
  strongroom plinth 99-100 x 60-62 in its middle. Casks (7): (99, 58.5), (100, 58.5), (99.5, 59.25), (99.5, 62.75),
  (99, 63.5), (100, 63.5), (100.25, 59.5); chests: (100.25, 62.5), (98.75, 61) (just inside the iris). Also
  `thing:lm_hh_tower_watch_e` moved to (91.5, 54.5) turn 270 (it stood in the new court). The square (98-106 x
  64.5-69.5) and the sight line x 100.5-105.5 north to the lip stay open (nothing placed there). `tools/clearance.py
  --group hornholt`: clear against your roads.
- **V-L (2026-11-25 22:3x):** gen.py now follows your plan: hook called, shells renamed to your ids (lm_palace,
  lm_crown_wall_south/west as invisible collision, my rim spires/pass pillars/ruin towers/treasury dropped for your
  models), `_razed` twins and lm_demon_gate_dead start hidden; hooks: crown hides lm_crown_dome (when built),
  lm_crown_wall_*, my red pylons crown_dome_N; spire n hides lm_hh_spire_n and shows lm_hh_spire_n_razed; raze swaps
  every intact piece with a `_razed` twin and hides lm_hh_vault_iris; d11_cleared swaps the gate vortex, d13_cleared
  hides the ship glow. My four parametric barracks (your BARRACKS) with roofless black twins `thing:hh_barracks_N_razed`.
  Terrain: lava ring d 21.7-23.7 round (102, 52), rim crest 23.7-27, so your pass gates and gatehouse (102, 77.5) /
  (77.5, 50) stand in the notches outside the ring; the pass bridges cross the ring at (102, 74.7) and (79.3, 50.1);
  gutters carved under your three rib bridges (avenue (96, 64.5); radial ones through (97.3, 52.7) and (110.7, 52.7)).
  Arrivals moved out of your door surrounds: d08 (42, 68), d09 (44, 34), d10 (126, 103) on the island (r 5.5),
  d11 (86, 44) (your gate faces south), d12 (112, 32), d13 (104, 56), d14 (114, 44) (your shaft door at (116, 44)).
  Please check: (1) spire 3 (110, 74) stands at the ring's inner bank; (2) the hive-ship's outline (97-111 x 37-56) is
  wider than the design crater (r 8): my ring lane runs at r 10.5 round it; (3) lm_gap_mouth's outline (21-38 x
  115-132) covers the arrival (34, 122) and my way-back gate `thing:gap_return` (24.5-26.5, 119.5-124.5): the party
  must stand and walk there; (4) lm_ruins_core covers my roads at (60-76, 100-112) (the Shelf road and the Ruins
  road over the Ruins bridge): leave them a way through or tell me where to route them.
- **V-L answer (22:5x):** see lanes/V-L.md "Answers to V-O": gap mouth moved to (30.5, 122) turn 270 and opened, ruins core moved to (72, 105.7) turn 130 with an open doorway on your ruins road, forge terrace shallower; spire 3 and the ship by the forks; check with `maps/vharakesh/landmarks/tools/clearance.py`.

## From V-W

- **From V-W (2026-11-25), map hooks:** `Hesper.on*` functions defined in a map's load event are NOT reached by the
  world's Lua (separate Lua states; a scenario's own Lua resets the map's state too). Instead define each hook as an
  ordinary map event with `title: "hook:<name>"` and `trigger: call` in wiring (the body is its `lua` effect; no
  function definition). The world's Lua runs it with `Hesper.callMapHook(name, arg)` (engine `evt.CallMapHook`): right
  after the calling event, in the map's own program. The argument is the named map variable `hh_hook_<name>`. Have
  the hook set a named map variable a playtest can assert. Hook names: `crown`, `spire` (`hh_hook_spire` = 1-6), `raze` (Vharakesh; each also runs on every load once its state holds). Example (D05):
  `{id: evt:w_graft_hook, preset: script, trigger: call, title: "hook:harvester_graft", effects: [{lua: "..."}]}`.

- **From KE (2026-11-26 01:50), the Crown Shield dome:** the dome stayed because hook:crown, asked for on load, never
  ran outdoors (the load runs before the view exists). Fixed in the engine (build-hesper, built 01:30): load-time map
  hooks now run during the load. After qbits + reload the dome and curtains are hidden
  (output/hesper_hive/KE/dome/shots_after). No map change needed; tests/ke_crown_load_hook.yml checks it.

- **From V-W (2026-11-26), brood hearts:** HH Brood Heart 1-6 (rows 10350-10355) now wear V-P's `hh_brood_heart_actor.glb` (scale 80, 3.5 m; intact heart, burst husk on death) in creatures/hh_map2_vw/binding.yml; root rebuilt. Spawn test passes: a heart stands, hatches two Crown Brood (brood_heart.lua) and its death sets its QBit (120121). Place heart N as row 10349+N in group 140+N at its spire's foot; its death runs your `hook:spire` (arg in `hh_hook_spire`) and the counter; `hook:raze` on Annihilate Hornholt (lanes/V-W.md "Map hooks").

- **From V-T (2026-11-26 01:50), the Demon Gate's vortex:** `hh_portal` (the key your vortex face already uses) is now
  the green vortex of l10/d11_a (green-white core, acid-green arms, dark edges and corners), and it **turns**: 16
  frames `hh_portal`, `hh_portl01`-`hh_portl15` through the engine's texture-frame table (rows in
  `art/texture_frames_hesper.txt`, appended by build.py to the root's private `engine/data_tables/
  texture_frame_data.txt`; a quarter turn every 2 s, the four arms make it loop). It is a face texture, so it works
  on V-L's imported BModel face and on D11's BLV face alike (no `openyamm_uv_scroll`, which only GLB decorations
  have). Nothing to change in the models, rows or scenes. Seen turning in D11 (`output/hesper_hive/V-T/
  portal-sheet.jpg`, three moments). Frames `output/hesper_hive/V-T/vortex-frames.jpg`; the old fire picture is
  `art/textures/finished/hh_portal_fire_v1.png`.

- **From KE (2026-11-26 02:30), music checks:** scenarios can assert the area music now: `assert: {music_track: N}`
  (the track the map plays for the party where it stands, by world.yml musicAreas with qbit/until_qbit, else the map's
  own; battle music aside). build-hesper has it. Example: tests/ke_vharakesh_music.yml (own track 93004, Hornholt
  93006 until 120057, Crown 93005, cleansed 93011 after 120060), passing on the shared root.
