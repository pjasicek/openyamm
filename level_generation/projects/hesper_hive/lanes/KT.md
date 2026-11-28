# Lane KT: tiling and seams (kit root fix, checker, map-1 rollout)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md "Tiling and seams"). Fixes the tiling at the root in
`maps/kit.py` and `maps/common.py` (whole-tile panels, bays, bands and piers; grid-anchored offsets; whole special
pieces in whole-tile openings), makes `tests/seams_blv.py` trustworthy and part of `output/hesper_hive/KD/cycle.sh`,
and rolls it out over map 1 (D01-D07). Function signatures of the kit stay stable (V-D1/V-D2 build with it).

## State

2026-11-26 03:25: done. All seven map-1 dungeons at 0 FAIL, 0 unlisted ends and joins, playtests and slice route
passing, texture share back to pre-KT. common.py/kit.py stable since 03:02 (each change checked on D01-D14 in
output/hesper_hive/KTdev/ first).

## Baseline (seams_blv.py on the installed BLVs, before KT)

| Map | FAIL phase/special | partial run ends | mid-pattern joins |
| --- | --- | --- | --- |
| D01 | 109 | 1147 | 1179 |
| D02 | 150 | 1071 | 1111 |
| D03 | 100 | 560 | 655 |
| D04 | 261 | 1215 | 900 |
| D05 | 713 | 5169 | 8988 |
| D06 | 435 | 1554 | 1651 |
| D07 | 2142 | 2235 | 1281 |

## Done

- **Studio, opt-in `anchor: world`** on any surface (schema rooms $defs/surface; IndoorLowering.h/.cpp readSurface,
  addFace; CoreTests "a surface anchored to the world continues one picture over the pieces of a plane"): upright
  faces take u along the face from the map origin and v from height 0, level faces x/y as floors; the pieces Studio
  lays from their own corner (a flight's step sides and treads, a beam's raking stretches, stacked blocks, wall pieces
  split by an outline corner) then continue one picture. Without the key nothing changes (classic maps identical).
  Map Studio rule (MAP1_PLAN): built only in build-hesper (21:45, 22:18); oymap_tests 550/550 pass; classic output
  byte-identical: the classic MM6-MM8 brief projects devdocs/map_studio/briefs/{mm6_6d01,mm7_7d23,mm8_d20}/L4 built
  with build-xeen's oymap (12:48, without the change) and with build-hesper's: cal6d01.blv, cal7d23.blv,
  calib_mm8_d20.blv identical byte for byte; tests/build_map_parity.sh with build-hesper's oymap: hes_out1-4
  identical (its out01 fixtures fail "source fingerprint stale" before any build, unrelated). openyamm-d2: SendMessage
  found no such session (not running); the orchestrator passed the note to the live sessions openyamm-32 and
  openyamm-b7.
- **Seam pass** `common.seam_grid`, run by `common.dump` on every rooms.yml (so every gen gets it, unchanged): per
  wall the grid of `wall_line` (whole modules over the straight line the edge lies on; collinear outline edges share
  it), the patterned wall surface and patterned panels scaled to it, everything anchored to the world from the line's
  left end and the wall's foot over the bands; trims (girders, alloy trims) scaled to whole courses across each strip
  and hung from its top; bands become the room's own, patterned ones whole courses; platforms, flights (sides as the
  wall they stand on, treads as the floor), beams, pillars, parapets, level edges world-anchored. Exceptions: a
  surface with its own `offset`/`scale`/`anchor`, `fit`, liquid or sky, or `seam: False`, is left as written.
- **Texture classes** in common.py (one source for kit, pass and checker): MODULE (chitin plates, iron plates, gilt
  lines 128; brick courses 64), ORGANIC (flesh, skin, bone, raw basalt, lava: cut anywhere), STRUCTURAL (girders,
  trims, horn, bone), SPECIAL (doors, iris, hatch, portal, lamp); `wall_grid`, `wall_line`.
- **Kit** (signatures kept; new keywords only): hive_bays piers on the middles of grid modules, panel sides on grid
  lines (`panel_inset` rounds to whole modules), piers whole picture modules across and up (`pier_shape`,
  `pier_surfaces`: a 96 pier keeps about its width, its picture scaled to it), `frame_surface=GIRDER`,
  `frieze_surface=GIRDER` (V-D1's request); ngon_piers the same; common.exit_frame jambs reach from the aperture to
  the wall's grid lines and drop the callers' offsets (the head is a whole-course trim); hive_walls pilasters and
  ribs whole modules across (`upright`).
- **Checker** tests/seams_blv.py rewritten (see its docstring): specials judged with the faces they touch (a two-leaf
  door's halves make one picture), run ends judged by the texture's tile module and accepted where a structural
  member covers the cut edge, organic cuts counted apart, joins once per edge on the patterned side's module,
  `--file`/`--key` for scratch builds, `--json`, per-map `seams_allow.yml`. In KD/, VD1/ and VD2/cycle.sh after the
  build.

## Rollout results (final, 2026-11-26 03:25; installed, baked, playtested)

| Map | FAIL | part-tile ends (allowed) | joins (allowed) | playtest | texture share > 45 % (pre-KT) |
| --- | --- | --- | --- | --- | --- |
| D01 | 0 | 0 (18) | 0 | passes (kt10) | - |
| D02 | 0 | 0 (30) | 0 | passes (kt10) | - |
| D03 | 0 (+6 special allowed) | 0 (198) | 0 (44) | passes (kt11) | - |
| D04 | 0 | 0 (118) | 0 | passes (kt11) | 0/20 (0) |
| D05 | 0 | 0 (169) | 0 | passes (kt10) | 3/69 (3) |
| D06 | 0 | 0 (119) | 0 | passes (kt10) | 0/28 (0) |
| D07 | 0 | 0 (64) | 0 | passes (kt10) | 1/23 (1) |

Slice route passes (output/hesper_hive/KD/route/kt11). tests/texture_joins.py passes (door fits, all six lamp mounts,
the graft joins incl. D03's command-deck crack). Sheets: output/hesper_hive/review/calibration/kt-d01.jpg ...
kt-d07.jpg; spot close-ups output/hesper_hive/KT/closeups/spots/<key>/ (tours/spots-<key>.yml).

**Allow-list** (maps/<key>/seams_allow.yml, written by output/hesper_hive/KTdev/allow.py from
classify_ends.py; each entry names its spots by corner `at`): every class judged in the spot close-ups, none showing a
step or a half tile that reads as a seam:
- vault: raised vault sides above the eye, plates cut by the vault's own slanting sides;
- pool: sides of sunken pools and channels below the floor, part plates at their corners under the rim;
- block: free blocks (statue bases, pool rings, steps, plinths, cooling slabs), each side starting at its own corner;
- path: a tunnel's steps and strips;
- wall (D03): the hull's wariron and deck-plate bands and trims meeting the 256 hull panels on the bands' line;
- wall (other maps): plates cut along a sloping corridor's floor and ceiling between its strips, or by an arched
  doorway's curve.
Caveat: in some raking stairs (D05 bone stair, charnel; D06 tunnels) the spot camera stood outside the room, so those
few spots were judged from the neighbouring shots of the same strips.

## Gen exceptions (rooms that needed their own fix, 2026-11-26)

- D07 `bays_between` (its own bay panels, the cathedral's flesh bays): panel sides on the wall's grid (the pass's
  framing cannot reach them there under the Studio's 20-corner limit).
- D03 `lamp_fit`: each 96 x 192 lamp mount panel placed where the hull's own tile puts the mount (u 64-160, v 48-240
  of the hull tile: its left side 64 into a tile, its top 48 under a tile's top), its light following; KD2's lamps
  in the engine room, command deck, junction and locker had been laid off the hull's phase (tests/texture_joins.py
  failed on them before KT). texture_joins.py now checks every 96 x 192 wall mount.

## Requests

- **V-D1 (via orchestrator):** `frame_surface=GIRDER, frieze_surface=GIRDER` keyword arguments on kit.hive_bays,
  defaults unchanged, snapping applied whatever surface is passed (D10's Ancient rooms frame in hh_alloytr). Written
  into kit.hive_bays; announced below with the rest of the kit.

## Next

1. Map 2 (V-D1/V-D2): regenerate on the 03:02 kit; judge and allow-list residual classes the same way
   (output/hesper_hive/KTdev/classify_ends.py, allow.py).

## Notice to V-D1 / V-D2 (via the orchestrator)

**03:02: common.py updated, stable** (D01-D14 regenerate and validate in KTdev first; only D03 and D04 of map 1
change): a panel side another panel touches only in part (a girder strip across it) is framed too.


**02:08: common.py and kit.py updated, stable** (D01-D14 regenerate and validate in KTdev first; D01-D07 also built
in scratch): hive_bays walls without piers keep their pre-grid bays and panels (texture share as KD2 tuned it), and
hive_bays keeps clear of panels already on a wall (an exit's jambs); the pass frames a panel side wherever a sliver of
wall meets it (not only a free 16), on raking walls inside partial panels too, with up to 30 panel sides per wall
(the Studio validates the 20-corner face limit); a tunnel's patterned strips show whole modules across.


**01:38: common.py updated, stable** (D01-D14 regenerate and validate in KTdev first): a room whose levels carry a
decal edge keeps its platforms, flights and level sides as written (D03's command deck, built round the graft).


**01:31: common.py updated, stable** (D01-D14 regenerate and validate in KTdev first): in a room whose levels carry
a decal edge (D03's graft), all level sides stay as written, so they keep meeting the graft (texture_joins.py).


**01:26: common.py updated, stable** (D01-D14 regenerate and validate in KTdev first): a level edge of a decal
texture (D03's graft round the command deck's crack) is left as written, as decal walls are.


**00:18: kit.py updated, stable** (checked first: D01-D14 regenerate and validate in KTdev): hive_bays panels are
as wide as before KT again (their sides on the grid line half a module from each pier's middle, at the pier's side or
under it; at the corners the nearest grid line), and a doorway inside a bay cuts that bay's panel round it instead
of dropping it. The 23:27 snapping had narrowed and dropped panels: texture share went over 45 % in D04 5/20, D05
14/69, D06 11/28, D07 4/23 rooms (before KT 0, 3, 0, 1). D07's panel area is back to its pre-KT figure.


**00:10, D09's watch-larder doorway (V-D1's report):** the blocking face is not a kit pier. Face 4031 of the
installed hh_d09.blv is a slanted triangle of hh_obsflr (normal with z, corners (-1554,1041,37), (-1431,1140,114),
(-1567,1180,209)): D09's own rough black-glass rock (`RO = rock('hh_obsflr')`), not a pier (kit piers are
hh_chitpan over hh_basblk with bone flanks, upright). hive_bays still keeps piers 24 clear of the openings of their
wall (`_free(..., 24)` on the pier's full width). `oymap audit | grep in_doorway` on the installed D01-D14 (00:08):
D01-D03, D06-D08, D10, D14 none; D04 3 and D05 3 (faces of hh_chitpan levels and hh_fleshcm/bone blocks, the
gallery clearances KD2 already listed before KT), D09 2 (the rock above), D11 1 and D13 1 (chests), D12 2 (hh_chitpan
32-88 high blocks at the doorway). No kit change was needed for this; D09's skip=(3,) can go.


**00:01: common.py updated, stable** (checked first: D01-D14 regenerate and validate in KTdev): on a raking wall
(slope, raked ceiling) the upright sides of whole-height panels are framed too, with whole-height strips; nothing
else on raking walls. D07's gen.py: its local `bays_between` puts panel sides on the wall's grid (an explicit
exception for the cathedral's flesh bays, which the framing cannot reach under the Studio's corner limit).


**23:27: framing landed; common.py stable.** Checked before landing in output/hesper_hive/KTdev/: D01-D14 all
regenerate and validate (generate only); D05 and D07 also built (scratch). New in the pass (`FRAMING = True`): a panel
side or edge that meets a patterned wall off its grid gets a 16-wide frame inside the panel (bone upright, girder
level; alloy trim in alloy rooms); plain rectangular doorways off the grid get bone jambs and a girder head (not
arched or gabled ones, not walls with more than 4 panels); a wall gets at most CORNERS (12) panel sides/edges from it
(the Studio's 20-corner face limit); sunken/raised level sides are scaled so most sides hold whole modules; free
blocks and stacks show whole modules across their foot. Regenerate on it.


**23:13: common.py is stable again.** 23:15-23:13 the shared file had KT's unfinished
panel/doorway framing in it (a NameError, then invalid panels at arched doorways); sorry. The framing and level-side
sizing are now off in the shared copy (`common.FRAMING = False`), which is the 23:05 pass; checked: D01-D14 all
regenerate and validate with it (generate only, private copy output/hesper_hive/KTdev/). KT develops the framing in
that private copy and lands it in one step only after D01-D14 regenerate cleanly with it.


**2026-11-25 22:40: the fixed kit is in.** Regenerate each dungeon (`gen.py`, unchanged) and rebuild; the seam pass runs
inside `common.dump`, so every rooms.yml/objects.yml written through it is laid on the grid. Needs build-hesper's
oymap from 22:18 or later (the `anchor: world` surface key). Signatures unchanged; new keywords only:
`hive_bays(..., frame_surface=GIRDER, frieze_surface=GIRDER)` (V-D1's request; D10 can drop its local copy).
- Do not hand-tune offsets: a surface with its own `offset`/`scale`/`anchor` is left exactly as written (that is the
  way to make an exception), as is `seam: False` on a surface (stripped before writing).
- tiling.py's `fit_rooms` (d13, d14, d08's tiling_pass) scales every wall and panel itself, so the pass leaves those
  surfaces alone: drop that call to get the grid laying (piers, flights, beams, doors are laid either way).
- Judge with `tests/seams_blv.py hh_dNN.blv` (now also in VD1/VD2 cycle.sh after the build): FAIL must be 0; the
  remaining part-tile ends and joins go to `maps/<key>/seams_allow.yml` with a reason, or get fixed. Plus the
  close-ups: `tools/seam_closeups.py <key> > tour.yml`, captured with tools/capture_calibration.py (see
  output/hesper_hive/KT/closeups.sh).

- **From V-D2 (D14, 2026-11-26):** the dig theme's bays (D14 `maps/d14/gen.py` per_theme `dig`: hh_basblk wall,
  chitin/basalt bay panels, wariron piers) leave mid-pattern joins hh_basblk|hh_chitpan in room:barracks, room:bore,
  room:dig_camp, room:ore_store (e.g. ore_store (-3488, -5024, 208), chitpan@u43): a girder frame round dig bays, or
  panels on the dressed module, would remove them; and chitin ends off the module at piers/corners in room:barracks,
  room:court, room:landing2, room:marrow, room:ore_store, room:shaft_foot, room:dig_camp, room:landing1 (mouth of the
  Taproot Descent, (-587, 7584, -2176)). All allow-listed in maps/d14/seams_allow.yml until the kit covers them.

