# Lane V-L: map-2 landmarks (GLB BModels by the paint-over loop)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md), with two forks: **V-L/hornholt** (H-80's city kit) and
**V-L/crown** (rim, passes, shield dome, the Demon Gate, the Forsaken Palace, the hive-ship hull, the Brood Throne
shaft). The lead does the Brimstone Shelf (Gap mouth, Shelf camp, Ruins and Archive spire, Hellforge, Roost mouth,
Storm Spire and rib causeway). Method: K8's (lanes/K8.md), H-44 import (`kind: model`, `from: {glb}`), MAP2_PLAN.md's
tiling rule.

## State

2026-11-26 00:30: Shelf landmarks built to their paint-over targets through rounds r1-r5; r6 (done) re-captured
the delivered GLBs; every GLB 0 tiling problems; `tools/clearance.py` clear for the Shelf. Sheets
`output/hesper_hive/review/calibration/vl-<shot>.jpg` (painting and paint-over target vs capture); close-ups of
every door, special piece and join in `output/hesper_hive/VL/shots/shelf/r6/08..14-close_*.png` (judged by eye: whole
pictures, courses running through jambs and lintels; one rib in front of the forge gate removed in r5). Forks: see
their sections.

**2026-11-26: lane V-L2 reworked the shapes (round bone, crags, the round Demon Gate, Ruins, Hellforge, Archive,
palace, coplanar fixes) in these generators: see lanes/V-L2.md (its resume point and tools).**

## Where things are

| Path | What |
| --- | --- |
| `maps/vharakesh/landmarks/vlm.py` | K8's `lm` helpers + map-2 texture sizes + tiling helpers (`run`, `wall_x/_y` with holes, `tiled_box`, `tiled_prism`, `tapered_tower`, `picture`, `snap`) + `export()` with a tiling report (`out/<name>.tiles.txt`) |
| `maps/vharakesh/landmarks/registry.py` | rows and shots; GLB bounds; `structure()`, `footprint()` |
| `rows_shelf.py`, `rows_crown.py`, `rows_hornholt.py` | one rows file per group, each edited only by its owner |
| `models/*.py`, `models/hornholt_kit.py` | one bpy generator per landmark; Hornholt's one shared kit module (H-80 e) |
| `hook.py` | V-O's entry point (below) |
| `tools/field.sh <group>` | private test field on the 160 grid (all built landmarks at their true cells), built into `output/hesper_hive/VL/mount_<group>` (ids 9297 shelf, 9296 crown, 9295 hornholt; never the root) |
| `tools/capture.sh <group> <round>` | the paintings' cameras (true cells) as a screenshot tour -> `output/hesper_hive/VL/shots/<group>/<round>/` |
| `tools/paintover.py <shot> <capture>` | Codex paint-over -> `landmarks/concept/<shot>/<shot>_paint.png` (the build target) |
| `tools/sheets.py <group> <round>` | `output/hesper_hive/review/calibration/vl-<shot>.jpg` (painting and paint-over vs capture) |
| `tools/vl_heavy.sh` | at most two V-L heavy jobs at once (lead + forks), then `tools/slot.sh` |

## Contract with V-O (names, origins, footprints)

- **Ids.** Each landmark is one or more structures `thing:lm_<name>` (table below). V-O places a shell (any
  parametric stand-in) under the same id; V-L's hook replaces it once the GLB exists.
- **Hook.** In V-O's `maps/vharakesh/gen.py`, on the finished structure list:
  `sys.path.insert(0, str(HERE / 'landmarks')); import hook as vl_landmarks; things = vl_landmarks.apply(things, base=str(HERE))`.
  `vl_landmarks.footprints(margin)` gives each built landmark's turned outline in cells for flattening and scatter
  keep-out.
- **Origins.** GLB origin = the row's `cell` (the door's foot middle for a dungeon mouth), z = 0 = ground line,
  foundation skirt below (`raise` = -skirt), door modelled facing -y, `turn` clockwise. `at` (the model's middle) is
  computed from the GLB, so models can grow without moving doors.
- **Doors** carry `into` (the BLV) and line up with the dungeon plans' cells; arrivals (`entrance:d08..d14`) are
  V-O's named points a little in front of each door (the door's outward side).
- **Terrain under a landmark** is V-O's: level the footprint at the land height of the row's cell (cliff-sited ones:
  Hellforge, Roost, Palace sit with their backs against V-O's cliff; their GLB carries its own facade and rock
  surround, not the cliff).

| Id | Cell (160 grid) | Turn | Door / into | Footprint (cells, before turn) | Owner |
| --- | --- | --- | --- | --- | --- |
| `thing:lm_gap_mouth` | (30.5, 122) | 270 (opening east) | - | ~6 x 9 | lead |
| `thing:lm_shelf_camp` | (42, 115) | 225 | - | 4 x 2.5 | lead |
| `thing:lm_ruins_core` | (72, 105.7) | 130 | open doorway on the ruins road | ~10 x 9 | lead |
| `thing:lm_ruin_frag_a/b/c` | (58, 100), (82, 104), (64, 124) | 20, -35, 70 | - | ~4 x 3 each | lead |
| `thing:lm_archive_spire` | (88, 120) | 135 (door NW) | vault door (V-W event) | ~5 x 5 | lead |
| `thing:lm_hellforge` | (38, 68) | 270 (east) | hh_d08.blv | 6 x 3 (+ chimneys) | lead |
| `thing:lm_roost_mouth` | (44, 32) | 0 (south) | hh_d09.blv | 3 x 2 | lead |
| `thing:lm_storm_spire` | (128.5, 103) | 90 (west) | hh_d10.blv | 4 x 4 on its rock | lead |
| `thing:lm_storm_spire_beam` | (128.5, 103) | 90 | - (ethereal; hide at 120071) | - | lead |
| `thing:lm_rib_causeway` | (108, 103) -> (127, 103) | 0 | - | 19 x 1.5 | lead |
| Crown rows | see `rows_crown.py` | | D11-D14 | | V-L/crown |
| Hornholt rows | see `rows_hornholt.py` and the city plan there | | - | | V-L/hornholt |

## Done

- Infrastructure (above), plus `tools/clearance.py` (landmarks vs V-O's roads, arrivals, gap_return).
- Shelf GLBs (faces, tiling report `out/<name>.tiles.txt` all 0 problems): shelf_camp 422, gap_mouth ~370,
  ruins_core 1,337 (wall + 5 towers + growth, 8 meshes), ruin_frag_a/b/c 111/66/55, archive_spire 495, hellforge 795,
  roost_mouth ~380, storm_spire 312, rib_causeway 839.
- Rounds r1-r6 `output/hesper_hive/VL/shots/shelf/r<n>/`; paint-over targets `maps/vharakesh/landmarks/concept/<shot>/`
  (l01, shelf_camp, l03, l04, l05, l06, l07); Ward III's beam `storm_spire_beam.glb` (own row, ethereal).
- vlm additions: `sweep`/`portal_t` (reveals with courses round the arch), `rib_t`/`tusk_t` (ribs at real texel
  density), `tile_report` skips edges whose picture runs on into a neighbour; registry raises each model by its
  lowest z; hook carries V-O's door logic over; fields carry their own group (FIELD_ALL=1 for all).

## Next (Shelf; still differs from the paintings)

- On V-O's map, not the flat field: the Hellforge, Roost and Gap mouth stand against V-O's cliffs and canyon (the
  paintings' cliffs, lava falls and the winding forge ramp are terrain); re-capture l01, l03, l04 there with the bake.
- Ribs and tusks: hh_horn mapped as rings reads segmented; a smooth ivory tile would match the targets (V-T request).
- Glow: the targets' fire on the chimneys and bowls is decorations (V-O request); the lava crust and windows glow
  only after a bake (the field is unbaked).
- Archive spire: the painting's ribs are broader and the flesh darker and more plated; the vault door is the square
  Ancient hatch (round in the painting): a round door picture would be a V-T texture.

## Design calls (sent to the orchestrator; cheapest-to-undo option taken meanwhile)

- Accepted by the orchestrator (21:45): (1) big mouths show their door picture whole at x2 (512 x 512) on the 256
  grid; (2) the Storm Spire hatch at (128.5, 103), its rock at about (130.8, 103) at the causeway's end; (3) l03 and
  l04 are compared from cameras about 8 and 6 cells off (the paintings' framing), not the layout cells 17-19 off.
  The hook contract and the hatch position were passed to V-O.

## Requests

- **V-O:** call the hook; place shells under the ids above; arrivals in front of the doors; level footprints; keep
  the 8 x 6 (D11) and 6 x 6 (D12) silhouette areas clear (plans). Fire decorations (flames are decorations, not
  BModel faces) on the Shelf landmarks' glowing tops: Hellforge chimneys at (35, 70), (35, 68), (35, 66), heights
  2,112 / 2,368 / 2,112 over the forge's ground; the camp's fire bowl (42.33, 114.61) at 524; the causeway's two
  bowls (108.75, 104.25) and (108.75, 101.75) at 576.
- **V-T (optional):** a smooth ivory tile (`hh_ivory`, 128 x 256 or 256 x 256, faint growth rings across, no dark
  root) for the big ribs and tusks: hh_horn's dark root band and ridges read as stacked rings on 2,000-long ribs
  (vlm.rib_t holds v in its pale band), hh_bone's lattice of small bones is too busy at that size (r3). Map 1's
  ribs would profit too.
  **V-T (2026-11-25 23:35): done, key `hh_ivory`** (256 x 256 tile, installed in the root with relief and class
  maps; class plaster, no glow). Smooth warm ivory (mean sRGB 201/172/127, hh_bonegld's family), long grain top to
  bottom, very faint growth rings across, no dark root; seamless both ways (3x3 check
  `output/hesper_hive/V-T/tiling/tiling-ivory.jpg`). Map it with v along the rib's length; any v offset works.
- **V-W / V-O:** `thing:lm_storm_spire_beam` is Ward III's beam (own row, ethereal): hide it on QBit 120071.
  The Archive spire's vault door is the row's `door` mesh (click; no `into`): V-W's vault event goes on
  `thing:lm_archive_spire`.

## For V-O's round 2 (2026-11-26, the orchestrator's review of V-O r1) — refresh your GLB snapshot

All in `maps/vharakesh/landmarks/out/` now; `tools/check_rows.py --snapshot output/hesper_hive/V-O/vl_glb` names any
click mesh your frozen copy lacks (today: only `hellforge.glb`'s `gate`, because the snapshot predates it).
1. **Hellforge click:** the furnace mouth (frame, reveal, grille, teeth) is now its own mesh `gate`; the row clicks
   `door` and `gate`, so a click anywhere in the mouth at (38, 68) enters D08 (no hint face in front of the door).
   Needs the current hellforge.glb (your snapshot's has no `gate`, hence round 2's validate refusal).
2. **Crown Shield walls:** `thing:lm_crown_wall_south` (102, 79) and `_west` (75, 50, turn 90) are now V-L rows:
   `crown_wall.glb` (a 3,072 x 128 x 1,600 slab) with its material mapped `invisible` (`textures: {hh_wardray:
   {texture: hh_wardray, invisible: true}}`), solid; the hook keeps your shells' `effects` (the Shield's line). Your
   `kind: wall` shells drew opaque red in r1 and in my map capture (`output/hesper_hive/VL/shots/crown/map_m1/
   02-crown_pass_south.png`) although their textures say invisible. Place the translucent curtains
   (`hh_crown_curtain_s/_w`) just in front of each slab (south of y 79; west of x 75). clearance.py skips these two.
3. **Shield decorations re-exported with V-T's new picture** and reinstalled with tools/install_model.py (same
   names, material and placement). They reference no face texture: their picture is embedded in each GLB
   (material `hh_crown_shield`); hh_shield is not needed in the root's face tables.
4. **Ribs and tusks** (all groups) now use V-T's `hh_ivory` (vlm.rib_t/tusk_t; installed in the root). Every GLB
   rebuilt; 0 tiling problems; clearance clear.
5. **"Pink":** V-O's round-3 test found it: the shield dome's orange wash over near geometry (my fire-bowl guess
   was wrong). Fixed in `models/crown_shield_deco.py`: alpha factor 0.38 -> 0.22, emission 1.6 -> 0.7 (a faint red
   veil with bright nodes); dome and both curtains re-exported and reinstalled with tools/install_model.py (same
   names, 2026-11-26 00:5x). Captures on your map (built 00:43): `output/hesper_hive/VL/shots/views/d1/`, sheet
   `output/hesper_hive/review/calibration/vl-dome-d1.jpg`. l08: a red veil, Hornholt's spires and halls read through
   it. l09 from inside the rim (a state the party never sees: the dome hides at Break the Crown) tints the sky
   salmon. The south pass still shows a strong red fill: that is your old opaque `kind: wall` shell behind the curtain
   (your frozen snapshot predates my invisible `crown_wall` rows); it goes when you refresh the snapshot.

## Answers to V-O (2026-11-25, lanes/V-O.md "Requests" 1-4)

Checked with `maps/vharakesh/landmarks/tools/clearance.py` (every built GLB's walking-height outline, turned and
placed, against gen.ROADS with a ±0.6-cell corridor, the arrival and gap_return; upright faces as segments):
1. Spire 3 on the lava bank: passed to V-L/hornholt (its section answers).
2. Hive-ship: V-L/crown made the hull an ellipse inside r 10.0 of (104, 46): your r 10.5 ring lane holds it.
3. **Gap mouth: moved and opened.** Row now (30.5, 122), turn 270 (opening east along your gap road, y 122). No crag
   stands more than 2.5 cells behind the origin, so the canyon west of x 28 (your gap_return at 24.5-26.5) is free;
   the clear passage between the crags is about 3 cells. The mouth has no floor of its own (the land is yours).
   Clearance: the gap road, the arrival (34, 122) and gap_return are clear.
4. **Ruins core: the road runs through it.** Row now (72, 105.7), turn 130: the wall's open doorway (1,024 wide,
   768 high, no door) sits on your ruins road between (70, 102.5) and (76, 112); the towers stand clear of the road
   beyond; the wall ends 3 cells NE of the doorway, clear of the Shelf road and the Ruins bridge. Clearance: clear.
   Also the Hellforge terrace is now 1.5 cells deep (front at x 39.5), so your forge and wyrm roads pass in front.
Still in the way (forks fixing): lm_demon_gate on the palace road (88.8, 43.4)-(90.7, 41.8); Hornholt's spire 6
rubble and the three rib bridges on the avenue and ring lane (parapets vs. a 1.2-cell lane; to be widened).
The hook now carries `condition`, `locked_text`, `effects`, `hidden` over from your shells (lm_brood_shaft keeps its
seal; checked).

## Hornholt (fork V-L/hornholt)

State: 2026-11-25 23:45: fork done for this round. 21 kit GLBs (13 intact shapes + vault_iris + 7 razed twins),
0 partial tiles, 0 faces on faces (coplanar check per piece), joined faces <= 813 per mesh (hall_twin);
`tools/clearance.py --group hornholt` clear against V-O's roads. Rounds r1-r5 on the private field (r3 paint-overs
in `landmarks/concept/{l09_crown_from_pass,hh_square,hh_vault_gate,hh_gatehouse}/`). Sheets (painting and
paint-over vs capture): `output/hesper_hive/review/calibration/vlh-*.jpg` (intact, r5) and `vlhz-*.jpg` (razed,
r4z); close-ups of the doors, iris, niche, bridge and gate reveal in `output/hesper_hive/VL/shots/hornholt/r5/`
(and `r4z/` razed). Razed captures: `FIELD_ALL=1 VL_HORN_STATE=razed tools/field.sh hornholt`, then
`tools/capture.sh hornholt <round>`; intact the same with `VL_HORN_STATE=intact`.

Changes from the paint-overs: lava-crust seams at every plinth's foot and the vault/gate wall feet; tapered horn
tower bases; long ribs and tusks with `rib_t`/`tusk_t`; the niche's glowing back brought in front of the spire face;
razed spires shatter on their own plinths (a fallen top blocked the square). Open (by eye): from the l09 camera the
vault's 768 wall closes the avenue's axis, so the crater, ship and far spires read less deep than the painting
(a lower vault or the vault off-axis is a layout call; kept as the layout puts the treasury); the hall faces read
flatter than the painted ones (the field is unbaked: lava glow and uplight come with V-O's bake); the ground is the
field's, not Hornholt's resin paving (V-O's).

- **Kit** `maps/vharakesh/landmarks/models/hornholt_kit.py` (one module, H-80 e), built by
  `tools/blend.sh models/hornholt_build.py` (`HH_PIECES="a b"` for some) into `out/hh_<piece>.glb`. Pieces: spire_a,
  spire_b (brood spires, 3 x 3 cells, a heart niche), hall_long, hall_apse, hall_dome, hall_twin, shrine (rib-dome
  style); tower_watch, tower_horn, tower_kennel (horn/chitin style); gatehouse, vault, vault_iris, bridge; razed
  twins spire_a/b, hall_long/apse/dome/twin, shrine `_razed` (the fallen spire tops lie behind the stump, rubble on
  the plinth, off the lanes). Ribs and tusks in hh_horn (V-L lead's note).
- **Plan** `rows_hornholt.py` (its docstring has the avenue, square, lanes, gutters); plan sheet
  `output/hesper_hive/VL/hornholt_plan.png`. Ids `thing:lm_hh_<name>`.
- **V-O request 1 (spire 3 on the ring's bank): done for the whole city.** Every footprint now lies within d 20.3 of
  (102, 52); spire centres: 1 (88, 62), 2 (94.5, 68.5), 3 (108.5, 68), 4 (115.5, 62.5), 5 (112, 58), 6 (92, 58)
  (niches: 1, 2 west; 3, 4 east; 5, 6 north; each heart 1 cell in front of its niche, 2.5 cells from the centre).
  The gatehouse (102, 77.5) stands in the pass's notch outside the ring as you said. Ruled by the orchestrator (keep it; no wider ring, no
  extra barracks):
  inside the ring the city holds 19 kit buildings + 3 barracks (22, H-80 says about 24); the second long hall and
  second dome hall were dropped; the kit pieces were sized down (spires 3 x 3, halls 4-5 cells).
- **Roads for V-O (please route these):** the avenue `[(102, 74.7), (102, 67), (97, 66), (96, 65), (96, 57),
  (96.5, 53.5)]` (through the square 98-106 x 64.5-69.5, then north over the avenue bridge to your ring-lane vertex
  (96.5, 53.5)); your ring lane as it is. With that avenue, clearance is "clear" (checked by monkeypatching
  gen.ROADS['avenue']).
- **Gutters under the bridges (re-carve):** avenue bridge (96, 62.5), deck N-S (cells 61-64), gutter E-W; ring bridges
  on your ring-lane segments: (94.5, 49.75) turn 338 and (112.25, 52.25) turn 211, gutters radial. Decks 768 wide
  (3 tiles), top flush with the lane (z 0, no ramp), girders 256 into the gutter; fang posts and rib feet outside 1.5
  cells.
- **Raze swaps** (face bits): hide `thing:lm_hh_<x>`, show `thing:lm_hh_<x>_razed` for x in spire_1..6, hall_long,
  hall_apse, hall_dome, hall_twin, shrine_w, shrine_e; hide `thing:lm_hh_vault_iris`. Stay: tower_watch_w/e,
  tower_horn_w/e, kennels, gatehouse, vault, bridge_*. `VL_HORN_STATE=intact|razed` limits ROWS to one state (test
  fields only); unset, both are listed.
- **V-O slots:** barracks `rows_hornholt.BARRACKS` (id, centre, size in cells, turn): (85.5, 48) 3 x 2, (93.5, 66)
  3 x 2, (91, 62.5) 2 x 3; the square; the Blooding Ring (89.5, 66.5) r <= 2.5; F6 best at (102, 67) in the square
  (the old (96, 70) is spire 2's foot); casks inside the vault court (97.9-106.1 x 60.7-64, strongroom at its back
  middle).
- **Found:** the iris looked half-sunk in round r1: its GLB had no skirt and the old `raise = -skirt` sank it 256;
  the lead's computed raise fixes it (r2 checks).

- **H-90 (2026-11-25 23:5x):** the vault and its iris moved to (98, 61) turn 90 (gate facing west onto the avenue's
  north leg); court box 97.4-101.3 x 56.9-65.1, open court 98.5-100.5 x 58-64; casks (99, 58.5), (100, 58.5),
  (99.5, 59.25), (99.5, 62.75), (99, 63.5), (100, 63.5), (100.25, 59.5), chests (100.25, 62.5), (98.75, 61);
  tower_watch_e moved to (91.5, 54.5) turn 270. The sight line x 100.5-105.5 from the pass to the lip is open.
  Written to lanes/V-O.md "Requests". The table below is updated by these two rows.

### Hornholt: final building list (for V-O and V-W)

22 buildings: 19 kit GLBs + 3 V-O barracks (orchestrator, 2026-11-25: meets H-80's "about 24"; density and feel
over count). Cells on the 160 grid, y south; turn clockwise, door modelled facing south.

| Id | Kit piece (GLB out/hh_<piece>.glb) | Cell (origin) | Turn | Door / niche front | Razed twin |
| --- | --- | --- | --- | --- | --- |
| `thing:lm_hh_spire_1` | spire_a | (86.5, 62) | 90 | (85.5, 62) | `thing:lm_hh_spire_1_razed` |
| `thing:lm_hh_spire_2` | spire_a | (93, 68.5) | 90 | (92, 68.5) | `thing:lm_hh_spire_2_razed` |
| `thing:lm_hh_spire_3` | spire_b | (110, 68) | 270 | (111, 68) | `thing:lm_hh_spire_3_razed` |
| `thing:lm_hh_spire_4` | spire_b | (117, 62.5) | 270 | (118, 62.5) | `thing:lm_hh_spire_4_razed` |
| `thing:lm_hh_spire_5` | spire_a | (112, 56.5) | 180 | (112, 55.5) | `thing:lm_hh_spire_5_razed` |
| `thing:lm_hh_spire_6` | spire_b | (92, 56.5) | 180 | (92, 55.5) | `thing:lm_hh_spire_6_razed` |
| `thing:lm_hh_hall_long` | hall_long | (86, 53) | 270 | (87, 53) | `thing:lm_hh_hall_long_razed` |
| `thing:lm_hh_hall_apse` | hall_apse | (119, 51) | 180 | (119, 50) | `thing:lm_hh_hall_apse_razed` |
| `thing:lm_hh_hall_dome` | hall_dome | (87, 57.5) | 270 | (88, 57.5) | `thing:lm_hh_hall_dome_razed` |
| `thing:lm_hh_hall_twin` | hall_twin | (110, 62) | 270 | (111, 62) | `thing:lm_hh_hall_twin_razed` |
| `thing:lm_hh_shrine_w` | shrine | (88.5, 48.5) | 180 | (88.5, 47.5) | `thing:lm_hh_shrine_w_razed` |
| `thing:lm_hh_shrine_e` | shrine | (111, 66.5) | 90 | (110, 66.5) | `thing:lm_hh_shrine_e_razed` |
| `thing:lm_hh_tower_watch_w` | tower_watch | (91.5, 50) | 180 | (91.5, 49) | - |
| `thing:lm_hh_tower_watch_e` | tower_watch | (91.5, 54.5) | 270 | (92.5, 54.5) | - |
| `thing:lm_hh_tower_horn_w` | tower_horn | (99.8, 70) | 270 | (100.8, 70) | - |
| `thing:lm_hh_tower_horn_e` | tower_horn | (104.2, 70) | 90 | (103.2, 70) | - |
| `thing:lm_hh_kennels` | tower_kennel | (115.5, 57.5) | 90 | (114.5, 57.5) | - |
| `thing:lm_hh_gatehouse` | gatehouse | (102, 77.5) | 0 | (102, 78.5) | - |
| `thing:lm_hh_vault` | vault | (98, 61) | 90 | (97, 61) | - |
| `thing:lm_hh_vault_iris` | vault_iris | (98, 61) | 90 | (97, 61) | - |
| `thing:lm_hh_bridge_avenue` | bridge | (96, 62.5) | 0 | (96, 63.5) | - |
| `thing:lm_hh_bridge_ring_w` | bridge | (94.5, 49.75) | 338 | - (deck along the lane) | - |
| `thing:lm_hh_bridge_ring_e` | bridge | (112.25, 52.25) | 211 | - (deck along the lane) | - |
| `thing:hh_barracks_1` (V-O parametric) | barracks 3 x 2 cells | (85.5, 48) centre | 180 | - | `thing:hh_barracks_1_razed` (V-O) |
| `thing:hh_barracks_2` (V-O parametric) | barracks 3 x 2 cells | (93.5, 66) centre | 0 | - | `thing:hh_barracks_2_razed` (V-O) |
| `thing:hh_barracks_3` (V-O parametric) | barracks 2 x 3 cells | (91, 62.5) centre | 90 | - | `thing:hh_barracks_3_razed` (V-O) |

- **Brood-heart cells** (1 cell in front of each spire's niche): spire_1 (85.5, 62), spire_2 (92, 68.5), spire_3 (111, 68), spire_4 (118, 62.5), spire_5 (112, 55.5), spire_6 (92, 55.5).
- **Guard points for V-W's muster and raze Lua** (cells): the square's muster at (102, 67) with corners (99, 65.5),
  (105, 65.5), (99, 68.5), (105, 68.5); Pit Lords on the rib bridges (96, 62.5), (94.5, 49.75), (112.25, 52.25);
  Pyre Zealots on the gatehouse's west tower and wall top west of the arch (98-100, 77.5, the wall top at +1,280);
  Hellmaws at the kennels' door (114.5, 57.5); 2-4 guards round each heart cell; patrols on the avenue and V-O's
  ring lane; the treasury gate (97, 61).
- **Conflict to settle (V-O/V-W):** V-O moved beacon 4 to (103.5, 77.5), inside the gatehouse's arch, so H-80's
  "nothing within about 2,500 of beacon 4" (4.9 cells) rules out guards on the gate's east half and at its foot;
  only the west tower and wall top (>= 5 cells from it) keep the Zealots. If the gatehouse should be manned in full,
  the beacon goes about 5 cells south down the pass (103.5, 82.5).

## Crown (fork V-L/crown)

State: 2026-11-25 23:00: all Crown landmarks built and captured on the crown field (rounds r1-r3), paint-overs made
for every shot (`landmarks/concept/<shot>/`), refinements built (slender palace spires at the front's ends, lava
gutters at the gate's foot, the ship's broken prow, barbed pass tusks, ribs/tusks by `rib_t`/`tusk_t`), round r4
captured (17 shots incl. close-ups) and the sheets made from it: `output/hesper_hive/review/calibration/vlc-<shot>.jpg`. Close-ups (`rows_crown.CLOSE`,
r3 by eye): the gate's jaw door and vortex whole on their grids, the jambs' courses running through, the palace door
whole in its gilded frame, the ship's iris door and the cage's grate door whole; no seam seen.

- **Models** (`maps/vharakesh/landmarks/models/`): `crown_rim.py` -> crown_pass_s.glb (224 faces), crown_pass_w.glb
  (226), crown_rim_horn.glb (59); `demon_gate.py` -> demon_gate.glb (458), demon_gate_vortex.glb (1),
  demon_gate_dead.glb (1); `palace.py` -> palace.glb (559); `hive_ship.py` -> hive_ship.glb (~650),
  hive_ship_glow.glb (7); `brood_shaft.py` -> brood_shaft.glb (234). Rows and shots: `rows_crown.py` (ids = V-O's
  shell ids; each row's skirt read from its GLB, so twins line up).
- **The Crown Shield (H-85)**: `models/crown_shield_deco.py` -> `out/deco/hh_crown_shield.glb` (dome, base radius
  12,800 = 25 cells, 7,000 high, origin the base centre on z 0; 768 faces), `hh_crown_curtain_s.glb` (2,560 x 1,600)
  and `hh_crown_curtain_w.glb` (3,072 x 1,600) (upright sheets in the model's x/z plane, origin the bottom middle).
  One material: glTF BLEND, double-sided, base colour and emission from the hex picture (alpha 0.06-0.32 after a
  x0.38 scale), emission strength 1.6, `openyamm_uv_scroll` [0.012, 0.006], specular 0 (no `openyamm_translucency`:
  that is sunlight through leaves, not opacity). Picture source: `art/textures/crown_shield/hh_shield.png`
  (`make_shield.py`), no longer a face texture (the V-T request is withdrawn). **Install route** (decoration model,
  Hesper root, never assets_dev): `tools/install_model.py <glb> --world hesper --root output/hesper_hive/root` (source
  to assets_source/worlds/hesper/models, runtime copy cooked into the root); the dome is being installed, the
  curtains next. **V-O**: bind and place them (world decoration rows in Hesper's range), the dome at the caldera's
  middle at the rim foot height (a uniform scale fits it to the crest), the curtains along `crown_shield_s/_w` (their
  walls drawn invisible), hide all three with the crown hook; check l01, l08 and s1.
  **V-T (2026-11-25 23:55):** `art/textures/crown_shield/hh_shield.png` reworked by `make_shield.py` (same name,
  512 x 512 RGBA, same alpha range 0.16-0.95, so crown_shield_deco.py needs no change): soft bright nodes where three
  cells meet, a faint vein shimmer along the walls, periodic noise so colour and alpha wrap exactly (3x3 at full and
  at your x0.38 alpha: `output/hesper_hive/V-T/tiling/tiling-shield.jpg`). The installed dome and curtains still
  carry the old picture: re-run `crown_shield_deco.py` and `tools/install_model.py` for the three GLBs when you next
  touch them (names, material and alpha mode unchanged). Previous picture kept at
  `art/textures/crown_shield/hh_shield_v1.png`.
- **Ids V-W/V-O hide or show** (map-local state): on d11_cleared hide `thing:lm_demon_gate_vortex`, show
  `thing:lm_demon_gate_dead` (starts `hidden`); on d13_cleared hide `thing:lm_hive_ship_glow` (the iron and hull
  behind it stay). D14's lift cage keeps V-O's `condition`/`locked_text` once the hook carries them (asked of the
  lead).
- **Placement (answers V-O's request 2)**: pass gates at V-O's curtains, south (102, 79.5) turn 0 (road 2,560), west
  (73.5, 50.5) turn 90 (road 3,072), replacing `lm_pass_s_*`/`lm_pass_w_*`; rim horns replace `lm_crown_rim_N` at
  V-O's places, curling inward. Doors, each just behind V-O's arrival: D11 (86, 42) facing south (arrival (86, 44)),
  the ring 2.5 cells north of the wall; D12 (114, 32) facing west (arrival (112, 32)), the long front south; D13 the
  bow tear at (104, 54) facing south (arrival (104, 56)), hull north to y 38.2; D14 the cage door at (116, 44) facing
  west (arrival (114, 44)), the shaft's centre (119, 44). **Ship footprint**: x 97.4-110.7, y 38.2-55.6 as a box, but
  the hull is an ellipse: every part lies within r 10.0 of (104, 46) (the bow rubble at r 9.6, the flank spikes at
  r 8.3), so V-O's r 10.5 holds it; no wider crater needed.
- **Deviations (cheapest to undo):** door pictures whole at x2 (512 x 512) on the 256 grid, so D11's arch opening is
  512 (plan 384), D13's tear door 512 (plan 384), D12's portico 1,536 wide (plan 768); D11's curtain wall 2,048 wide
  (plan 3,072: trimmed off V-O's palace road, `tools/clearance.py --group crown` clear); the Descent's throat is a
  black face over level land (an opened iris), so V-O need not cut a pit.
- **Open:** the ship reads as a low spiny mound from the south pass (l09, 22 cells off): the painting draws it
  nearer and broadside; turning it across the crater breaks V-O's r 10.5 ring (tried: r 11.8, on the ring lane).
  The shield decorations are not yet placed (V-O), so l08/l01's dome is judged only on V-O's map.

## From V-O (look pass, 2026-11-26)

- **Palette on map 2 (orchestrator's look pass, in your generators now):** `landmarks/vlm.py` `MAP2_PALETTE`, applied
  by `vlm.export` to every map-2 model: `hh_chitpan` -> `hh_obsgilt`, `hh_chitfl` -> `hh_obsflr`, `hh_fleshwl` ->
  `hh_fleshcm` (same 256 x 256 sizes, UVs and tiling unchanged): the paintings' near-black chitin with gilt edges and
  crimson flesh instead of lilac. V-O re-exported all 16 model scripts with `tools/blend.sh` (44 GLBs, 01:5x); map 1's
  models (props/hh_landmarks_claude) are untouched. `hh_chitgir` (violet girder, 256 x 64) has no dark twin yet.
- l10: V-O's camera now stands in the yard south of your south-facing gate, (86, 50.5) looking north.

- **From V-T (2026-11-26 01:50), the Demon Gate's vortex:** `hh_portal` (the key your vortex face already uses) is now
  the green vortex of l10/d11_a (green-white core, acid-green arms, dark edges and corners), and it **turns**: 16
  frames `hh_portal`, `hh_portl01`-`hh_portl15` through the engine's texture-frame table (rows in
  `art/texture_frames_hesper.txt`, appended by build.py to the root's private `engine/data_tables/
  texture_frame_data.txt`; a quarter turn every 2 s, the four arms make it loop). It is a face texture, so it works
  on V-L's imported BModel face and on D11's BLV face alike (no `openyamm_uv_scroll`, which only GLB decorations
  have). Nothing to change in the models, rows or scenes. Seen turning in D11 (`output/hesper_hive/V-T/
  portal-sheet.jpg`, three moments). Frames `output/hesper_hive/V-T/vortex-frames.jpg`; the old fire picture is
  `art/textures/finished/hh_portal_fire_v1.png`.
