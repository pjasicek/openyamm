# A player's pins, 2026-11-29 and 2026-12-14 to 2026-12-15 (the seventh archive: Vertigo, the quays, Burlock)

The same player as [PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md) (Gryz, solo under MAW) sent a seventh
archive (`p11_20261217`, 151 pins over MM9, Xeen, MM6 and MM8). **41 are Xeen, all new**: D1 1 (p035, 2026-11-29,
v3.20), X1 12, X2 14, X4 8, XD-27 3, XD-03 3 (p057-p096, 2026-12-14/15, v3.23). The other worlds' pins are in
`output/pins_fb/p11_20261217/PLAN.md`.

**Versions.** No Xeen map changed between the pins and this round: X1, X2, X4, XD-03 and D1 were installed
2026-11-30 (X4's bake 12-01), XD-27 on 11-27; the last Xeen map commit is 8ab8c622b7 (12-02). The review captured
every pose again on the assets of 2026-12-17 (`build/game/openyamm` of 10:53, HUD off): **every map-side fault is still
present, none was already fixed.** The review with its measurements is
`output/pins_fb/p11_20261217/xeen_findings.md`; re-captures `now/xeen/xeen_<map>/NN-pNNN.png`, overviews
`now/xeen/xeen_<map>_extra/`, scratch checks `now/xeen/checks/` (`part_gaps.py`, `drawn.py`, `near.py`, `ground.py`,
`glb_bounds.py`).

- Pins are filed in the map projects (`oymap pins import <inbox> --project devdocs/xeen/briefs/<map>/L4`, one map at a
  time, from per-map copies in `output/xeen_fb/p11_lane/inbox_<map>/`):

  | Archive pin | Project pin | Archive pin | Project pin | Archive pin | Project pin |
  | --- | --- | --- | --- | --- | --- |
  | D1 035 | d1 p10 | X2 067-080 | x2 p16-p29 | XD-27 091-093 | xd27 p3-p5 |
  | X1 057-066 | x1 p33-p42 | X4 083-090 | x4 p14-p21 | XD-03 094-096 | xd03 p3-p5 |
  | X1 081, 082 | x1 p43, p44 | | | | |

  (In order: x2 p16 = 067 … p29 = 080; x4 p14 = 083 … p21 = 090; the mapping per pin is
  `output/xeen_fb/p11_lane/pin_ids.txt`.) Use `oymap pins list|claim|tour|resolve` (openyamm-studio/README.md, "Pins
  from the game").
- Pictures: `output/pins_fb/p11_20261217/original/<stamp>-xeen_<map>.png` (with the pin YAMLs), contact sheets
  `output/pins_fb/p11_20261217/sheets/`, one line per pin in `output/pins_fb/p11_20261217/pins.txt`, and
  `<project>/.oymap/pins/pictures/`.

**The rule (the user's, 2026-11-21):** every family is fixed at its source (generator, shared kit, Map Studio, engine,
common Lua, data), then on **every** site of its kind in the Xeen world, with a check that keeps it fixed. The pinned
spot is only the example ([briefs/FEEDBACK_FIX_RULES.md](../briefs/FEEDBACK_FIX_RULES.md); its paths to
`USER_FEEDBACK_20261121.md` mean this file for this round).

## The pins, grouped into families

Poses are `position [x, y, z]`, `yaw` radians, `pitch` degrees, from the pin files.

| F | Family | Pin(s), map, pose, what the picture shows | Agent |
| --- | --- | --- | --- |
| F97 | **Open roof apex at every gable** ("missing texture on both sides") | D1 p035 [-1248.7, 7214.4, 1153.0] yaw 3.226 pitch 31.8 "almost every roof has this missing texture on both sides": under the Adventurer's Inn's gable a slot at the apex between the two barge boards shows the slate's back and a grey ridge-beam end. X1 p057 [-26.0, 11140.7, 641.0] yaw 0.09 pitch 44.9, p058 [1303.5, 11008.6, 641.0] yaw 1.542, p059 [679.5, 8999.3, 641.0] yaw 3.699, p060 [22.6, 9003.7, 641.0] yaw 4.756 pitch 36.0, all "missing texture": the same slot at Wren House, Marsh Residence and Vertigo's stables | Map Studio (`OutdoorBuildings.cpp`), then every gable map |
| F98 | **Props that float or overhang** | X2 p070 [4215.7, 4231.6, 624.1] yaw 4.931 and p074 [6647.5, 4164.5, 632.4] yaw 4.438 "both barrels are flying": quay barrels over a dark slit (the drawn land 9-22 under the native). X2 p067 [844.6, 10838.6, 1025.0] yaw 0.436 "on the barrel are missing textures": the lying barrel model 7dec21 is open at one end. X2 p080 [-14764.3, 1357.6, 577.0] yaw 3.2 "chest is flying": the island chest on a slope. X4 p085 [7591.4, -13565.5, 641.0] yaw 3.681 "is this intended?": "A barge's cargo box" on the river, no barge. XD-27 p093 [-755.6, 5829.5, 384.0] yaw 1.441 "flying dirt": rubble (6rock06) over a ledge's lip. XD-03 p096 [3119.5, 6787.0, -320.0] yaw 2.512 "flying prop": a bowl on the gold heap panel, in the air once the heap is looted | engine (D-253); model 7dec21; X2, X4 (D-254), XD-27, XD-03 |
| F99 | **Slits and open tops between a building's parts** | X1 p064 [11788.8, -9537.8, 865.0] yaw 6.259 "close the gap": the witch tower's door housing off its round wall. X1 p065 [11665.9, -9325.1, 2862.3] yaw 5.357 pitch -55.8 "also close this. :D": the stacked tower's lower drums open rings from above. X2 p076 [8395.4, -5345.4, 1025.0] yaw 4.724 "maybe close this gap?": Tito's Chapel, nave and bell tower 32 apart. X2 p078 [-432.4, -17703.9, 995.6] yaw 4.702, p079 [-1651.1, -17725.6, 1089.0] yaw 4.721: the Yak temple's front 32 from each tower. X1 p061 [-418.6, 11067.1, 641.0] yaw 2.045 "looks strange": grass ramping up against Vertigo's wall foot. Same kind unpinned: X4 Chapel of the Crown (bell 32), X3 Nightshadow temple (48), D1 gemsmith (16-40) | generators / kit, every map |
| F100 | **Steps that stop short, doors over ground** | X2 p069 [4353.1, 8220.5, 1060.0] yaw 5.675 pitch -39.3, p071 [4377.2, 2959.7, 1025.0] yaw 0.811 "maybe add another step here": the quay stairs' tops 960 / 1005 under the 1024 terrace, the land past the head dipping into the wall's cut. X2 p077 [7117.6, -5858.9, 925.9] yaw 6.24 "maybe put a stair here": Tito's Chapel door on a bare foundation course over the land | X2 generator; `town_fit_check` |
| F101 | **Cave and shaft mouths on a hump** | X1 p081 [9216.7, 16216.8, 1239.3] yaw 1.593, p082 [-1014.1, 17506.7, 1449.0] yaw 1.576, both "the entrance needs more ground": the orc cave's rock shell on a hump (land falling 60-84 each side of its front), the shaft head's wings on the slope's edge | X1 generator, every mouth; `door_check` |
| F102 | **Doorless houses, odd compositions** | X4 p086 [10334.2, -18747.8, 735.4] yaw 1.859 "put a door here": Captain Nystor's boathouse, `door: none`. X2 p073 [1731.7, 2370.5, 1025.0] yaw 0.059 "a strange building": Arnold's Gym, a tall bare gable with a small timbered gable and a lean-to | decider D-250, then outdoor |
| F103 | **The X4 falls** | X4 p088 [6656.8, 12084.6, 641.0] yaw 0.333, p089 [8340.4, 10823.8, 641.0] yaw 1.577, p090 [10693.0, 11547.8, 641.0] yaw 2.439, all "here something missing": two rock pillars, a narrow sheet, pale sheets beside them, a raised slab, no cliff face (one 896 land step in one cell) | decider D-251, then X4 / studio waterfall |
| F104 | **Monsters stuck on props** | X1 p062 [-10557.2, -7820.9, 628.8] yaw 4.57 "monster is stuck on the shield" (a skeleton at the 7dec11 board). X2 p075 [-2361.8, -1415.0, 1025.0] yaw 5.492 "monster is stuck" (behind south_houses #12/#13). X4 p087 [-20073.4, 3115.1, 1286.4] yaw 1.453 "they are stuck" (gargoyles among bushes). XD-27 p091 [-1701.1, 1818.4, 188.5] yaw 2.728, p092 [-401.3, 2210.7, 0.0] yaw 1.527; XD-03 p094 [4127.0, 3238.3, -512.0] yaw 2.4, p095 [1528.2, 1556.8, -605.7] yaw 2.554, all "they are stuck. The props get them stuck." | scenario first; generators' prop spacing or walker logic |
| F105 | **Texts and data** | X2 p068 [3854.4, 10969.4, 1025.0] yaw 0.824 "wrong text": Rook's teacher topic answers with an MM8 roster join line (merged `npc_topic_text.txt` rows 400, 401, 408-410; 5 Xeen and 6 MM8 teachers). X1 p063 [-10252.1, 9830.1, 641.0] yaw 4.206 "woke?": reply, matches M1. X4 p083 [-3014.8, 5098.5, 1313.0] yaw 2.545 "needs a shied for a healer": the Chapel of the Crown unsigned (D-92 rule, 8 of 12 temples). X4 p084 [-1842.7, 3072.9, 1313.0] yaw 5.184 "black potions are still not under the GM Category": OY-261, MAW data, not a bug | engine data (p068); reply (p063, p084); decider D-252 (p083) |
| — | **The toad's face** | X1 p066 [2057.6, -345.6, 577.0] yaw 5.99 "you have to pin the skin on the face. It is moving." | creature lane S |
| — | **Reply only** | X2 p072 [1728.6, 4264.7, 619.9] yaw 4.252 "wasn't here a cave as a dungeon door?": the Robbers' Den was always a door in the quay wall (until D-189 on 11-26 a flat black slab that read as a cave); X2's cave is the Ogre Lair | reply |

**Ruled by the deciders** (three each, converged; `output/pins_fb/p11_20261217/RULINGS.md`, DECISIONS.md D-250 to
D-254, [D250_D253_DECISION.md](D250_D253_DECISION.md)): F102 (D-250: every closed, roofed, whole building shows a door
to its street, a locked one where it is not entered), F103 (D-251: X4's falls over a rock cliff with a lip, the pool
flush; the studio's sheet clamped to the rock gap on every map), F105 p083 (D-252: all twelve temples hang a sign),
F98's drawn land (D-253: props stand on the native triangles, the drawn land yields under decorations) and X4's cargo
box p085 (D-254: aboard a barge hull on a sandbar). The maps were rebuilt after the rulings, each once.

**Lane.** One Xeen lane (`xeen-p11`, acting for A1 studio checks, A5/A6 outdoor, A7/A8 dungeons, S models) takes
F97-F101, F104, F98's model and placements, then the rebuilds after the rulings. F105 p068 is the engine-data lane's
(MM8 impact); the toad (p066) is lane S's.

## Results

Agent `xeen-p11` (one lane with two sub-agents: the barrel model 7dec21 and D-253's engine side; X4's falls and barge,
D-251 and D-254), 2026-12-17. Rebuilt, re-baked and installed once each: D1, D3, D4, X1, X2, X3, X4, X5, X6 (every
outdoor map whose gables F97 opened; D2, D5, D6 and X7 had none) and XD-03, XD-27 (each of these two a second time
the same day: XD-27's dirt heap moved again, XD-03's landing on X1 lowered to the new apron). Pictures: the poses as pinned
before (`output/pins_fb/p11_20261217/now/xeen/`) and after (`output/pins_fb/p11_20261217/after/xeen/`, same names).

- **F97 open roof apexes** (D1 p035, X1 p057-p060). Map Studio `OutdoorBuildings.cpp`: each verge's box is closed at
  the eaves line (its end, and the step to the eaves' flat soffit in the gable wall's plane) and a ridge beam running
  past the roof's end gets its underside; the studio test of verges counts the four closed ends. New check
  `check_faces.py` `roofs.open_soffit` (a sloped underside with an open edge): 151 findings on 8 installed maps before,
  none after the rebuilds (kept with a reason: Nystor's taken ship's keel under the river, two gate arches on D1 and
  X4 whose intrados ends short of its jamb, an A1 item). Outdoors `faces.back_to_back` now also skips two solids on
  the land that touch (`Rays.enclosed`; the same 150 findings on the 13 installed maps with and without it).
- **F98 props that float.** D-253 (engine, sub-agent): decorations stand on the game's triangles and the drawn land
  yields under them (`OutdoorTerrainPropYield`, a unit test). The lying cask 7dec21 rebuilt closed at both heads
  (`build_cask.py`, installed with `install_model.py`; `check_open_interiors.py --glb` 0.08 % back faces, was 3.9 %).
  Placements: X2 p080's chest onto the island's top, XD-27 p093's dirt heap off the talus top (and its rock rubble
  back from the foot), XD-03 p096's bowl off the gold heap, and the same fault elsewhere found by the new rules:
  X3's yard chest, X5's giant's grave goods, X6's prospector's box, D1's miller's strongbox. `check_props_support.py`
  rules `support.on_hidden`, `support.slope`, `support.drawn_gap`, `support.over_fall` (pending lines in
  `check_props_pending.yml` for maps not rebuilt); `common/level_pads.py` pads chests too.
- **F99 slits and open tops.** X1's witch tower (door housing on the wall, drums closed), X2's Tito's Chapel and Yak
  temple, X3's Nightshadow temple, X4's Chapel of the Crown, D1's gemsmiths' and weapon shed's benches and Kalindra's
  crests and banner; the studio closes the top of a walled part another stands on (`closeSteppedTops`). New check
  `check_part_gaps.py` (`parts.gap`, `parts.open_top`, every L4 sketch; kept lines in `check_part_gaps_kept.yml`).
  X1 p061's grass hump: the north-east well's level pad reached node 62 under the town wall's batter; the well and
  the woodshed moved 0.4 west.
- **F100 short stairs, high sills.** The studio's stairs take a `top`; X2's four quay flights run to the terrace
  (the wall's gaps flush with their cheeks); Tito's Chapel and a quay house get stoops; D3's closed huts too.
  `town_fit_check.py` `stairs.head_gap` (a flight up to a door reads the sill as its level) and `doors.high_sill`.
- **F101 mouths on a hump.** Aprons at the floor before X1's orc caves and Clan King's shaft (the shaft's floor 64
  lower, level with the north road graded past it), X4's eyrie (its path now ends below the apron), X5's warren and
  XD-10, D4's lair. `door_check.py` `mouths.apron`.
- **F102 / D-250 doors.** Nystor's boathouse, Saul's hermitage, Ector's cabin, Falista's hut, the mill, D3's fruit
  huts, X3's eel hut show their kit's door; Arnold's Gym's lean-to takes timbered bays. `town_fit_check.py`
  `buildings.no_door` (D2's two blockhouses pending its next rebuild).
- **F103 / D-251 the X4 falls** (sub-agent): a rock cliff with a lip and a shelf, the pool flush; the studio clamps every
  sheet to its rock gap and closes the crags' feet (`OutdoorFalls.cpp`, its test); `check_falls.py`
  (`falls.sheet_past_rocks`, `falls.no_source`, `falls.slope_water`). **D-254**: the cargo box aboard a timber wreck
  on a sandbar in the river's bend.
- **F104 monsters stuck on props.** Scenarios `tests/scenarios/xeen/xd03_spider_geode_slot.yml`,
  `xd03_p094_dwarves_flambeau.yml` (failed before, pass after), `xd27_p091*`, `xd27_p092*`, `x1_p062*`, `x2_p075*`,
  `x4_p087*` (pass: there the monsters stop at the melee reach, not at a prop). New check `check_prop_slots.py`: a slot
  between two props is closed (0) or wider than the widest walker's body; XD-03 and XD-27's slots opened; 53 slots on
  18 dungeons not rebuilt are `pending` lines in `check_prop_slots_allow.yml` until each map's next rebuild.
- **F105 / D-252 signs.** Every temple but D6's hangs a sign (`house_signs.py`: temples no longer exempt; D6's
  Temple of the Dead is `PENDING_SIGN` until its next rebuild).
- **Install scripts.** `a5_install_baked.sh` and `a6_install_baked.sh` install the bake's `<map>.landshade` with it
  (X3's install had left the old one over the new lighting).
- **regressions.sh** runs `check_props_support`, `check_prop_overlap`, `check_prop_slots`, `check_open_interiors`
  (and `--glb` on 7dec21), `check_falls`, `check_part_gaps` and `house_signs`, and the scenarios
  `xd03_spider_geode_slot`, `xd03_p094_dwarves_flambeau` and `d1_yog_death_warbound`.
- **D1: Yog's death (D-255, CHANGES_FOR_BUILT_MAPS).** Wired in this pass (`evt:yog_death`). The event names Yog by
  the legacy monster id, one row less than his stats row 11103 (the runtime adds one): with 11103 no actor matched and
  the hook fired on arrival, turning the Sardaj hostile before anyone spoke (D1's walk caught it).
  `tests/scenarios/xeen/d1_yog_death_warbound.yml`.
- **Arrivals.** XD-03's way out lands 28 over X1's new shaft apron (`xd03/L4/project.yml`); X5's XD-10 south landing
  stays 32 over the land, its recorded offset follows the apron (`check_arrivals_outdoor.yml`).
- **Checks after the installs:** `regressions.sh` (on `build/game/openyamm`): 135 pass; two fail and neither is this
  round's: `openyamm_runtime_tests` (a binary of 12-16 that cannot read the MM9 `modifiers.yml` of today), and
  `check_arrivals_outdoor` (the two arrivals above, fixed afterwards: 0 errors). `check_faces --check` 0 not kept,
  `town_fit_check` 0, `door_check` 0, `check_part_gaps` 0, `check_props_support` 0 errors, `check_prop_slots` 0
  errors (53 pending), `check_falls` 0, `house_signs` 0 errors, `stale_bakes` 0, `build_world --check` 0 differ.
  Every rebuilt map's L4 playtests passed before its install. Pins resolved with their after pictures, but X1 p38.
- **Left open.** X1 p062 (x1 p38): the scenario passed 2 of 3 runs; in the third one skeleton waited at the
  signpost's corner behind the other (engine avoidance, D-208/D-209), answered on the pin. X4's wreck reads as planks
  more than a barge; X4 p088/p090's pinned poses now stand inside the new cliff (the sub-agent's shots
  `output/xeen_fb/p11_lane/x4_falls/shots_v9/` show the falls). The two gate arches' soffits (A1). X1's shaft head:
  a thin dark line where the hill meets the east wing's coping (p082 after). 53 indoor prop slots pending.
