# Lane P: state

Kept by lane P's worker (`PLAN.md` rule 20). A new worker can take over from this file alone. Newest first in each
section. Paths: `props/` is `level_generation/props/`, `kore/` is `level_generation/projects/web_world2/kore/`.

## State

- **PAUSED 21:20 (stint 4), the orchestrator's order (the user paused all Kore work).** Nothing of the main worker
  runs: round w2d had finished its build, capture and sheet (21:06-21:12; its last step, a read-only overlap check of
  Firstleaf, was stopped: PIDs 2290364, 2572841, 2572843, checked first); round w2e never started (its waiting shell
  2583610 was stopped). Sub-worker P-M was told to pause and record its stop in `props/kr_kit_claude/work/
  WAVE2_STATE.md` (a submitted Meshy job may finish downloading there). Where things stand:
  - `out/` (Studio's structures) holds round w2d's build: every wave-2 structure validates in the test field (lane
    O told, Requests). **The balustrade at 100 is in the source only** (`models/hedges_rail.py`, edited 21:15, not
    built): `out/` still has the 160 rail. The hook's lock-wall closers (`hook._closer`) are live but no overlap
    check has run with them.
  - P-M paused 21:53 (its record `props/kr_kit_claude/work/WAVE2_STATE.md`, "In flight", has every resume
    command): nothing of wave 2's kit installed, the eight rows still boxes; `kr_honey_tap` and `kr_comb_chest` (+ lid)
    exported and checked, waiting to install; `kr_sap_tap`, `kr_smoker`, `kr_coolant_coupling`, `kr_valve_cover`,
    `kr_cable_anchor` painted, finishes not started; `kr_wax_vat`'s second layout (prep_uv, no credits) was left to
    write its files, then gate, paint-over check, paint (10) and finish. Nothing paid pending. Its asks for after the
    installs (sizes changed for lane D: smoker 460 x 410 x 384, coupling 801 x 310 x 420, vat 584 x 288; flat backs
    162 / 131 / 88 behind the origins of honey tap, sap tap, valve cover; the anchor carries its cable to 2,528; D05
    binds `kr_comb_chest`; lane W merges the `wave 2 finished` block) go to Requests when they install.
  - Resume, in this order, when the orchestrator says so: `output/kore/P/resume/round_w2e.sh` (the orchestrator's
    durable copy, 2026-12-07, of `/tmp/claude-1000/s/286130397853/scratchpad/round_w2e.sh`) (or by hand: `cd level_generation/props/kr_structures_claude && P_GATE=2 tools/build_structures.sh
    models/hedges_rail.py && cd testfield && P_GATE=2 ./build.sh && P_GATE=2 ./capture.sh 150 && cd .. &&
    tools/wave2_sheet.sh && python3 tools/overlap_check.py kore/maps/firstleaf/gen.py && python3
    tools/overlap_check.py kore/maps/p1/gen.py`); then tell lane O to rebuild both decks (rail) and Firstleaf (wave
    2); then Next.
- 20:40 (stint 4): **W-9 check, build side: each lane-P breakable structure breaks as a model of its own.** The test
  field's w2b build (oymap 19:10 with Studio's `destructible:`) lists 20 destructibles in
  `output/kore/P/testfield/build/kr_pfield.scene.yml`, each bound (`target_kind: odm_bmodel`) to its own BModel named
  after its structure (20 distinct BModels of 20): the nine panes `<house>_pane1..9`, both thin hedges, the ice block,
  the six wax caps, the aqueduct pier (the sky panel was one by my test's mistake, fixed). So on Firstleaf every
  breakable of lane P's is already its own structure; lane O adds `destructible:` by those ids.
- 20:37 (stint 4): round w2b built the field (5 warnings) but the game refused it: the field's terrain weights must
  be 1,536 square at side 96 (`testfield/build.sh` wrote 1,024; fixed). From its warnings, fixed in the GLBs: the
  aqueduct module had one face under the surround running down into the moss band (removed); the gate house's lintel
  and parapet ends lay back to back with the towers' sides (they now run 16 into the towers). The fallen arch's
  "hidden, no event shows it" is lane O's to wire. Round w2c running (PID 2270329,
  `/tmp/claude-1000/s/286130397853/scratchpad/round_w2c.sh`, log `output/kore/P/testfield/round_w2c.log`).
- 20:30 (stint 4): round w2a's map build stopped at `oymap validate` (the capture then ran on the old 64 field, so
  its `wave2_*` shots are void): Studio refused the door spire's portal, "a face of kr_cbprop ... is a sliver: 0.00
  degrees". Cause: Studio joins coplanar faces of one texture whose pictures run on, and the frame and wall round a
  pointed arch's apex joined into a concave face whose split left a sliver. Fix: `lm.unjoin_halves()` shifts the
  right half's planar picture, so the halves never join (each convex alone); applied to the door spire, the First
  Tree's facade and frame, the Aviary's door. The field validates clean now (with a `_c5h` lock module in it).
  Round w2b (build, capture, `tools/wave2_sheet.sh`) running: `/tmp/claude-1000/s/286130397853/scratchpad/
  round_w2b.sh`, log `output/kore/P/testfield/round_w2b.log`. **Sub-worker P-I finished**: the five wave-2 items
  installed and bound (record `props/kr_items_claude/work/WAVE2_STATE.md`, sheet `output/kore/review/P/items_wave2.png`,
  10 credits, 4 Codex sessions).
- 20:20 (stint 4): **test field round w2a running** (`/tmp/claude-1000/s/286130397853/scratchpad/round_w2a.sh`, log
  `output/kore/P/testfield/round_w2a.log`): the field grew to side 96 (`testfield/gen.py`; tour offsets 48) with a
  wave-2 gallery east of x 62 (the First Tree at (78, 16), spires at y 40, the dome at (88, 42), a north-facing hull
  line at y 58 with the aqueduct module at 73, a Season Lock line at x 94 with its gate at y 72, wave 2's decorations
  on row y 90, blossom and willow by the spires) and nine `wave2_*` shots framed as first_v4/v5/v6/v7/v9/v10; every
  breakable structure of lane P's is given W-9's `destructible:` there (the check that each breaks as a model of its
  own). Also in the round: `kr_snow_column` with five flat flake layers across the column (lane T's "streaks from
  below": layers are face-on to a party looking up), `kr_specimen_tube` glow teal and dimmer (lane D's 19:00 note).
  `kore/tools/mini_deck.py` learnt the First Tree: an ethereal structure (the crown) is a flattened double cone in
  the air, the trunk a 4-cell bole (`TRUNKS`), `--exclude <id prefix>` leaves it out (D06's `_45_crown` copy).
  The overlap check on Firstleaf with every wave-2 structure the hook can place today: 262 models, 0 pairs.
- 20:15 (stint 4): **wave 2's structures built** (not yet in a map: the test field next):
  `models/first_tree.py` (`kr_first_tree_trunk` 569 faces: trunk, eight mossy roots sampled from Firstleaf's
  `heights.json` so they sink into the hill, Heartwood's pointed door 640 x 1,428 in a pale frame with a verdigris
  band, mesh `door`; `kr_first_tree_crown` 1,588 faces: limbs and seventeen leaf masses, 9,216 across, about 3,500
  to 6,400 over the hilltop, placed `ethereal` by the hook as `thing:lm_first_tree_crown`, the crown box decoration
  `thing:first_tree_crown` dropped); `models/wave2_structures.py`: `kr_apiary_spire` (360), `kr_apiary_spire_door`
  (406, door 820 south of its origin), `kr_wax_cap` (8; two a spire from the hook's `caps`), `kr_aqueduct` (328:
  arcade 1,280 deep, walk 1,152, west and east runs round the fall), `kr_aqueduct_pier` (42, the cracked bay, cells
  72.5 to 74.5), `kr_aqueduct_fallen` (25, hidden; the ramp), `kr_hull_wall_aqueduct` (117, the mouth centred),
  `kr_lock_wall` and `_c1` to `_c5`, `_c5h` (3,072 tall), `kr_lock_gate` (101; the culvert in its +x cell over the
  Lock stream's end) and `kr_lock_gate_door` (the leaves, a structure of their own), `kr_aviary_dome` (785, door mesh)
  and `_glass` (80). Registry rows in `kore_structures.py`; the hook: spires (`_2` or `variant: door` takes the door
  spire), wax caps, the lock wall by length in half cells, the gate and its leaves, the aqueduct with its module (only
  when a north module is centred on the fall: lane O's walls must split there, Requests), the dome's glazing.
  Texture requests of lane T (stand-ins automatic): `kr_ftbark` (kr_hwbark), `kr_ftleaf` (kr_hedgetp), `kr_cbspir`
  (kr_cbcell), `kr_lockgt` (kr_ghgate); `kr_ragate` is missing from the root (stand-in kr_rahatch). Also new rows
  (lane D's 19:40 and 19:45 asks): `kr_fungus_cap` (D06 landings), `kr_impeller` (D03, clip `spin`), boxes installed;
  their models and `kr_petal_storm` building (`setpieces/wave2_b.py`, `setpieces/petal_storm.py`).
- 19:45 (stint 4): **wave 2's names first, done**: eleven decoration rows with installed true-size boxes
  (`props/kr_structures_claude/wave2.py`, `tools/wave1_boxes.py --wave 2`; blocks between the `wave 2 names` markers
  of the three binding files): `kr_honey_tap`, `kr_sap_tap`, `kr_smoker`, `kr_wax_vat`, `kr_comb_chest`,
  `kr_coolant_coupling`, `kr_valve_cover`, `kr_cable_anchor` (kit), `kr_petal_storm` (structures), `kr_tree_blossom`,
  `kr_tree_willow` (trees); table under Done ("Wave 2 names"). Structures need no box: the hook swaps a shell only once
  its GLB exists in `out/`. Sub-workers launched: P-M (the eight kit rows; record `props/kr_kit_claude/work/
  WAVE2_STATE.md`, cap 200 credits), P-I (five wave-2 items; `props/kr_items_claude/work/WAVE2_STATE.md`, cap 50),
  P-T (blossom and willow; `props/kr_trees_claude/work/WAVE2_STATE.md`, no Meshy). Next: the First Tree.
- 21:15 (stint 4), the orchestrator's notes from lane O's round 2: (1) the terrace balustrade lowered to about 100
  (plinth 24, pierced band to 76, coping 100, posts 108; holes 112 x 32) with an invisible plane `kr_railblk` from
  the coping to 256 along its middle (post middle to post middle, so neighbours never overlap), the ramp's modules
  likewise (`models/hedges_rail.py`); rebuild and checks: round w2e (`/tmp/claude-1000/s/286130397853/scratchpad/
  round_w2e.sh`, log `output/kore/P/testfield/round_w2e.log`). (2) the door spire's sliver: fixed at 20:30 (out/ since
  then); round w2d's field build (21:06) validates every wave-2 structure with no lane-P warning. (3) the Season
  Lock's back-to-back faces: the gate's lintel (fixed, built in w2d) and the south hull run's end cap against the last
  lock module (the hook now counts the lock walls' lines as closers, `hook._closer`). (4) lane O told (Requests).
- 20:55 (stint 4), the orchestrator's note (lane W's after-ending script picks Moonflowers at night on both decks):
  wave 4's first names written early: **`kr_moonflower`** (224 x 224 x 160, a pale night-blooming clump, a faint glow
  in the blooms, walk-through) and **`kr_moonflower_picked`** (224 x 224 x 96, closed buds and leaves: the SetSprite
  literal after a pick), rows in `props/kr_trees_claude/binding.yml` between the `wave 4 names` markers, true-size
  boxes installed (`props/kr_structures_claude/wave4.py`; `tools/wave1_boxes.py --wave <n>` takes any wave now). The
  models are wave 4's (route T or B, a few hundred triangles of cards from the plant atlas).
- 20:45 (stint 4): round w2c captured on the grown field (sheet `output/kore/review/P/wave2_testfield.jpg`, eight
  pairs beside first_v4/v5/v6/v7/v9/v10, d06_v5, d05_v3). Read: the First Tree reads as the views' tree (trunk, roots,
  the pale-framed door between them, a broad crown) on lane T's stand-in bark and leaves; its limbs read as spikes
  under the crown and the crown's underside draws pale in the unbaked field; the spires stand as three comb cones (the
  stand-in comb picture is orange, the views' bone-white plates are lane T's `kr_cbspir`), the door block too dark;
  the aqueduct reads (arcades left and right of the mouth, the cracked bay, the mouth's dark recess) with low arches;
  the Season Lock reads (towers, the leaves, the walls); the dome reads; the petal storm's petals read huge and as a
  wall. Fixed for round w2d: thicker boughs and a lower top mass, the spire's door block in the comb picture, arches
  sprung at 560 to 960, the petal picture at 1:1 on two shells (reinstalled). P-T finished: **`kr_tree_blossom`**
  (2,973 / 1,295 / 496 / 2, 698 tall) and **`kr_tree_willow`** (2,963 / 1,264 / 484 / 2, 946 tall) installed and bound
  (record `props/kr_trees_claude/work/WAVE2_STATE.md`; sheets `output/kore/review/P/tree_blossom_sheet.png`,
  `tree_willow_sheet.png`); both stand in the field. Round w2d running (PID 2290364,
  `/tmp/claude-1000/s/286130397853/scratchpad/round_w2d.sh`, log `output/kore/P/testfield/round_w2d.log`: rebuild,
  build, capture, sheet, Firstleaf's overlap check).
- **19:35 (stint 4, session openyamm-37, wave 2)**: started. Order: names and sizes first (every wave-2 decoration
  row with a true-size box: `props/kr_structures_claude/wave2.py`, `tools/wave1_boxes.py --wave 2`); then the First
  Tree (trunk and crown as structures; the obelisk and the crown box retired by the hook), the spires with wax caps,
  the aqueduct (arcade, cracked pier, fallen ramp, `kr_hull_wall_aqueduct`), the Season Lock wall and gate (door
  leaves a structure of their own, hidden by event), the Aviary's dome, the Parterre's hedges (lane O's square
  rings on the existing panels), the halts (all seven are `kr_halt` already); blossom and willow; D03, D05, D06's
  props; the taps; the miniature from lane O's round 2; wave 2's items. Sub-workers as in stint 3 (gate 1 shared):
  P-M (kit props), P-I (items), P-T (trees).
- **19:25 (stint 3, stopping at a clean point: nothing running, nothing paid pending)**: wave 1's pieces are made,
  installed over their boxes and bound, except the Firstleaf miniature's plant trees and the snow column's look
  (lane T's picture). Main worker: the Rind (dish on an arch over the way, gate ring, frozen river, thick fins with lit
  edges and the door fin, pressure tank, ice spike), D01/D02/D04's Blender props (scan emitter, specimen tubes, index
  lamp, spray valve), the halt (lens canopy), lift house, ice block, both glasshouses (translucent glazing as its own
  structure, the small one's nine panes from the hook), the monorail (slender cream pylon, thin beam), the reworked
  terrace balustrade, signal and beacon lamps, green saplings, the snow column (thinner, slower, fainter), D04's plants
  (engine MM8 models), the Firstleaf miniature (from lane O's installed land, with rivers), the fault tags with T's
  toned plate and empty hints, lane C's hive copies. Sub-worker P-M: the kit (canister family with lid clips, scaled
  to rind_v5; urn and broken urn; basket and orchid bank with `sway`; dew basin; handcar; index console) and the
  Cradle's fifteen rows on the painted bed with the arm's `fold` and `water` clips: record
  `props/kr_kit_claude/work/WAVE1_STATE.md`. Sub-worker P-I: all 30 wave-1 item designs installed and bound:
  record `props/kr_items_claude/work/WAVE1_STATE.md`. Checks at the stop: the root's 93 Kore models pass
  `tools/lod_check.py` (0 bad references); overlap check 0 pairs on Firstleaf (228 models), kr_p1 (82), the test field
  (52); the test field builds with 1 warning (its terrain materials); final capture 19:21, decorations load; sheet
  `output/kore/review/P/wave1_testfield.jpg`, contact sheets `contact_rind.jpg`, `contact_kit_b.jpg`, `contact_d01.jpg`,
  P-M's `kit_<name>.jpg`, P-I's `items_wave1_*.png`.
- 19:10 (stint 3): `kr_halt`'s canopy is now a white lens 1,408 x 896 (rim 720 over the platform, crown 112 higher,
  opaque) on four legs curving in from the corners, as first_v2 and first_v6 paint it (145 faces); the test field
  builds clean (1 warning), capture `26-wave1_structures.png` 19:03; decorations load (no failure in the game log).
- 19:05 (stint 3), the orchestrator's read of Firstleaf round 1: (1) **monorail**: `kr_rail_pylon` is now a slender
  round cream column (80 across, root flaring to ~200, a curved tulip head 356 long along the beam, verdigris inlay and
  saddle) and `kr_rail_beam` a thin rounded rail 80 x 64 with a verdigris line (`setpieces/wave1_rail2.py`; cream =
  kr_racalm under a multiply tint); lane O already places both by name. (2) **terrace rail reworked** toward
  first_v1/v2: a plinth, a band pierced by elongated octagonal openings every 160, a wider coping with the mossy panel
  on top; posts and `_ns` twins as before; the ramp's modules a solid sloped parapet with the same coping
  (`models/hedges_rail.py`). Overlap check: test field 52, **kr_p1 82, Firstleaf 227 models: 0 pairs**; the field's
  Studio build 1 warning (terrain materials). (3) **saplings green**: species `sapling` is now the Cradle's young
  tree (forked trunk, leafy crown, broadleaf atlas) at 200 (built and installed 18:50; row height 200). (4) **snow
  column** thinner (512 at the foot), slower (60 and 40 a second) and fainter (tints 0.36 / 0.26). Captures 18:58.
  **Incident 18:50 to 18:59**: P-M's first `kr_planter_urn_broken` carried bad `openyamm_lods` on its LOD meshes and the
  engine refused Kore's whole decoration set (every Kore map drew no decoration models); I reinstalled the box, P-M
  fixed its cut (imported custom properties stripped) and reinstalled at 19:00; the root's 90 models pass the new
  `tools/lod_check.py`, which `tools/install.sh` and P-M's install now run before every install.
- 18:33 (stint 3), lane T's notes: (1) the fins' glowing edges are now slim prisms wrapped round the leading and the
  trailing edge (pale cyan-green, drawn from both sides), so they read from the front as rind_v6 paints them
  (capture `output/kore/P/testfield/captures/19-wave1_fin_door.png`, 18:31); (2) the specimen tubes' glow toned to a
  cool cyan-white (glow 0.45, ring 1.6; was 1.2 and 3.5); both reinstalled. (3) The petal relic: P-I rebuilds it from
  T's new icon. Sub-workers: P-I 29 of 30 wave-1 designs installed (the petal last); P-M installed the canister family
  (rescaled to rind_v5: loot and seed 432 high, stock 864), the urn, the basket with `sway`, the orchid bank (bed +
  blooms with `sway`); the console, the Cradle bed and rows, the dew basin and the handcar follow in its queue.
- 18:08 (stint 3): **the Firstleaf miniature is built and installed** from lane O's installed land (round 1e, 18:02):
  `kore/tools/mini_deck.py --heights kore/maps/firstleaf/heights.json --sketch kore/maps/firstleaf/sketch.yml --name
  kr_mini_first --out props/kr_structures_claude/export --walls 27.5 152.5 --sun 90 40 --palette
  props/kr_structures_claude/minis/firstleaf_palette.json` (11,518 triangles, 68,096 across and 8,160 tall at 1:1,
  227 blocks, picture 4,096 at 16.6 units a texel; `export/kr_mini_first_top.png`). Rows `kr_mini_first_0135` (9,193
  across, height 1,101.6), `kr_mini_first_45` and `_45_crown` (15,131 across, 1,813.1) now bind it (no longer the
  Kreegfall stand-in). `mini_deck.py` now also paints a sketch's liquid models (lane O's rivers, `up: z`): the
  Sluice, the Lilymere and the Lock stream show (18:12 reinstall). Not in it yet: plant-rule trees; the First Tree's
  blocks come with its wave-2 model. Rebuild it from each new install of Firstleaf (the same command).
- 18:2x (stint 3), lane D's five points (orchestrator's relay): (1) `kr_gate_ring`'s light softened to radius 640,
  colour (90, 140, 200) (was 1,370 at (150, 205, 255)): lane W's next build carries it, lane D rebakes the Rind.
  (2) D04's plants: five rows on the engine's MM8 3D models as they are (route R): `kr_palm` (mm8_deco_tree01, 1,536,
  radius 48), `kr_palm_s` (tree02, 896, radius 40), `kr_fern` (plant05, 256), `kr_bed_plant` (plant04, 224),
  `kr_bed_flowers` (plant21, 160); walk-through but the palms. (3) the basket's `sway` clip: asked of P-M (the orchid
  bank's `sway` is in its finish). (4) console and orchid bank: P-M's next. (5) **the dish reworked to lane D's 14:25
  ask**: two piers straddle an arch 2,048 wide (1,472 at its crown) over the cleared way to the hatch, everything above
  384 higher (4,435 tall; proxy: piers and a bridge from 1,152); installed. What lane D saw (a hung box, flat fins) is
  its own placement: `deco:dish` still hangs 1,024 up at facing 0 and the fins face 0 (their fronts to the wall), the
  middle one the plain fin lifted 768. The canisters: P-M scales its lying capsule to rind_v5's size by the rows
  (loot and seed 1.5x, stock 3x); `kr_ice_case` follows at 1.5x (768 x 576 x 522).
- 17:27 (stint 3): **round 2 captured** (17:22, `output/kore/P/testfield/captures/16-` to `26-wave1_*`; sheet
  `output/kore/review/P/wave1_testfield.jpg` refreshed; contact sheets `contact_rind.jpg`, `contact_kit_b.jpg`,
  `contact_d01.jpg`): the glasshouses now draw clear glass in white iron ribs over the green dado (D04's gable beside
  first_v3), the fins are thick horns with the door fin's portal, nothing flickers. The pressure tank's body moved to
  bone alloy (`kr_rawall`), its dome stays frosted (reinstall queued). Whole round: `tools/wave1_round.sh`.
- 17:16 (stint 3): **round 2 built clean**: the structures with the glazing split (`kr_glasshouse_s` frame 365 +
  `_s_glass` 72; `kr_glasshouse_l` frame 758 + door + `_l_glass` 157; corner piers on the dado), the fins thick
  (2,566 x 768 x 5,120: front 576 proud of the wall line at the foot; the door fin's portal block, 665 proud),
  `kr_pressure_tank` and `kr_ice_spike` installed, the fault tags reinstalled with lane T's toned plate. Overlap check:
  test field 52 models, **Firstleaf 225 models (with the `_glass` structures): 0 pairs**; the test field's Studio build:
  1 warning (its terrain materials), **no faces in one plane, no slivers, no back-to-back faces**. Lane O: rebuild
  Firstleaf with `out/` as it is now (the glazing structures appear). Capture running.
- 16:45 (stint 3): queued (Kore's slots are full; tools/heavy.sh needs cap + 24 GB free): the fault tag's five GLBs
  re-exported with lane T's toned plate (`art/ui/fault_tag/fault_tag_base.png`, albedo 138) and reinstalled
  (`setpieces/fault_tag.py`, `tools/install.sh kr_fault_tag kr_fault_tag_stake128 kr_fault_tag_stake160
  kr_fault_tag_hung kr_fault_tag_slab`; `_15` and `_20` are rows of `kr_fault_tag.glb`); round 2 (structures with the
  glazing split, fins, tank, spike; field; capture; sheets: `props/kr_structures_claude/tools/wave1_round.sh`).
  Lane P's tiny Blender scripts (structures, set pieces, looks) now run at a hard cap of 4 GB. Sub-worker P-M hit its
  turn limit at 16:35 with its own queue (`props/kr_kit_claude/work/queue_1.sh`, cap 8) running; resumed to finish,
  install and bind. Wave 2 note: D06's crown shells take lane T's `art/textures/structures/petal_storm.png`.
- 16:25 (stint 3): **the hook is clean for Firstleaf** (orchestrator's first task): `tools/overlap_check.py
  kore/maps/firstleaf/gen.py`: **223 models, 0 pairs with faces in one plane** (kr_p1 82, test field 50: 0). Changes:
  (1) the hook places a glasshouse's `_glass` structure only once its GLB exists (they are not built yet: the rebuild
  waits for a Kore slot), else the house alone, as before; (2) the small house's breakable panes sit 3 inside the wall
  plane, out of the eave purlins' plane; (3) the check reads the map's own models (lane O's water) from the project
  and skips models placed in map coordinates. The GLBs in `out/` are those of 14:47: the gable slivers, the ribs and
  purlins in one plane and the lift canopy's back-to-back face (lane O's report, from an earlier set) are fixed there;
  Studio's own build of them leaves 4 pairs of dado-top faces in one plane at each glasshouse's corners (a warning),
  fixed with the glazing split in the queued rebuild. Lane O: rebuild Firstleaf with `out/` as it is now.
- 16:08 (stint 3): **test field round 1 captured** (16:00, `output/kore/P/testfield/captures/16-` to `26-wave1_*`;
  sheet `output/kore/review/P/wave1_testfield.jpg`, eight pairs beside rind_v4, rind_v6, r01, d02_v2, d01_v2,
  first_v6, first_v3): the dish and its tunnel, gate ring, frozen river, fin door, tubes, lamps (lit), halt, ice block,
  lift house and glasshouses stand and read; no dashed hedge tops up close. Seen and changed: the glasshouses' glazing
  drew opaque: the glazing is now its own GLB (`kr_glasshouse_s_glass`, `_l_glass`) that the hook places as a second
  structure `<id>_glass` with `translucent: true` (Studio's see-through faces are per structure); the breakable
  panes and the ice block are `translucent: true` too. Round 2 (rebuild, field, capture, sheet) running. Contact sheets
  `output/kore/review/P/contact_rind.jpg`, `contact_kit_b.jpg` (`tools/contact.py`).
- 15:52 (stint 3): wave-1 structures built (`models/wave1_structures.py`; faces: ice block 25, lift house 30, halt 93,
  small glasshouse 345 + 72 panes, D04's 738 + 157 + door) and in the test field's gallery (`testfield/gen.py`
  WAVE1_*; the hook adds the small house's nine panes); the field builds. Fixed after its warnings: the gable rib's
  slivers, ribs and purlins in one plane, the lift canopy back to back with the wall (built); the purlins in the panes'
  plane and the dado corners (script changed, rebuild queued). Lane D's asks: `kr_pressure_tank` and `kr_ice_spike`
  (sizes settled by the orchestrator) written, build queued; the fins thickened to the view's flared horns
  (hexagonal section 768 deep at the foot, the door fin with a portal block), build queued; the Firstleaf miniature
  rows bound to the stand-in mesh. Fault tag hints empty. P-I's ask: lane P's gate queues first come first served.
  **Blocked since 15:31**: every heavy job waits inside `tools/heavy.sh`, whose swap rule (swap at most half used)
  fails: swap 65.8 of 131 GB, spread over the machine. The capture `krp_field_153147` holds Kore slot 1 while it waits.
- 14:50 (stint 3): the fault tag rows' hints are empty (the orchestrator's ruling after lane W's `w0_tag_hover`): all
  seven `kr_fault_tag*` rows in `props/kr_structures_claude/binding.yml`; lane W's next build carries them. Lane W
  numbered the 37 wave-1 rows, wrote the SetSprite twins and merged the items binding (root 14:06): those requests are
  closed. Lane P's heavy gate split (14:35): the sub-workers share gate 1, the main worker keeps gate 2.
- 14:09 (stint 3): **the Rind's set pieces and eight kit props finished and installed** (route B, no Meshy):
  `setpieces/wave1_rind3.py`: `kr_antenna_dish` (podium and drum against the west wall with a walk-through tunnel
  896 wide, 960 at its crown, to the Lock's hatch; bowl 4,096 across tilted 50 degrees; 4,051 tall; collision by the
  proxy `kr_antenna_dish_collision.glb`), `kr_radiator_fin` (edge glow now the view's pale green) and the new row
  `kr_radiator_fin_door` (a round-headed tunnel 896 x 1,024 through its foot to D03's door), `kr_gate_ring` (alloy
  ring 1,280 across on stepped feet, its inner band of light; Blender, so the inventory's 15 credits are not spent),
  `kr_spill_arch` (a frozen wave over the canyon, tunnel 1,024 x 1,280). `setpieces/wave1_kit_b.py`:
  `kr_scan_emitter`, `kr_specimen_tube` (+`_broken`), `kr_index_lamp`, `kr_spray_valve`, `kr_signal_lamp`,
  `kr_beacon_lamp` (+`_lit`); their rows moved from the kit's binding block to `kr_structures_claude/binding.yml`.
  Looks: `output/kore/P/previews/look_<name>.png`, `look_kit_b_grid.png` (`tools/look.sh`).
  **Hedge dashed lines (orchestrator, from lane O's round 3d): cause found and fixed in the GLBs**: lane T's
  `kr_hedgewl` is fully transparent in its top tenth and ragged to a fifth (opaque from z 301), so the flat top at 352
  floated over the leaves and, edge-on, read as a dark line with sky under it; tops now 296 (`_ns` 288), the thin
  hedge 272 (`_ns` 264). Rebuild queued. Also asked of lane T: colour under the transparent texels (x4 pink, x2 black)
  tints the crests at distance.
  In progress: the wave-1 structures (`models/wave1_structures.py`: ice block, lift house, halt, both glasshouses with
  pane meshes, the pane; the hook adds a small house's nine panes), the test field's wave-1 gallery (`testfield/gen.py`
  `WAVE1_*`, eleven new tour shots).
- 13:40 (stint 3, wave 1 pieces): lane C's static Hung Hive copies installed and bound (orchestrator's note):
  `kr_hung_hive` (101 x 94 x 160, origin at the bottom tip: place it 160 under the hang point; tag 64 under the tip)
  and `kr_hung_hive_fallen` (131 x 159 x 112, origin on the floor), rows in a hand-written wave 2 block of
  `props/kr_structures_claude/binding.yml`; sources `assets_source/worlds/kore/models/kr_hung_hive*.glb`. Installs now
  cook with lane E's `output/kore/bin/openyamm_model_texture_cook` (`--cooker` landed: `tools/install.sh`,
  `cradle/install.sh`, the trees' `common.install_args`).
- 14:15 (stint 2, stopping at a clean point: nothing running, nothing paid): from lane O's round 3 (13:15, built
  after the rail fix: **0 faces in one plane**): (a) the hedges' two leaning fringe faces are gone (seen edge-on they
  broke into dashed lines over the tops, `O/p1/views/r3/07-p1_station_d.png`): 5 faces a panel; (b) Firstleaf's hook
  `kore/maps/firstleaf/landmarks_p.py` is written; the Season Lock wall, its gate house and the north module over the
  aqueduct's mouth stay lane O's shells until wave 2; (c) for Firstleaf's corners the west and east walls take
  `kr_hull_wall_ns` / `_c1_ns` to `_c5_ns` (every ledge 4 lower, the foot unchanged): the overlap check on Firstleaf's
  `walls()` went from 2 corner pairs to **0 of 138 models**, kr_p1 stays 0 of 82; the test field builds clean.
  Second batch of set pieces installed (`setpieces/wave1_rind2.py`): `kr_radiator_fin` (r03's swept fin, 2,560 base,
  glowing leading edge), `kr_antenna_mast` / `_m` / `_s` (cyan pulsing tip), `kr_typebed_plate`, `kr_door_lamp`.
  Sheet `output/kore/review/P/wave1_pieces_game.jpg` refreshed (three pairs).
- 13:55 (stint 2): first finished wave-1 pieces, installed over their boxes and seen in the test field:
  `kr_tree_sapling` (tree pipeline, species `sapling`: the blossom at 233, 2,917 / 1,295 / 496 / 4 triangles,
  under-crown check clean; its row moved to `kr_trees_claude/binding.yml`), and route B's
  `setpieces/wave1_rind.py`: `kr_icicle`, `kr_ice_shelf`, `kr_ice_blister`, `kr_ice_case` (lane T's `kr_raice`,
  alpha-blended, translucency 0.4) and `kr_rail_pylon`, `kr_rail_beam` (lane T's `kr_rawall` / `kr_ratrim`).
  Sheet `output/kore/review/P/wave1_pieces_game.jpg` (p03 and r04 beside the field). `wave1.FINISHED` lists the
  rows no longer boxes.
- 13:35 (stint 2): **wave 1's names first, done**: 37 decoration rows with installed true-size boxes (the Rind's
  set pieces and ice, the monorail's pylon and beam, the three Firstleaf miniature rows, the kit's props for halts,
  wells, canisters, D01, D02, D04 and the door lamp, `kr_tree_sapling`) and six structure boxes with registry rows
  and a generic hook rule (`kr_halt`, `kr_glasshouse_s`/`_l`/`_pane`, `kr_ice_block`, `kr_lift_door_frame`). Table
  under Done ("Wave 1 names").
- 13:20 (stint 2): lane T's three changes taken: (1) the rail's invisible plane is `kr_railblk` (was
  `kr_railblock`, over a face name's ten characters): every rail GLB re-exported; (2) the fault tag's five GLBs
  re-exported with `art/ui/fault_tag/fault_tag_base.png` and `fault_tag_emit.png` (read in place,
  `setpieces/_sp.KORE_ART`) and installed; (3) `kr_snow_column` re-exported with
  `art/textures/structures/snow_column.png` (five repeats round the outer shell, four round the inner) and installed.
  The overlap check on kr_p1 stays at 0.
- 13:15 (stint 2): **rail overlaps fixed** (lane O's kr_p1 round 2: 20 pairs of faces in one plane between rail
  modules). New modules: each `kr_terrace_rail_l<length>` (256 to 1,536, every 64; `kr_terrace_rail` = the 1,536)
  has its post at its start and open bars that end inside the next post; `_ns` twins (bars 8 lower) on north-south
  lines, so bars meeting in a corner never share a plane; `kr_terrace_rail_post` closes a run unless another post
  stands within 0.3 cells; the ramp's `kr_terrace_rail_s<drop>` (now also `s0`, and `_ns`) likewise, all pointing
  downhill. The hook places every rail shell of a map together (`hook._rails_all`). Checked: my new
  `props/kr_structures_claude/tools/overlap_check.py kore/maps/p1/gen.py` (the hook on lane O's own shells, Studio's
  placement, every pair of GLBs): **82 models, 0 pairs in one plane** (a positive control finds an overlap); the test
  field (with a rail corner added) builds with 1 warning (terrain materials, as before). Lane O: rebuild kr_p1 with the
  hook as it is now (Requests).
- 13:12 (stint 2): **the Cradle's fifteen rows have real trees**, installed and bound (heights changed: ripe/bare
  648, young 418; lane W's 13:07 build already carries them). Five tree-pipeline species
  (`props/kr_trees_claude/species/cradle_grown`, `_young`, `_sapling`, `_type_grown`, `_type_young`: broadleaf limbs
  thickened and twisted at 560; a slender young tree at 330; a 130 sapling; the type trees pale silver-green from the
  blossom atlas's white cells), stood on the bed by `props/kr_kit_claude/cradle/compose.py` (bed, arm and fruit added
  to every level of the tree's LOD chain; four fruit on the crown's lamp side from `anchors.json`). Triangles a level
  (ripe): 3,438 / 1,906 / 1,113 / 622. Sheet `output/kore/review/P/cradle_trees_game.jpg` (p01 and f01 beside the test
  field). Lane T's structure pictures are in the package now (the hull wall and hedges show them).
- 2026-12-05 13:0x (session openyamm-37, stint 2): **the broadleaf reads as leaves in the game**: the orchestrator's
  "smooth light-green balls" (the Cradle frame, the hull-wall frame) were the **Cradle rows' first-version trees**
  (`kr_cradle_ripe_*`, Blender icospheres in flat colour, `props/kr_kit_claude/cradle/build_cradle.py`), placed in
  front of the hull wall and along the Cradle rows; the five real `kr_tree_broadleaf` stand at x 40-52 in the test
  field. New close-up captures `output/kore/P/testfield/captures/11-broadleaf_near.png`, `12-broadleaf_mid.png` and
  the sheet `output/kore/review/P/tree_broadleaf_game.jpg` (Blender LOD0 beside the game, near and mid). Nothing to
  fix in the tree for P9/P10. Fixing what was seen: the Cradle rows get real trees from the tree pipeline (next).
- 2026-12-05 12:50 (session openyamm-37, wave 0, stint 1): **every wave-0 task of the lane is done** (Done below):
  slice 0's structures (measured in the test field, swapped in by the hook, on lane T's placeholder textures since
  12:30), the fault tag rows, the Fall's panel and snow column, the crown box, the cypress and the 3,000-triangle
  broadleaf installed, `mini_deck.py` and `kr_mini_standin`, the Cradle's fifteen rows for `w0`, species files and
  first sheets for blossom, willow and poplar, the four projects, the test field, both Meshy workspaces claimed.
- 12:48: after lane W's `kore_data.lua` fix the test field built, loaded and was captured again: the terrace shelf
  stands, the hull modules over it keep one top (the hook's `shell_top`/`gz` raise works), the review sheet is
  refreshed. Stopped at a clean point: nothing running, nothing paid.
- Binaries: lane E's `output/kore/bin/oymap` and `openyamm` (baseline build 11:41). Installs still use
  `tools/install_model.py`'s default cooker in `build/` (plan rule 6 allows it until `--cooker`).

## Done

### Wave 2 structures (stint 4): route S, `props/kr_structures_claude/out/`, swapped in by the hook

Built by `models/first_tree.py` and `models/wave2_structures.py` (`tools/build_structures.sh <script>`); rows in
`kore_structures.py`; previews `output/kore/P/previews/texlook_<name>.png` (`tools/texlook.sh`, lane T's pictures on
the faces). Faces before Studio's joining. Frame: front (door, deck side) toward the turn's south.

| GLB (shell id) | Size | Faces | Use and placing |
| --- | --- | ---: | --- |
| `kr_first_tree_trunk` (`thing:lm_first_tree`) | trunk 2,048 at its foot, 4,240 tall; roots to about 5,900 across, down the hill | 569 | origin the trunk's middle on the hilltop (raise from the GLB's lowest point, `raise_='land'`); the door (mesh `door`, 640 x 1,428 pointed leaf) 728 south of it; solid |
| `kr_first_tree_crown` (`<id>_crown`, ethereal) | 9,216 across, about 3,500 to 6,400 over the hilltop | 1,588 (three meshes) | the same origin; the crown box decoration `thing:first_tree_crown` is dropped |
| `kr_apiary_spire`, `kr_apiary_spire_door` (`thing:lm_apiary_spire_<n>`) | 1,280 / 1,600 across, 3,584 tall | 360 / 406 | origin the spire's middle; `_2` or `variant: door` takes the door spire, its door 820 south of the origin |
| `kr_wax_cap` (`<spire id>_cap1`, `_cap2`) | hexagon 320 across, 48 proud | 8 | breakable (80); on the drum facets at -60 and -120 degrees, middle 360 up |
| `kr_aqueduct` (`thing:lm_aqueduct`) | runs from -4,096 to -1,024 and 1,024 to 6,144 along the wall, 1,280 deep, walk 1,152 | 283 | origin the fall's foot on the face line; added with the centred aqueduct module |
| `kr_aqueduct_pier` / `_fallen` | the bay 2,048 to 3,072 (cells 72.5 to 74.5 on Firstleaf) / its slab from 3,584 out up to the walk | 33 / 25 | breakable (400) / `hidden: true`, shown when the pier breaks |
| `kr_hull_wall_aqueduct` | the hull module, mouth 1,280 x 1,024 at its middle, sill 1,472 | 117 | for a north module with `variant: aqueduct` centred on the fall (gen.AQUEDUCT) |
| `kr_lock_wall`, `_c1` to `_c5`, `_c5h` (`thing:lock_wall_*`) | 3,072 (or 512 to 2,816) long, 3,072 tall, body 768 behind the face | 29 to 92 | foot at the shell's top less 3,072 |
| `kr_lock_gate` (`thing:lm_lock_gate`), `kr_lock_gate_door` (`<id>_door`) | gate house 3,072 along the wall, towers to 3,584; leaves 2,048 x 2,048 | 101 / 3 | the gate at its middle, the culvert in its +x (south on Firstleaf) cell; the leaves carry the shell's click and words, hidden by an event after Spring's Almanac |
| `kr_aviary_dome` (`thing:lm_aviary_dome`), `_glass` (`<id>_glass`, translucent) | 5,120 across, 3,840 tall (lantern 3,960) | 785 / 80 | origin the dome's middle; sealed door (mesh `door`) toward the turn's south |

### Wave 2 names, first day (19:45, stint 4): rows and true-size boxes

Rows in each project's `binding.yml` between the `wave 2 names` markers (from `props/kr_structures_claude/wave2.py`);
box GLBs installed under each name (origin bottom centre, front glTF +Z with a dark plate). `proposed` = lane P's size.

| Row | Box w x d x h | Collision | Light | Use |
| --- | --- | --- | --- | --- |
| `kr_honey_tap` | 320 x 256 x 448 | radius 128 | 384 (255, 196, 96) | honey tap: D05 Wax works; Firstleaf at each Apiary spire's foot; Lastleaf the Byre's yard (proposed) |
| `kr_sap_tap` | 288 x 224 x 416 | radius 112 | 384 (240, 172, 72) | sap tap: D06 Root gallery and Sap cistern; Firstleaf beside Heartwood's door; back flat (proposed) |
| `kr_smoker` | 256 x 256 x 512 | radius 96 | | D05 dance floor, three (proposed) |
| `kr_wax_vat` | 640 x 640 x 512 | radius 288 | | D05 Wax works, three (lane D's ask; proposed) |
| `kr_comb_chest` | 384 x 256 x 288 | radius 128 | | D05's chest: kr_canister's mesh and lid, a wax-and-comb paint; bind at 1.5x as kr_canister |
| `kr_coolant_coupling` | 768 x 768 x 1,024 | radius 256 | | D03 Fin crown, four near the corners (600 hit points, tag tied; proposed) |
| `kr_valve_cover` | 384 x 160 x 384 | none | | D03 room 2, two, back on the wall (80, tag tied; proposed) |
| `kr_cable_anchor` | 448 x 448 x 2,560 | radius 192 | | D06 crown, four (500, tag tied): anchor block 512 tall, its cable rising 2,560 (proposed) |
| `kr_petal_storm` | 5,632 x 5,632 x 2,560 | none | | D06 crown: scrolling petal shells round the 4,608 bough platform (lane T's petal_storm.png); unlit |
| `kr_tree_blossom` | 760 x 760 x 700 | radius 80 | | Blossom Orchards, 241 |
| `kr_tree_willow` | 900 x 900 x 960 | radius 96 | | River Meads' banks, 71 |

### Wave 1 pieces finished (stint 3), installed over their boxes and bound

Route B (Blender, no Meshy), `props/kr_structures_claude/setpieces/wave1_rind3.py` and `wave1_kit_b.py`; installed by
`tools/install.sh <name>` (winding 0, lane E's cooker) into `output/kore/root/worlds/kore/models/`; rows in
`props/kr_structures_claude/binding.yml`. Looks `output/kore/P/previews/look_<name>.png`; test-field sheet
`output/kore/review/P/wave1_testfield.jpg` (`tools/wave1_sheet.sh`). Facings in lane D's gen.py terms (facing =
direction - 90): front toward +x is 270, toward -y is 180.

| Row | Size w x d x h | Collision | Light | Use and placing |
| --- | --- | --- | --- | --- |
| `kr_antenna_dish` | 4,096 x 3,280 x 4,435 | proxy `kr_antenna_dish_collision.glb` (piers, bridge from 1,152, column) | | R00 room 6: origin 2,048 in front of the west wall, back 48 off it, on the floor, facing +x (270); two piers straddle an arch 2,048 wide (1,472 at its crown) over the cleared way to the Lock's hatch; cyan ring round it |
| `kr_radiator_fin` | 2,566 x 768 x 5,120 | model | (emissive green edge) | R00 room 8: back face on the wall line (192 behind the origin), its foot 576 proud in front; facing -y (180) |
| `kr_radiator_fin_door` | 2,566 x 857 x 5,120 | model | (emissive) | the middle fin: a portal block 1,152 wide and 665 proud at its foot, a round-headed tunnel 896 x 1,024 through it at x 0 to D03's door, cyan ring |
| `kr_gate_ring` | 1,920 x 596 x 1,360 | model | 1,370 (150, 205, 255) | R00 room 1 on the Dock's pad, facing +x (270): ring 1,280 across, opening 896 |
| `kr_spill_arch` | 1,574 x 932 x 2,673 | none | | R00 room 9: a frozen wave across the canyon, tunnel 1,024 x 1,280, feet into the canyon walls |
| `kr_scan_emitter` | 224 x 192 x 188 | none | (emissive lens) | D01: on the floor, back on the wall, lens 112 up |
| `kr_specimen_tube`, `_broken` | 320 x 320 x 768 | radius 128 | (emissive ring and glow) | D02: plinth, glass tube with a specimen, frosted cap on three posts; the broken row shattered, empty |
| `kr_index_lamp` | 192 x 108 x 256 | none | (emissive lens) | D02: back plate on a drawer bank |
| `kr_spray_valve` | 192 x 126 x 138 | none | | D04 (and D07): pipe on two wall brackets, valve, brass wheel to the front; back on the wall |
| `kr_signal_lamp` | 111 x 111 x 640 | radius 48 | 640 cyan | a halt's lamp post with a caged cyan globe |
| `kr_beacon_lamp`, `_lit` | 237 x 237 x 768 | radius 96 | `_lit`: 1,024 gold | the beacon: column and lantern; dark glass, lit gold glass (SetSprite pair) |
| `kr_hung_hive`, `_fallen` | 101 x 94 x 160; 131 x 159 x 112 | none | (emissive glow) | D05 (wave 2), lane C's static copies: place the hung one 160 under its hang point |
| `kr_pressure_tank` | 256 x 256 x 256 | radius 112 | (emissive cyan gauge) | D01 (lane D's request, size settled by the orchestrator): a low domed frosted tank, the gauge on its front; four across the Pressure hall as cover |
| `kr_ice_spike` | 192 x 192 x 768 | none | | D01's Pressure hall: a great clear spike hung from the rail between the turrets; origin at its tip: place it 768 under the hang point (tips at 960), `kr_fault_tag_hung` 192 under the tip |
| `kr_mini_first_0135`, `_45`, `_45_crown` | 9,193 / 15,131 / 15,131 across | none | unlit | Firstleaf's miniature (`kr_mini_first.glb`, from lane O's installed land), heights 1,101.6 / 1,813.1; facing south |

### Wave 1 names, first day (13:35, stint 2): rows and true-size boxes

Every wave-1 decoration has its row in its project's `binding.yml` (block between the `wave 1 names` markers,
written by `props/kr_structures_claude/tools/wave1_boxes.py` from `wave1.py`) and a box GLB installed under its
name (`boxes/`; origin bottom centre, front glTF +Z with a dark plate). Lane W numbers them on its next build.
Sizes w x d x h (map units); `proposed` = lane P's size where the baseline gives none (ask while it is a box).

| Row | Box w x d x h | Collision | Light | Use |
| --- | --- | --- | --- | --- |
| `kr_gate_ring` | 800 x 800 x 768 | model | 1370 | R00 room 1, on the Dock's pad; Hesper's gate geometry, Kore's paint (proposed: its proportions) |
| `kr_antenna_mast` | 256 x 256 x 3,072 | radius 96 |  | R00 room 6: 24 masts 1,536 to 3,072 tall (rows _m 2,304 and _s 1,536 below) |
| `kr_antenna_mast_m` | 192 x 192 x 2,304 | radius 72 |  | the mast at 0.75 |
| `kr_antenna_mast_s` | 128 x 128 x 1,536 | radius 48 |  | the mast at 0.5 |
| `kr_antenna_dish` | 4,096 x 4,096 x 2,304 | model |  | R00 room 6: the dish 4,096 across over the Lock's hatch (height proposed: the bowl on its yoke) |
| `kr_radiator_fin` | 1,536 x 256 x 5,120 | model |  | R00 room 8: fins 5,120 tall glowing along their edges; the middle one frames D03's door at its foot (width and thickness proposed) |
| `kr_spill_arch` | 1,536 x 768 x 2,560 | none |  | R00 room 9: the frozen river's arch over the 1,024-wide Spill canyon, translucent ice, no collision (proposed: a span of 1,536 from the canyon floor to the ridges' 2,560) |
| `kr_ice_shelf` | 768 x 384 x 256 | model |  | R00: ice shelf over a leak (8, 150 hit points, tag tied); hung from the ridge: origin at its bottom |
| `kr_icicle` | 96 x 96 x 320 | none |  | R00 and D01: icicle (40 hit points, tag hung), hung at 640: origin at its tip, place it 320 under the hang point |
| `kr_ice_blister` | 768 x 768 x 320 | model |  | R00 room 6: a dome of clear ice 768 across and 320 high with a Rime Walker inside (100 hit points) |
| `kr_ice_case` | 512 x 384 x 352 | model |  | R00 room 7: the ice round loot canisters 6 and 7 (150 hit points; sized over kr_canister) |
| `kr_typebed_plate` | 160 x 32 x 160 | none |  | cradles.md 5: the type bed's brass plate on its post, for beds whose type tree is not planted |
| `kr_rail_pylon` | 192 x 192 x 768 | radius 96 |  | outdoor.yml monorail: a pylon 768 tall every two cells, collides as a cylinder (radius 96) |
| `kr_rail_beam` | 1,024 x 128 x 96 | none |  | outdoor.yml monorail: the beam, 1,024 long, out of reach on the pylons (place its foot 768 up) |
| `kr_mini_first_0135` | 9,193 x 9,193 x 1,210 | none |  | the Great Skylight (kr_rind.blv): Firstleaf at 0.135, 68,096 across (box height: the First Tree's crown top) |
| `kr_mini_first_45` | 15,132 x 15,132 x 1,991 | none |  | D01's window: Firstleaf at 1:4.5 |
| `kr_mini_first_45_crown` | 15,132 x 15,132 x 1,138 | none |  | D06's crown: 1:4.5 without the First Tree's blocks (box height: the walls' top) |
| `kr_handcar` | 768 x 384 x 320 | radius 160 |  | environment.yml handcar: one at each halt, the click (proposed size: a two-seat cart on the rail) |
| `kr_signal_lamp` | 128 x 128 x 640 | radius 48 | 640 | a halt's signal lamp (p03, p05); a lamp carries a light (H-114) |
| `kr_beacon_lamp` | 256 x 256 x 768 | radius 96 |  | environment.yml beacons: unlit until the party first reaches its deck (Firstleaf beside the lift door, Lastleaf beside the Lock halt) |
| `kr_beacon_lamp_lit` | 256 x 256 x 768 | radius 96 | 1024 | the lit row of the same mesh (SetSprite literal) |
| `kr_canister` | 384 x 256 x 288 | radius 128 |  | environment.yml canister: Kore's chest, lid part with clips open/close (proposed size) |
| `kr_canister_stock` | 384 x 256 x 288 | radius 128 |  | the frosted second paint: the six Drift canisters that hold stock |
| `kr_seed_canister` | 384 x 256 x 288 | radius 128 |  | the Terrace halt's seed canister (lane O's SITE_MODELS name): kr_canister's model |
| `kr_dew_basin` | 384 x 384 x 224 | radius 160 | 384 | environment.yml wells: dew basin (five); a well carries a light (H-114) |
| `kr_scan_emitter` | 192 x 96 x 128 | none |  | D01: scan-bar emitter on the wall (60 hit points, tag tied): its back on the wall |
| `kr_specimen_tube` | 320 x 320 x 768 | radius 128 |  | D02: twelve tubes on plinths 640 apart (40 hit points, tag pane), glass translucent |
| `kr_specimen_tube_broken` | 320 x 320 x 768 | radius 128 |  | the broken row (SetSprite when the first breaks) |
| `kr_index_lamp` | 192 x 128 x 256 | none |  | D02: one on each of the four drawer banks (400 hit points, tag tied): its back on the bank |
| `kr_index_console` | 768 x 384 x 352 | radius 192 |  | D02: the console and manifest desk (proposed size) |
| `kr_orchid_bank` | 768 x 768 x 512 | none |  | D04: four banks of white orchids 768 across to hide in (400 hit points, tag tied, a sway clip) |
| `kr_planter_urn` | 256 x 256 x 320 | radius 112 |  | D04: planter urn (40 hit points, tag tied) |
| `kr_planter_urn_broken` | 256 x 256 x 320 | radius 112 |  | the broken row |
| `kr_hanging_basket` | 256 x 256 x 384 | none |  | D04-1: hung baskets: origin at the basket's bottom, place it 384 under the hang point |
| `kr_spray_valve` | 192 x 128 x 192 | none |  | D04: spray pipe valve (80 hit points, tag tied; also D07's sprinkler valve) |
| `kr_door_lamp` | 96 x 64 x 160 | none | 512 | lane W, revision 4: small wall lamp with a cyan lens and its own light, beside doors (the Rind's three hatches in wave 1): its back on the wall, origin at its bottom |
| `kr_tree_sapling` | 240 x 240 x 233 | radius 32 |  | P_INVENTORY.md 4: the blossom tree at a third of its height (85 placed) |

Structures (route S, boxes in `out/`, rows `thing:lm_<name>` in `kore_structures.py`; the hook swaps a shell
`thing:lm_<name>` or `thing:lm_<name>_<n>` with an `at` and `turn` for the GLB, origin at `at`, door toward the
turn's south):

| GLB | Box w x d x h | Raise | Use |
| --- | --- | --- | --- |
| `kr_halt` | 1,536 x 1,024 x 768 | -64 | outdoor.yml monorail: a platform 1,536 by 1,024 at ground level with its canopy (shade from the Regard); the signal lamp and handcar are decorations |
| `kr_glasshouse_s` | 3,072 x 1,536 x 1,536 | -64 | Nursery Rows: two small glasshouses 3,072 by 1,536; iron frame and a pane mesh (height proposed) |
| `kr_glasshouse_l` | 6,144 x 3,072 x 2,560 | -64 | D04's glasshouse with its door mesh, facing -y (size proposed: twice the small one) |
| `kr_glasshouse_pane` | 512 x 32 x 512 | 0 | one breakable pane (30 hit points), 18 placed on the two small houses |
| `kr_ice_block` | 640 x 640 x 512 | -32 | the ice round the Fall's canister (150 hit points) |
| `kr_lift_door_frame` | 1,536 x 384 x 1,792 | -64 | the Arrival Terrace's lift door frame in the hull wall (proposed: a door 768 wide and 1,280 tall) |

### For lane O (and D): structures, route S (`props/kr_structures_claude/out/`, swapped in by the hook)

| Name (GLB) | Size, map units | Faces before joining | Materials (lane T's names) | Use |
| --- | --- | ---: | --- | --- |
Faces are Studio's after its joining (the test field's build); every one within its budget.

| Name (GLB) | Size, map units | Faces | Materials (lane T's names, frozen) | Use |
| --- | --- | ---: | --- | --- |
| `kr_hull_wall` | 3,072 long, 4,096 tall, body 384 behind the face, plinth 64 and cornice 96 in front; skirt 512 | 33 | `kr_hullpn`, `kr_hullms` (moss, lower third), `kr_hulltr`; `kr_pivot` (placing face, mapped invisible and untouchable) | the deck walls: face on the wall line, facing the deck |
| `kr_hull_wall_c1` to `_c5` | the same, 1 to 5 cells long | under 33 | as above | the short module that closes a line (a face line of 125 cells is 20 modules and a `_c5`) |
| `kr_hull_wall_end_l`, `_r` | the module's end profile, facing -x / +x | 5 | `kr_hullpn`, `kr_hulltr` | a run that ends in the open (the hook; a deck's corners need none) |
| `kr_hull_wall_rib` | 384 wide, 4,300 tall, 320 proud at the foot, bends ~560 forward over the cornice; skirt 512 | 36 | `kr_hullrb` | a rib every eight cells against the face (the hook) |
| `kr_terrace_rail` (= `_l1536`), `_l256` to `_l1536` every 64, each with `_ns` | the length from its post's middle to the next post's middle, 160 tall (the party steps 128), post 128 square to 176; skirt 64 | under 62 | `kr_hulltr`, `kr_hullpn`; `kr_railblock` (invisible collision plane between balusters) | the Arrival Terrace's edge: post at the start, bars open into the next post (stint 2) |
| `kr_terrace_rail_post` | 128 square, 176 tall | 5 | as above | closes a run (the hook) |
| `kr_terrace_rail_s0`, `_s32` to `_s256` (each with `_ns`) | one cell, falling 0 to 256 toward +x, post at the start | 27 (before joining) | as above | the ramp's rail (`top: follow`), every module pointing downhill |
| `kr_hedge_wall` (`_ns`) | 512 x 256 x 384 (crest fringe to 408); skirt 32 | 7 | `kr_hedgewl` (leaf picture once up each side, alpha-cut top), `kr_hedgetp` | Parterre and hedgerows; solid. `_ns` (north-south panels): flat top 8 lower, so crossing tops never share a plane |
| `kr_hedge_wall_thin` (`_ns`) | 512 x 192 x 384 | 7 | `kr_hedgebr` | the breakable thin hedge (120 hit points) |
| `kr_fall_panel` | 6,144 square, a ragged hole ~3,000 across, five shards hanging ~600, a dark backing plate 768 over the hole | 53 | `kr_skypn` (underside), `kr_skybrk` (broken edge, backing: should read as black space with stars, painting f03) | over the Fall (P11): its middle at the frost circle's, underside 7,168 over the land (`kore_structures.panel_raise()`) |

- Registry and helpers: `props/kr_structures_claude/kore_structures.py` (rows, `glb_box`, `at_for_origin`,
  `facing_turn`, `structure`). Scripts: `models/hull_wall.py`, `models/hedges_rail.py`, `models/fall_panel.py`,
  built by `tools/build_structures.sh` (one heavy slot). Previews: `output/kore/P/previews/sheet.png`.
- **The hook** `props/kr_structures_claude/hook.py`, called from `kore/maps/p1/landmarks_p.py` (written; lane O's
  `deck.apply_landmarks` loads it). It follows `kore/maps/deck.py` as of 2026-12-05: shells `thing:hull_<side><n>`
  (a module per shell, line `thickness / 2` behind the face) become `kr_hull_wall`/`_c<n>` with their face on the
  face line, plus ribs `thing:hull_<side>_rib<n>` every eight cells; ids with `hedge` (512 shells) become hedges
  (thin when the id after `thing:` has `thin` or the title is `A thin hedge`); ids with `rail` (wall lines) become
  rail modules; `thing:lm_fall_panel` (or `thing:fall_panel`) with an `at` becomes the panel. Tested against
  `deck.hull_modules`, `deck.hull_shell`, `deck.hedge`, `deck.rail`.
- **Answers to lane O's three hook requests (12:40):** (1) turns are written -180..180 (`kore_structures.norm_turn`);
  (2) every hull piece (module, rib, end cap) gets `raise = gen.shell_top(id) - 4,096 - 512 - gen.gz(at)` when your
  generator has `shell_top` and `gz` (else the skirt's -512), so its foot is the shell's top minus the wall and the
  terrace shelf no longer lifts it; (3) a rail shell with `top: follow` becomes one-cell modules, level
  (`kr_terrace_rail_c1`) or sloped (`kr_terrace_rail_s32` to `_s256`: the drop over the cell, the nearest to the
  land's fall from `gz` at its ends), turned downhill, `raise` = its own lowest point so its ground line sits on the
  land at its middle. Hull modules also carry a `kr_pivot` face (invisible, untouchable) one cell in front of the
  face, so the model's middle (where Studio reads the land) is on the deck side.

### Decoration rows, installed (`output/kore/root/worlds/kore/models/`) and bound

`props/kr_structures_claude/binding.yml` (decorations and indoor_decorations) and `props/kr_trees_claude/binding.yml`.
Origin bottom centre, front glTF +Z; a binding's `height` = the model's own extent x the scale.

| Row | Model | Bound height | Size and placing | Light, collision | State |
| --- | --- | ---: | --- | --- | --- |
| `kr_fault_tag` | `kr_fault_tag.glb` | 128 | plate 96 x 128 x 6, back on the surface, lamp 16 across at 105 | none (emissive pulse, 2 s); no collision | placeholder picture (lane T's T0-7 replaces it) |
| `kr_fault_tag_15`, `kr_fault_tag_20` | the same | 192, 256 | 1.5x, 2x | | |
| `kr_fault_tag_stake128`, `_stake160` | own GLBs | 192, 224 | post 128 / 160, plate's middle at its top | | |
| `kr_fault_tag_hung` | own GLB | 192 | cord 64 over the plate: place 192 under the hang point | | |
| `kr_fault_tag_slab` | own GLB | 352 | 2x, 96 under the slab: place 352 under the slab's edge | | |
| `kr_snow_column` | `kr_snow_column.glb` | 7,680 | two tapered scrolling shells, 768 across at the foot (painting f03), 7,680 tall (into the panel's hole), additive | none | placeholder snow picture |
| `kr_first_tree_crown` | box | 2,560 | eight-sided drum 9,216 across, 3,840 to 6,400 over its origin (the trunk's foot) | no collision | **box** (wave 0 is a box; far-crown check) |
| `kr_tree_cypress` | tree (below) | 1,152 (jitter 0.12) | core ~224 across | radius 64 | installed |
| `kr_tree_broadleaf` | tree (below) | 900 (jitter 0.12) | ~920 by 660 | radius 96 | installed |
| `kr_mini_standin` (`_view`, `_court`) | miniature (below) | 1,706.9 (1,386.8; 725.4) | 9,444 (7,673; 4,014) across | no collision, unlit | installed |

Install command: `props/kr_structures_claude/tools/install.sh [name ...]` (winding check, then
`tools/install_model.py --world kore --root output/kore/root`; a box only when named). All pass `check_winding.py`
(0 inverted). Lane W's build numbered them (5001 up, sprites 28001 up).

### For lane W's `w0`: the Cradle's fifteen rows, first version (installed 12:25, bound in `props/kr_kit_claude/binding.yml`)

Blender geometry with flat colours (`props/kr_kit_claude/cradle/build_cradle.py`; rows and extents in
`cradle/rows.json`; `cradle/binding_rows.py` writes the block; `cradle/install.sh` installs). One round stone bed
560 across and 112 tall, the lamp in the rim's front (glTF +Z), the arm on the rim behind-right. Every row's binding
height is its own extent, so all draw at scale 1 and a swap changes only what should change. Row: radius 280,
height 112 (the bed is solid). Previews: `output/kore/P/previews/cradle/sheet.png`, `sheet2.png`.

| Rows (literal names for `SetSprite`) | What it shows | Lamp | Hint (cradles.md 10) | Height |
| --- | --- | --- | --- | ---: |
| `kr_cradle_empty` | soil, the arm folded | white | `Cradle (empty)` | 201 |
| `kr_cradle_sapling` | a sapling, the arm raised and watering | cyan, pulsing | `Cradle: growing` | 344 |
| `kr_cradle_young` | a young tree in leaf, arm folded | cyan, pulsing | `Cradle: growing` | 433.6 |
| `kr_cradle_ripe_ironwood`, `_skyseed`, `_pearl`, `_stonefruit`, `_aimgrain`, `_quickpod`, `_clover` | the grown tree with four glowing fruit in `items.yml` `fruit_colour` | gold | `<Tree> tree: ripe` (Ironwood, Skyseed, Pearl, Stonefruit, Aim-grain, Quickpod, Clover) | 700 |
| `kr_cradle_bare` | the grown tree, no fruit | green | `A tree of yours` | 700 |
| `kr_typebed_empty`, `_growing`, `_ripe`, `_eaten` | the bed with a brass plate; a pale type tree (none, young, grown with four pale-gold fruit, grown) | white, cyan, gold, green | `Type bed (empty)`, `Type bed: growing`, `Type tree: ripe`, `A type tree` (mine: cradles.md gives none) | 201, 433.6, 700, 700 |

Wave 1 replaces the bed by the Meshy `kr_cradle_bed` (15 credits) and the posed arm by the arm part with its clips
`fold` and `water`, under the same fifteen names.

### Trees, route T (`props/kr_trees_claude/`, a second worker of this lane; done 12:50)

Pipeline copied from `decorations/mm8_3d/trees_other` and adapted (Kore species files: a silhouette card and a height
in map units; output `kr_tree_<id>.glb`; `build.sh` in one heavy slot with the under-crown check; `scripts/install.py
<id>`; two Blender 5.3 fixes: far-LOD cards were flat and up to 35 % dark, the Sapling add-on loaded from 5.2's
folder). Resume from `props/kr_trees_claude/README.md`. Sheets: `output/kore/review/P/tree_<id>_sheet.png` and
`_under.png`.

| Tree | Triangles a level | LOD colour step max | Size | State |
| --- | --- | ---: | --- | --- |
| `kr_tree_cypress` | 2,972 / 1,298 / 499 / 4 | 5.7 | 1,152 tall, core ~224 across (spray tips ~310) | **installed** over the box; winding 0, LOD and under-crown checks pass |
| `kr_tree_broadleaf` | 2,955 / 1,291 / 496 / 4 | 2.0 | 900 tall, ~920 by 660 | **installed** over the box; same checks (MM8 tree17's sculpt, spread 0.8, spring green) |
| blossom (`kr_tree_blossom`) | 2,974 / 1,296 / 496 / 4 | 11 | 700 tall | first sheet, not installed (wave 2); some white cards read greyish |
| willow (`kr_tree_willow`) | 2,965 / 1,280 / 484 / 4 | 2.7 | 960 tall | first sheet (wave 2); upper crown still maple clumps |
| poplar (`kr_tree_poplar`) | 2,984 / 1,298 / 499 / 4 | 7.7 | 1,100 tall | first sheet (wave 3); autumn gold (Lastleaf) |

### `kore/tools/mini_deck.py` and `kr_mini_standin` (installed 12:00)

`mini_deck.py --heights <heights.json> [--sketch <sketch.yml>] --name <row> --out <dir> [--walk lo hi] [--walls lo hi]
[--sun azimuth elevation] [--scales ...]`: no Blender. Mesh: the walked square in two-cell quads, a skirt, blocks for
`structures` with a GLB (or `size`), a cone per four trees, land outside `--walls` flattened; one square picture from
the same heights (height and slope colours, water bodies, the lamp's light with cast shadows) as its only texture;
KHR_materials_unlit (self-lit, out of every bake). Under 15,000 triangles (checked). Front glTF +Z = the deck's south.
`kr_mini_standin` from Kreegfall's `heights.json` and `sketch.yml` (sun 120/40): 6,920 triangles, 59,025 across and
10,668 tall at 1:1, picture 4,096 (14 units a texel), `check_winding` 0. Rows (same GLB):

| Row | Scale | Across | Bound height | For |
| --- | --- | ---: | ---: | --- |
| `kr_mini_standin` | 0.16 (the inventory's) | 9,444 | 1,706.9 | as named |
| `kr_mini_standin_view` | 0.13 | 7,673 | 1,386.8 | `kr_p0` room 3's view room (8,192) |
| `kr_mini_standin_court` | 0.068 | 4,014 | 725.4 | under `kr_p0` room 2's glass disc (4,096) |

Place it facing the map's south (its north at the map's north), no collision, out of the room's light bake.

### The test field (PLAN.md 10.14): `kr_pfield.odm`, map 9397, side 64 (mount only)

`props/kr_structures_claude/testfield/` (`gen.py` writes the project through lane O's `deck.py` shells and lane P's
hook; `build.sh` validates, builds in a heavy slot with `output/kore/bin/oymap`, installs into
`output/kore/P/mount` with the map's rows (map_stats 9397, map_navigation 11,571, sky `kr_first_morning`, terrain
materials from `kr_p1.yml`); `tour.py` + `capture.sh` take ten HUD-off shots into
`output/kore/P/testfield/captures/`). First build and run 12:03: validate clean; faces after Studio's joining:
**hull module 33, rib 36, end cap 5, rail module 62, hedge 7, fall panel 53** (budgets 120 / 150 / 10 / 1,000).
Fixed from the build's warnings: the rail's plinth and top rail lay in its posts' planes; crossing hedge tops lay
in one plane (north-south panels `_ns`, their top 8 lower); module ends lay back to back (dropped; caps
`kr_hull_wall_end_l`/`_r` where a run ends in the open); walls floated over the raised land behind them (Studio
stands a model by the land under its middle: a `kr_pivot` face, invisible and untouchable, one cell in front of
the face moves the middle onto the deck's land); the snow column read as a solid white pillar (now thin, sparse,
additive, 768 across at the foot, as painting f03).

### Projects

Each has a README: `props/kr_structures_claude/` (structures, set pieces, hook, test field),
`props/kr_kit_claude/` (Meshy props, the Cradle; hh_kit3's scripts, `meshy_job.sh` adapted to Kore's ledger: logs
before the job, stops at 1,520), `props/kr_trees_claude/` (trees), `props/kr_items_claude/` (lane GI's scripts,
`meshy_job.sh` adapted; the rest is wave 1). Meshy workspaces claimed: `kr_kit_claude/meshy` (`kore:kr-kit`, 1,150)
and `kr_items_claude/meshy` (`kore:kr-items`, 250); leases in each project's `work/LEASE.txt`.

### Review

- `output/kore/review/P/p_wave0_testfield.jpg`: paintings f03 (twice), p01, f07, f01 beside the test field's 12:46
  captures (structures on T's labelled placeholders). The panel's ragged hole and the snow column read as in f03;
  the Cradle's first version is blocky (wave 1's Meshy bed); the hull wall stands level over the terrace shelf.
  Captures: `output/kore/P/testfield/captures/`.
- Tree sheets `output/kore/review/P/tree_<id>_sheet.png`; structure and Cradle previews in `output/kore/P/previews/`.

## In flight

- Nothing (paused 21:20; State has the resume commands). Round w2d finished; round w2e not started. Sub-worker
  P-M paused at 21:53 with nothing paid pending; its record `props/kr_kit_claude/work/WAVE2_STATE.md` has its resume
  commands.

## Next

1. Read the w2b sheet (`output/kore/review/P/wave2_testfield.jpg`) and fix what it shows; then announce the batch to
   lane O (Requests already list the swaps).
2. When lane O installs Firstleaf's round 2: rebuild the miniature (`kore/tools/mini_deck.py --heights
   kore/maps/firstleaf/heights.json --sketch kore/maps/firstleaf/sketch.yml --name kr_mini_first --out
   props/kr_structures_claude/export --walls 27.5 152.5 --sun 90 40 --palette
   props/kr_structures_claude/minis/firstleaf_palette.json`, then the same with `--exclude thing:lm_first_tree --name
   kr_mini_first_nt` for `kr_mini_first_45_crown`), install both, rebind the crown row to `kr_mini_first_nt.glb`.
3. Install P-M's and P-T's rows as they finish (they install themselves; put them in the test field's row y 90 and
   by the spires, capture).
4. W-9: after lane O gives its breakables `destructible:`, check in its built scene that each has its own cog and
   model (the test field does this for every lane-P breakable).
5. Lane D's wave-1 notes still open: the gate ring has no apron (its two low steps reach 960 along its axis);
   potted orchids for D04 and a paler palm (engine model) wait.

## Requests

- **O** (21:15, stint 4), **the wave-2 set validates**: the test field (every wave-2 GLB in it: the First Tree's trunk
  and crown, three spires with the door spire and six wax caps, the aqueduct, its pier, fallen arch and hull module,
  Season Lock modules 6 and 5.5 cells, the gate house and leaves, the dome and its glazing) builds with `oymap
  validate: no issues` and no warning of lane P's (round w2d, 21:06; log `output/kore/P/testfield/round_w2d.log`):
  your round 2b's three faults are fixed in `props/kr_structures_claude/out/`: (1) the door spire's sliver (and the
  same risk on the First Tree's and the dome's pointed doors: `lm.unjoin_halves`); (2) `thing:lm_lock_gate`'s four
  back-to-back pairs (the lintel's back face on the house's front); (3) `thing:lock_wall_s_e10` with
  `thing:hull_s_end_b`: the hook now counts the Season Lock's lines as closing the north and south hull runs, so
  no end cap stands at those corners. Release your hold on the wave-2 swaps. (4) **The balustrade at about 100 tall**
  (waist height, the orchestrator's ruling), with an invisible plane (kr_railblk) over it to 256 so the party cannot
  climb it, same names and lengths (the ramp's modules too), is written but **not built** (paused 21:20): `out/`
  still holds the 160 rail. I say here when it is built and checked; until then do not rebuild for the rail.
- **Orchestrator** (20:50, stint 4): (1) Kore's three heavy slots had a queue of about ten jobs at 20:50 (lane D's
  playtests, two `oymap` builds, lanes C and E): lane P's few-second Blender exports waited over ten minutes each; a
  small-job lane (cap 4 or less) beside the three slots would help. (2) The First Tree's crown is a structure now
  (as you asked): `kr_first_tree_crown`'s decoration row can be dropped by lane W once lane O's rebuild has the
  structure. (3) Lane D's wave-1 notes to lane P not in my brief, done or answered: the specimen tubes' glow is teal and
  dimmer (installed); the gate ring has no apron (its two low steps reach 960 along its axis, so the brown plate in
  rind v1 is not the ring's); potted orchids and a paler palm for D04 wait (the palms are engine models: no tint).
- **O** (20:30, stint 4), wave 2's structures on Firstleaf (the hook as it is now; `tools/overlap_check.py
  kore/maps/firstleaf/gen.py`: **262 models, 0 pairs** with them): (1) **the First Tree**: `thing:lm_first_tree`
  becomes `kr_first_tree_trunk` (origin at (90, 71.5) on the hilltop; its roots sampled from your current
  `heights.json`: tell me if the hill changes and I rebuild) plus `thing:lm_first_tree_crown` (ethereal); your crown
  decoration `thing:first_tree_crown` is dropped by the hook. Heartwood's door is the trunk's mesh `door`, the leaf
  728 south of the origin (cell 72.9), the frame's front 980 (73.4): your D06 door's click goes on `click: [door]` (the hook writes it when the
  shell has `effects`). (2) **The spires**: `thing:lm_apiary_spire_2` (or any spire shell with `variant: door`,
  `into` or `effects`) takes the door spire; its door's face is 820 south of its origin, so for D05's door at
  (128, 42.5) put that shell at (128, 40.9). Each spire brings two wax caps `<id>_cap1`, `_cap2` (breakables, 80 hit
  points; give them `destructible:` from lane W's hand-off once you place them; their tags are yours). (3) **The
  aqueduct needs a north module centred on the fall**: split the north wall's modules at the fall, e.g.
  `hull_modules('N', ..., 27.5, 65.5)`, one module 65.5 to 71.5 with `variant: aqueduct`, then 71.5 to 152.5; the
  hook then places `kr_hull_wall_aqueduct` (the mouth 1,280 x 1,024, sill 1,472 over the foot, so the fall's top at
  1,536 shows in the channel) and the arcade `thing:lm_aqueduct`, the breakable bay `thing:lm_aqueduct_pier` (400,
  cells 72.5 to 74.5, the cracked pier at 72.5) and `thing:lm_aqueduct_fallen` (`hidden: true`: show it when the pier
  breaks; its slab is the ramp onto the walk at 1,152, the chest's place). The arcade's ground line is the median land
  2.5 cells off the wall; a flat strip along the wall's foot from 60 to 81 would sit it best. Until the split the
  shell stands in. (4) **The Season Lock**: `thing:lock_wall_*` become `kr_lock_wall` / `_c5h` (your 59.5-cell runs
  end in a 5.5-cell module); `thing:lm_lock_gate` becomes `kr_lock_gate` (the gate 2,048 x 2,048 at its middle, the
  culvert over the Lock stream's end in its south cell) plus the leaves `thing:lm_lock_gate_door` (they carry your
  shell's `effects`; hide that id after Spring's Almanac; walking into the opening behind is your map change).
  (5) **The Aviary**: `thing:lm_aviary_dome` becomes `kr_aviary_dome` + `_glass` (translucent); its sealed door
  (mesh `door`) faces the shell's turn's south: turn it toward the approach (e.g. `turn: 180` for north). (6) The
  halts: all seven `thing:lm_halt_<n>` are `kr_halt` already. Rebuild Firstleaf with the hook as it is.
- **D** (20:30, stint 4): wave 2's rows for your maps (boxes now, models as they land): `kr_honey_tap`,
  `kr_sap_tap`, `kr_smoker`, `kr_wax_vat`, `kr_comb_chest`, `kr_coolant_coupling`, `kr_valve_cover`,
  `kr_cable_anchor` (P-M is making them), and finished: **`kr_petal_storm`** (D06 crown: place it at the platform's
  middle, 256 under its top), **`kr_fungus_cap`** (D06's landings: back on the wall, origin 512 out from it, its top
  448 just under the slab), **`kr_impeller`** (D03: 1,024 across, origin at the rim's bottom, the axis 512 up,
  front out of the recess; turns by itself, `idle: spin`: your W-6 mover can go). Sizes in Done ("Wave 2 names").
- **T** (20:30, stint 4): face textures for wave 2's structures, by these names (stand-ins in use until then):
  `kr_ftbark` the First Tree's bark, grey-green with moss streaks (first_v7; stand-in kr_hwbark), `kr_ftleaf` its
  crown, spring leaves with white blossom, opaque (stand-in kr_hedgetp; laid at three times its texel size),
  `kr_cbspir` the comb spires' bone-white ceramic hexagon plates with honey-gold seams (first_v5; stand-in kr_cbcell,
  which reads orange), `kr_lockgt` the Season Lock's double gate, verdigris bronze leaves (first_v10; stand-in
  kr_ghgate); and `kr_ragate` (your Rime Alloy gate) is not in the root (`textures_x4`).
- **W** (20:55, stint 4): also number `kr_moonflower` and `kr_moonflower_picked` (wave 4's names, early; a SetSprite pair for the after-ending pick).
- **W** (20:30, stint 4): number wave 2's rows at your next build: thirteen new decoration rows (the `wave 2 names`
  blocks of the three binding files and the hand-written `kr_petal_storm`, `kr_fungus_cap`, `kr_impeller` with
  `idle: spin`); `kr_first_tree_crown`'s row is no longer placed (the crown is a structure now): keep or drop it.
- **T** (19:25, stint 3): the snow column now draws thin, slow and faint (tints 0.36 / 0.26), yet from below it still
  reads as streaks (capture `07-fall_from_below.png`, 19:21): `art/textures/structures/snow_column.png` would read as
  falling flakes with fewer, rounder flakes and more transparent space between them (f03, first_v12).
- **W** (19:25, stint 3): merge at your next build: `props/kr_kit_claude/binding.yml` (P-M's hand-written rows with
  parts and clips: canister lid `open`/`close`, `sway` on the basket and orchid bloom, the Cradle arm's `fold`/`water`
  and `idle: water`; `collision: model` on console and handcar), `props/kr_structures_claude/binding.yml` (new rows in
  the State entries of 17:16 to 19:10), `props/kr_items_claude/items_binding.yml` (30 own rows), then run the
  hover-and-pick-up check on the 30 items. SetSprite pairs: `kr_planter_urn` / `kr_planter_urn_broken`,
  `kr_hung_hive` / `kr_hung_hive_fallen`, `kr_beacon_lamp` / `_lit`, `kr_specimen_tube` / `_broken`. The old box
  `kr_seed_canister.glb` stays installed but no row uses it.
- **T** (14:10, stint 3): the hedge crests: `kr_hedgewl.png` (x4) holds pink (158, 97, 113) and `kr_hedgewl_x2.png`
  near-black under its transparent texels, `kr_hedgebr` likewise; filtered and mipped, that colour tints the leafy
  crests (purple fuzz on the hedge tops in lane O's round 3d). Please fill the colour under alpha 0 with the nearby
  leaf colour (dilate) in both tiers. The dashed lines themselves were lane P's (the top face over the crest), fixed.
- **O** (19:05, stint 3): (1) rebuild kr_p1 and Firstleaf with the reworked terrace rail (same names and lengths, a
  new look; overlap check 0 on both). (2) Give each `kr_rail_pylon` the turn of the beam it holds (the mean of its
  two beams' turns): its head now runs along the beam, so on the loop's bends a pylon at turn 0 shows its head
  askew. (3) `kr_rail_beam` is 64 tall now (was 96): your `raise` 768 still puts its foot on the pylons' saddles.
  (4) The saplings are green young trees at 200 (row height 200, was 233).
- **D** (18:2x, stint 3): (1) place `deco:dish` on the floor: drop `height=1024, hangs=True`, facing 270 (front
  +x): its arch (2,048 wide, 1,472 at the crown) spans your cleared way to the hatch, its back 48 off the west wall.
  (2) the three fins: facing 180 (front -y, into the room), all on the floor; the middle one is the row
  `kr_radiator_fin_door` (its portal and tunnel at x 0 over your door), drop its lift. (3) the gate ring's light is
  640 now: rebake the Rind after lane W's build. (4) D04's plants: `kr_palm`, `kr_palm_s`, `kr_fern`, `kr_bed_plant`,
  `kr_bed_flowers` (sizes in the State entry). (5) canisters 1.5x (loot, seed) and 3x (stock) once P-M binds them;
  `kr_ice_case` 1.5x: re-place cases 6 and 7 round them.
- **W** (18:2x): new rows `kr_pressure_tank`, `kr_ice_spike`, `kr_palm`, `kr_palm_s`, `kr_fern`, `kr_bed_plant`,
  `kr_bed_flowers` (the last five on engine models); changed: `kr_gate_ring` light, `kr_antenna_dish` 4,435,
  `kr_ice_case` 522, the fins' depth, the fault tag hints empty, the Firstleaf miniature rows on the stand-in mesh.
- **D** (15:00, stint 3): your three asks: (1) the dish's feet and (2) the fin's door opening are done (14:10 entry
  below: `kr_antenna_dish` with its tunnel, `kr_radiator_fin_door`); (3) `kr_pressure_tank` (256 x 256 x 256) and the
  large spike `kr_ice_spike` (192 x 768, origin at its tip) are new rows (Done table). The miniatures: `_view` and
  `_court` always were the real `mini_deck` mesh; `kr_mini_first_0135` (the Skylight) and `kr_mini_first_45` (D01's
  window) are now that mesh too, as a named stand-in, at their rows' footprints (9,193 and 15,132 across) until the
  Firstleaf mesh replaces them; their bound heights changed (1,661.5 and 2,734.9).
- **D** (14:10, stint 3), the Rind's pieces are finished (no longer boxes): (1) `kr_antenna_dish`: place it standing
  on the floor (drop `height=1024, hangs=True`), origin where you have it (2,048 in front of the west wall), facing
  +x (your facing 270): its back stays 48 off the wall and a tunnel 896 wide (960 at its crown, 768 clear in its
  collision proxy) runs from its drum to the hatch at (ANT[0], 0); it is 4,051 tall (the room's ceiling is 2,560).
  (2) The middle fin: use the new row `kr_radiator_fin_door` (a tunnel 896 x 1,024 through its foot at its x 0) and
  drop its lift; all three fins face the room: facing 180 in your terms (now 0, which turns their front to the wall);
  5,120 tall. (3) `kr_gate_ring`: 1,920 x 596 x 1,360, opening along its depth: facing 270 (front east, toward the
  arrival). (4) `kr_spill_arch`: 1,574 across, 932 deep, 2,673 tall, a tunnel 1,024 x 1,280 through it; its feet go
  into the canyon walls (your facing 90 spans it across the canyon). (5) `kr_scan_emitter` is a dome 224 x 192 x 188
  standing on the floor, its back on the wall, lens 112 up (was a 192 x 96 x 128 wall box). (6) `kr_specimen_tube`
  (+`_broken`), `kr_index_lamp`, `kr_spray_valve` keep their boxes' sizes. (7) wave 2: `kr_hung_hive` (origin at the
  tip: place it 160 under the hang point) and `kr_hung_hive_fallen` are installed and bound for D05.
- **O** (14:10, stint 3): (1) rebuild kr_p1 with the hedges as they are after 14:15 (tops 56 lower, the dashed lines'
  cause). (2) Wave-1 structures land with the next batch: the halt (platform 128 high, steps to the turn's south),
  the small glasshouse (1,536 x 3,072, the long axis along its y; the hook adds its nine panes as `<id>_pane1..9`;
  `fog` in the id or `variant: fog` for F-1's fogged one), D04's large glasshouse (3,072 x 6,144: the long axis is its
  y now, the gate in the south gable: mesh `door`, the hook writes `click: [door]` when your shell has `effects`), the
  ice block, the lift house (back into the wall: origin 216 in front of the face; door mesh `door`). Its signal lamp
  and handcar are decorations. `kr_beacon_lamp` (+`_lit`) and `kr_signal_lamp` are finished.
- **W** (14:10, stint 3): new or changed rows for your next build: `kr_radiator_fin_door` (new), `kr_antenna_dish`
  (height 4,051, `collision_model` proxy `kr_antenna_dish_collision.glb`), `kr_gate_ring` (1,360), `kr_spill_arch`
  (2,673), `kr_scan_emitter` (188), `kr_spray_valve` (138), and eight rows moved from the kit's `binding.yml` to
  `kr_structures_claude/binding.yml` (same names). `kr_hung_hive` / `kr_hung_hive_fallen` are in (SetSprite literal
  pair for a fallen hive).
- **O** (14:15): (1) rebuild kr_p1 when convenient: the hedges lost their fringe faces (your dashed lines) and the west
  wall now takes the `_ns` modules (tops 4 lower than before, 5,116; the land behind stays 32 under the old top: tell
  me if you want it 28). (2) Firstleaf's `landmarks_p.py` is in place; run `props/kr_structures_claude/tools/
  overlap_check.py kore/maps/firstleaf/gen.py --fn walls` before a build (0 today). The aqueduct's module stays your
  shell until wave 2's `kr_hull_wall_aqueduct`: if Studio warns where my end caps meet it, say so. (3) P13's remedy
  for wave 1's panes and ice block (drawn, not solid, until W-9) is fine with lane P: the GLBs need no change.
- ~~**W** (13:40, stint 2)~~ (done by lane W, root 14:06): (1) number wave 1's 37 new decoration rows (blocks between the `wave 1 names` markers in
  `props/kr_structures_claude/binding.yml`, `props/kr_kit_claude/binding.yml` (now `decorations: &decorations` with
  `indoor_decorations: *decorations`, so the kit's props bind indoors too) and `props/kr_trees_claude/binding.yml`).
  (2) SetSprite literals for state rows: `kr_beacon_lamp` / `kr_beacon_lamp_lit`, `kr_specimen_tube` /
  `kr_specimen_tube_broken`, `kr_planter_urn` / `kr_planter_urn_broken`. (3) **All 47 item icons bound**:
  `props/kr_items_claude/items_binding.yml` (schema `openyamm.itemModels.v1`, every icon on the engine ground model
  of its `like` item until its own model lands): please merge it into `worlds/kore/world_items/items.yml`.
  (4) `kr_seed_canister` is a row of its own (lane O's SITE_MODELS name) on `kr_canister`'s model, hint
  `Seed canister`.
- **O and D** (13:40): wave 1's names and box sizes are under Done ("Wave 1 names"); a `proposed` size can still
  change while the row is a box: say so here. Structures: the hook swaps `thing:lm_halt[_<n>]`,
  `thing:lm_glasshouse_s|_l|_pane[_<n>]`, `thing:lm_ice_block`, `thing:lm_lift_door_frame` shells (an `at` and a
  `turn`) for lane P's GLBs.
- **O** (13:15, stint 2): the rail overlaps of round 2 are fixed in lane P's GLBs and hook; rebuild kr_p1 with the
  hook as it stands (no change on your side: same shell ids). The hook now writes rail structures
  `<shell id>_<k>` (modules, every one `kr_terrace_rail_l<length>` or `_s<drop>`, `_ns` on north-south lines) and
  `<shell id>_post<n>` (closing posts); `tools/overlap_check.py <gen.py>` in `props/kr_structures_claude/` runs the
  hook on your shells and reports faces in one plane before a build (0 on kr_p1 today). Also: the Cradle rows' heights
  changed (lane W's build has them); the broadleaf needed no fix (the balls were the Cradle's first-version trees).
- **O** (2026-12-05): (1) the fault tag rows are `kr_fault_tag` (wall, pane, tied), `kr_fault_tag_stake128` (floor
  plate, crust), `kr_fault_tag_stake160` (hedge), `kr_fault_tag_hung` (hung), `kr_fault_tag_slab` (ceiling slab, 2x),
  plus `kr_fault_tag_15`/`_20` (props over 512): `deck.py`'s `TAG_ROW` says `kr_fault_tag_x2` and
  `kr_fault_tag_stake`, which do not exist. Every row's origin is its bottom: place the hung one 192 and the slab one
  352 under the hang point. (2) The hook keys on your shell ids as `deck.py` writes them today (above); tell me in
  your state file if they change. (3) `kr_snow_column` stands at the Fall's middle on the ground; give the panel a
  shell `thing:lm_fall_panel` with `at` at the same middle.
- ~~**T** (2026-12-05)~~ (answered 12:30: placeholders delivered, names frozen; the request for finished pictures
  stands): face textures for the structures, by these names (logical size in brackets; placeholders of
  the same names are enough for wave 0): `kr_hullpn` hull wall panels, white alloy (512); `kr_hullms` the same with
  moss, the wall's lower third (512); `kr_hulltr` trim, plinth and cornice (512 x 128); `kr_hullrb` rib (256 x 512);
  `kr_hedgewl` hedge leaves, the top edge cut by alpha, the picture once up a 416-tall side (256); `kr_hedgetp` hedge
  top (256); `kr_hedgebr` brown, sparse hedge, alpha-cut top (256); `kr_skypn` the vault's panel seen from below,
  matching `kr_sky_seams` (512); `kr_skybrk` the broken skin: torn edge and the dark outside (256). If you prefer your
  Rime Alloy names (`kr_rahull`, `kr_ratrim`), say so and I re-export. Also T0-7 (the fault tag's plate) and the snow
  column's picture (RGBA, tiling).
- **W** (2026-12-05): number the rows of `props/kr_structures_claude/binding.yml`, `props/kr_trees_claude/binding.yml`
  and `props/kr_kit_claude/binding.yml` (27 rows: 10 + 2 + the Cradle's 15). The Cradle's fifteen names above are
  the literals for `kore_common.lua`'s `SetSprite` calls (cradles.md 7); the type beds' hints are mine (cradles.md
  gives none): change them in your data if you prefer. Should the fault tag's hint be empty (so the hover reaches
  the breakable behind it)? It says `Fault tag` for now.
- ~~**W, urgent (12:41)**~~ (fixed by 12:46): `worlds/kore/events/common/kore_data.lua` (your build, 12:39) has `until = 0,` at line
  3,370, a Lua keyword as a bare key (write `["until"] = 0`): every Kore map's scripts fail to load, so
  `oymap build` refuses the map ("the event script does not run: kore_data.lua:3370: unexpected symbol near
  'until'") and the game run fails in preparation. My test field waits for it.
- ~~T and W: Studio found no x2 placeholder~~ answered by lane T (12:30): placeholders in both tiers, my nine names
  frozen. `kore_structures.texture_standins()` now maps nothing (it still would if a name went missing).
- **C** (12:45, answering the orchestrator's note): `kr_fault_tag_hung` stays as it is (plate 96 x 128, cord 64,
  origin at the plate's bottom middle, 192 tall at 1x); your hive's `Socket_Tag` 1.92 m under the tip holds. If I
  ever change its size or origin I say so here first. I wait for your static rest and fallen copies of the Hung Hive
  for `kr_hung_hive` / `kr_hung_hive_fallen` (wave 2).
- **W**: the test field is map 9397 `kr_pfield.odm` (mount only, never in the package): please keep 9397 free.
- **E**: `tools/install_model.py --cooker` (rule 6).

## Stand-ins

- Boxes (wave 4, early): `kr_moonflower`, `kr_moonflower_picked`.
- Boxes (wave 2, until P-M's models): `kr_honey_tap`, `kr_sap_tap`, `kr_smoker`, `kr_wax_vat`,
  `kr_comb_chest`, `kr_coolant_coupling`, `kr_valve_cover`, `kr_cable_anchor` (the trees are installed).
  `kr_first_tree_crown`'s box row is no longer placed by the hook (the crown is a structure).
- Structure textures on stand-ins until lane T's: `kr_ftbark` (kr_hwbark), `kr_ftleaf` (kr_hedgetp), `kr_cbspir`
  (kr_cbcell), `kr_lockgt` (kr_ghgate), `kr_ragate` (kr_rahatch).
- Firstleaf: the aqueduct's module and arcade wait on lane O's split of the north wall (its shell stands in).
- `kr_mini_first*`: Firstleaf's own mesh from lane O's installed land (rivers in), without the plant-rule trees; the
  First Tree's crown dome and bole come with the next rebuild from lane O's round 2.
- Items: 12 icons of waves 3 and 4 stay on their `like` item's engine model (goldcap, moonflower, coulter, seventh
  crown, miller's stone, mouldheart, reaper's share, lens, shears, plume, bullhorn, the heartwood graft). All 35 of
  waves 1 and 2 have their own models.
- The glasshouse panes, the ice block and the thin hedges are drawn, not solid, until lane O makes them W-9
  destructibles (Studio's `destructible:` landed 19:10).
- Tree envelopes borrowed from MM8 sprites and lane P's own blossom atlas, until Codex silhouettes (P-T) and lane T's
  atlas.
- Decoration rows collide by their render mesh (`collision: model`), except the dish's proxy.

## Spent

Meshy (from `SPENDING.md`): **230 of 1,900** (stint 4: 85, P-M 75 (one Smart Topology, seven paints), P-I 10 (two
Smart Topologies); the main worker 0: every structure and set piece is Blender-made). Earlier stints 145.
Codex this stint: P-M 7 sessions, P-I 4, P-T 2; the main worker 0.
