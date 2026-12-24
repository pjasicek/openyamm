# D6 The Forbidden Zone, L4 (2026-11-21, A6 sub-agent)

Built from the approved L1 (`../L1`, written by `level_generation/xeen_art/phase5/d6_brief.py`) with D-49's and
D-50's changes. Lane rules: `docs/xeen/lanes/README.md`.

## How it is written

- `output/studio_cal/d6/tools/gen.py` writes L2, L3 and L4 (project, plan, sketch, atmosphere); never edit them by hand.
  `output/studio_cal/d6/v.sh`: gen, fmt, validate L2-L4, build into `output/studio_cal/d6/build`, measure.
- `tools/measure.py` (from D4's), `tools/gen_walk.py` -> `playtest.yml`, `tools/gen_hostility_d6.py` ->
  `playtest_hostility.yml`, `tools/tour.py` + `look.sh` (tours), `stage.sh` / `walk.sh` (pre-test stage).
- Install only through `output/studio_cal/a6/install_baked.sh xeen_d6 docs/xeen/briefs/d6/L4
  output/studio_cal/d6/build output/studio_cal/d6/present/bake_profile.json`, then `present/redo_minimap.sh`.

## What was built

- **Castle Alamar** on its mesa (floor 2,304) in a horseshoe moat of lava (`lavtyl`, 1,550) open to the south: a curtain
  wall, four square towers (seven storeys), a keep (nine storeys) and a gatehouse, in the Control Center's seamless dark
  teal wall `swll4dk` with one lit `xaenergy` panel in a bay of every storey face, an `xahull` plating crown band once
  along each top (xahull is `trim_u`: it may not repeat up a face), `gn_mtl03` roofs and trim. The gate is a hinged
  pair of `swdoora` (the second leaf mirrored), m33.castle_door's line; DD-17 sealed until it exists. Four energy
  pylons (`xaenergy`, the conduit once per face) on the approach ramp only, `xafield` curtains along each side of the
  ramp. **Ruin state** (set:alamar): every whole part hidden and the ruin parts shown on load when m33.done (111662):
  `xahullbn` stubs (the studio's `ruin` word), the fields dark (hidden), FD-01's stair (a pit in the broken
  gatehouse's floor, m39.depths_door, sealed until FD-01) on DD-17's gate spot.
- **The D-50 travel pyramid** outside the moat's mouth (56.5, 62), `gn_mtl02` cladding, its click
  `Xeen.travelPyramid("alamar_gate")`; `entrance:xd17_pyramid` beside it, no marker within 2,000 (keep-clear).
- **Corak's pod** nose-up in the lava lake at (72.5, 67.5): a 12-sided hull 640 in radius of `xahullbn` under a
  `gn_mtl03` nose cone, its round hatch (`a2c`, one leaf) turned south-east toward a tongue of black rock; the hatch
  is m29.pod_door (A3: the fail line until lava_cooled) into DD-16's `entrance:d6_hatch` (live). **The crust**: a pier
  of cooled rock (`voltyl` deck, `vlcwl1lg` sides) at 1,466 over the lava from the hatch to the tongue, hidden until
  `lava_cooled` (111564) shows it on load. DD-16's way out `entrance:dd16_hatch` lies on it 384 before the hatch,
  facing south-east, at the whole cell (74, 69) = (5120, -2560); **but the studio writes a named arrival at the
  terrain's height (the lava bed, 1,440), not the crust's 1,466, and sketch points take whole cells only**, so a party
  sent there burns (A7, session 15): DD-16's exit keeps A7's measured crust point (5076, -2516, 1466) until A1 lets an
  outdoor arrival stand on a structure's top (request, session 15). Sheltem's pod upright in its crater (78, 38), `swll4dk` hull, d6.sheltem_hatch's line.
- **Necropolis** (A4's d6.yml 4751-4762): walls of t09 ashlar 704 high with battlements, square corner towers, a
  gatehouse with the `xnpgate` crest once over the gate; the gate a 256 x 256 opening with two leaf pairs of
  `chb1dl`/`chb1dr` (128 each, the picture once): outside they ask d6.necropolis_gate (item 12336; else A3's refusal),
  inside they are always open (D-49 change 8). The guild and the temple two-storey halls with double doors (t09a03a,
  two leaves), the market, the embalmer and the Warm Barrel cottages, six tombs of Zokarr's Tomb stone (twb2, twb1
  caps); the Square of Mourning paved, the mirror (`thing:np_mirror`, 4756) with the talking skull (d6.skull) one
  spot, the three Books of the Dead (lecterns with `xnpbook` once on each top; d6.book_dead_1-3), the barrel by the
  Warm Barrel's wall (beside its door), DD-21's crypt stair (grille pair gkp103a, sealed until DD-21).
- **Griffin Pass** (64, 96): Ambrose (5512, D-52 row 11917) and the Tethered Griffin (11913) in group 6, hidden on load
  by m25.camp_gone after m25.done; the tent and the fire stay. m25.flight (his topic) moves itself to DD-14 (A3).
- **The wilds**: obelisks.d6 on Obelisk Knoll; the Fountain of Super Resilience (+100 HP daily) and a pilgrim's pack;
  three genie lamps (`Xeen.genieLamp`: d6_pinnacle on a basalt plinth, d6_islet on the islet, d6_crag); the archers'
  camp (three tents, a fire, the strongbox; the burn question on the standard beside it, d6.archers_camp); DD-10C's
  adit (an open cave mouth, sealed until DD-10C), two boarded mines, the prospector; the griffin's nest; the broken
  pyramid (ruin, no click); the Well of Warding (+20 four resistances until rest, daily); the Ancient locker; the
  pilgrim's cart; the zone sign (d6.zone_sign); the empty climbers' camp (a tent, no click: no Freeda); a roofless
  watchtower of the dead; the cinder vent, an Ancient spar and wyrm bones in the cinder plains (landmarks, no click);
  the lava falls (`xeen_lavafall`) where the Slag Run and the north falls pour over the rims.
- Rim rule `{cliff_x: 24, cliff_y: 24, fall: death, sides: [north, west]}`; sky xeendark1 (A3's Lua stage); atmosphere
  `ash: 40`, `view_distance: 1.8`.

## Monsters (A2's rows)

- Markers: 33 (E1 gazers 17 in the Ancient field, slot 1; E4a/E4b griffins 8 + 8 on the southern peaks, slot 2).
- Placed: 14 lava dwellers (Lesser Fire Elemental 11620 x11, Fire Elemental 11621 x3, A2's D-58 names; leash 1,024 over the lake and shores, none within 2,500 of the hatch's
  way out with its radius), 12 archers (11104 x9, 11105 x3), 18 robots in nine groups (11610 x16, 11611 x2).
- **42 markers (D-49 Q8) became 33 markers + 18 placed robots**: the studio's markers carry no group, so D-49 change 7's
  hide on load (D-36's coven pattern) needs the robots placed. Hostiles at load stay 110; the robots never refill.
  Slot 3 (Xeen Robot) of row 9113 is unused by markers.

## Measured (`tools/measure.py`, build of 2026-11-21)

| Figure | Target | D6 |
| --- | --- | --- |
| Hostiles at load | 110 | 110.0 (33 markers x 2 + 44 placed) |
| Kill XP per member | 71.1k (D-49: 73.4k) | 73.3k |
| POIs (D-20 census) | at most 28 | 27 |
| Outdoor chests | 4-10 | 6 |
| First fight from D1 (south_road) | 2,000-6,000 | 4,671 |
| First fight from DD-10C's adit point | under 6,000, no marker within 2,000 | 3,508 (placed archers' camp nearer than any marker) |
| Pyramid arrival | no marker within 2,000 | 3,367 to the nearest fight |
| Hatch way out | no lava dweller + radius within 2,500 | checked in gen.py; 4,471 to the nearest fight |
| Town buffer (Necropolis doors) | 2,500 | 3,168 |
| 6,000 rule | none over 6,000 | farthest 5,910 (62, 83); 0 tiles over |
| Quiet land (over 3,000 from a fight) | at least 1/3 | 0.49 |
| Relief inside the box (land, lava and rim out) | at least 2,500 | 800-3,520 (2,720) |
| Encounter areas (4,096 squared) | 6-30 | E1 19.6, E4a 9.3, E4b 10.3, E2 robots 6.5 |
| Roads | 1-4 % | 2.7 % |
| Model triangles (tools/tris.py) | - | 12,347 (10,737 shown at load, 1,610 hidden: the ruin, the crust, FD-01's stair) |

- **Spacing:** the median POI spacing of about 4,050 is accepted (D-49 change 5, as X7's 3,280): 22-28 POIs on this
  much land cannot reach a 1,300-2,600 median.
- **Four-map corner:** the installed D1 and D2 disagree at the four-map point (2,176 against 2,496); there is no
  crossing there; it is left as is. D6's x 109 column carries `edge_d5_d6.json` for y 0-109 (y 106-109 = 2,636 / 2,440
  / 2,260 / 2,176); the y 109 row repeats D1's installed y 19 row.

## Tests

- `oymap audit ... --reach --solve --dressing`: 0 errors, 0 warnings.
- Installed with its bake 01:22:30 (a6/bake_xeen_d6_012045); not stale. Walk (`playtest.yml`, 263 steps) 2/2
  (run/walk_g1, walk_g2) and hostility (run/host_g1) pass on assets_dev. `oymap audit xeen_d6.odm --world xeen --assets
  assets_dev --dressing --lights --doors --textures`: 0 errors, 0 warnings. towns.py --strict exit 0. Minimap
  installed.
- **The crust (D-49 Q4, A1 confirmed at merge point 21):** a party set over the hidden crust falls into the lava and
  burns (400 -> -52 HP in 6 s); with lava_cooled the crust is shown and a party on it keeps 400 HP for 6 s.
- Session 14 (A6 lead): the walk (`D6_WALK_FLIGHT=1 tools/gen_walk.py`, 301 steps) also takes Ambrose's flight to
  DD-14 (A3 switched `Xeen.onMap` to `evt.GetCurrentMapName`), crosses the east edge to D5 and back over the border
  pass (y 64) and the south edge to D1 and back (A3's travel rows, 7 and 5 days), landing on `entrance:east_pass` and
  `entrance:south_road`; the Necropolis Guild and the Grave Market (A4's hours 21:00-6:00) show the hours line by day.

## Texture fit exceptions

- None flagged by the audit. xahull appears only as one 256 band per wall top (trim_u).

## Dressing exceptions

- None flagged.

## Town feel exceptions

`town_feel.py xeen_d6.odm --world xeen --assets assets_dev --small` (5 services, D-20): 9 figures outside the shipped
ranges, each kept:
- Road or dirt cells in town 1.0, flat terrain share 1.0: the city of the dead stands on one paved terrace (L1's 1,650);
  no grass grows in the Forbidden Zone's ash.
- Trees in and around the town 0: the Darkside's volcanic waste has no living trees (dead swamp trees on the plains).
- Enterable residences 0: the six tombs are A4's residences 4757-4762 with doors; the checker counts by house_data's
  kind (A4's generator).
- Monsters near wild roads 0.02, wild group spacing 3,338 / variation 0.28: few and strong (D-49 Q8), the fights in
  two placed camps, the robots on the mesa and the birds on the peaks; the roads run through the quiet flats.
- Wells and fountains 2: the hot spring's fountain and the Well of Warding; the lava land has no other water (D-40).

## Open items

- DD-10C's adit (session 14): the mouth centred in its timber frame (it stood a cell west of it), its shell in
  `vlcwl1lg`, the frame at the mouth's front, the crag from y 98 at 3,584 (peaks 3,700/3,600) so no sky shows behind the
  mouth from the north, the boarded mines at the crag's foot (`tour/s14adit2`).
- Castle Alamar at night (session 14): `xaenergy` (the cyan strips and green lights glow, always) and `xafield` (glowing
  throughout) have surface maps (`level_generation/xeen_art/nightglow/`); with Settings' Surface materials on, the
  windows read as lit cyan slits at 20,700 and the ramp's fields glow (`pics/sheet_s14night.jpg`). With the setting off
  (its default) the castle stays dark at night.

- Ambrose's row 11917 is live (D-52). The D1 and D5 edges are walked both ways (session 14).
- D1's `entrance:north_road` (64, 19) lies past the travel line (about 22,528 from the middle): a party arriving from
  D6 that steps north is asked again at once; D1's next install moves it to y 21 (A6).
- D5 is installed: the east edge is in the frame (no sign). Session 18 (installed with bake 05:58): DD-10C's adit,
  DD-21's crypt stair (`entrance:d6_stair`) and Castle Alamar's gate (`entrance:d6_gate`) are live. The gate asks A3's
  `m33.castle_door` words as its question ("... Enter?"; the hook's own message box before a move never asked; since
  session 24 Yes/No buttons whose own text is that line, D-72, as the adit's "A timbered adit into the mountain.
  Enter the Mine?"), Yes moves into DD-17, whose `m33.arrival` refuses a party without the Soul Box and sets it back at
  `entrance:dd17_gate`; the walk checks No, Yes and the refusal, and goes in and out of DD-21 and DD-10C. FD-01
  phase 6.
- Session 19 (A6, 2026-11-21): DD-22 live. Sheltem's hatch (event 44) calls A3's `d6.sheltem_hatch`: before `m33.done`
  its sealed line (the party stays), after it the status line and into DD-22's `entrance:d6_hatch` (0, -832, 0); DD-22's
  hatch (its event 19, "Exit Escape Pod 2?" OK) sets the party down at `entrance:dd22_hatch` (7168, 12288, 1952)
  facing south. The walk checks the sealed line, then in and out with `m33.done` set.
- AU's beds (`output/studio_cal/a6/beds/xeen_d6.yml`, from level_generation/sounds/xeen_20261120/review/beds/d6.yml) are in; `sound:alamar_hum` (scene key 1) is switched off by evt:alamar_hum after m33.done.

## Doors and arrivals for the other lanes (world X, Y, Z, facing: 0 east, 512 north, 1024 west, 1536 south)

- `entrance:dd16_hatch` (A7, DD-16's way out): (5076, -2516, 1466) on the crust, facing 1792 (south-east); the
  studio's whole-cell point is (5120, -2560).
- `entrance:dd17_gate` (A8): (-6656, 4608, 2208), facing 1536. `entrance:dd21_stair`: (17408, -11776, 1664), facing
  512. `entrance:dd10c_adit`: (-9216, -16384, 2624), facing 512.
- `entrance:xd17_pyramid` (A3 PyramidArrivals.alamar_gate, A5): (-5120, 1024, 1856), facing 512.
- `entrance:necropolis_gate` (A4): (13824, -6656, 1664), facing 1536; the mirror is `thing:np_mirror`.
- `entrance:south_road` (D1's edge): (0, -20992, 1824), facing 512. `entrance:east_pass` (D5): (20992, 0, 1696),
  facing 1024.

## D-58: the fall from D7 (A6, 2026-11-21, sixteenth session)

`entrance:d7_fall` at (13824, -7680, 1664), facing south, on the Necropolis square, 740 from the mirror (zone A1-B2, `d7_ab12`). Checked against the installed map (`output/studio_cal/a6/s16/fall_points.py`): a whole flat cell (the 3 x 3 nodes level), no water or lava, no decoration or wall within 256, no hostile with a ranged attack within 5,888 (placed actors and spawn markers with their slot monsters). The entrance is kind `both` in the plan only so that it does not become the party start (the studio takes the first `arrival`). The map and its scene are unchanged by the point (byte-identical), so only the studio sidecar was installed and the bake stays valid. The fall tests (D-54's shape) run from D7.

**Merge point 25 (A6, 04:00):** with A1's oymap 03:57:50 an outdoor named arrival on a structure's walkable top stands
on it: `entrance:dd16_hatch` is now (5120, -2560, 1466) facing 1792 (south-east), on the crust, no point moved; the map
and the scene are byte-identical, so only the sidecar was installed (bake valid). `entrance:d7_fall` and
`entrance:necropolis_gate` rose to 1,672 on the square's paving. Walk 2/2 and hostility pass on the 03:57:50 game from
assets_dev (`output/studio_cal/d6/run/mp25_*.log`). DD-16's exit can now name `entrance:dd16_hatch` (A7).

## D-85: missile range round Ambrose (A6, 2026-11-21, thirtieth session)

- Measured (`output/studio_cal/a6/s30/d85.py`): the seventh west griffin marker stood 4,433 from Ambrose (5512).
  Moved, slot kept: `pop:west_griffins` 7 from (55, 101) to (47, 102) (6.3 cells from DD-10C's adit return, D-49's
  2,000 kept). Warning left: west griffins 6 at 5,201. The D1 arrival's first hostile is now east griffins 6 at
  5,689 (the Tethered Griffin, 4,749, is Ambrose's own and peaceful). `gen.py` refuses a circle within 5,120 of Ambrose
  (west griffins 6 excepted: its circle reaches 4,345 but its marker stands at 5,201).

## D-87: the field eyes off Sheltem's hatch (A6, 2026-11-21, thirty-first session)

- Slot 1 (Floating Eye: Paralyze by missile; Terrible Eye: Insane) is a ranged disabler: five field markers stood
  3,024-5,370 from `entrance:dd22_hatch`. Moved, count and slot kept: `pop:field_gazers` 7, 8, 11, 12, 15 from (70, 34),
  (84, 32), (72, 42), (84, 40), (76, 49) to the field's rim (66, 31), (92, 31), (70, 53), (91, 46), (80, 54), and 17
  from (100, 53) to (99, 52) (its circle reached into 5,888 of the D5 arrival). Built: the nearest eye 6,608 from any
  arrival point or giver; kill XP 73.3k unchanged. `gen.py` refuses an eye circle within 5,888 of `D87_ARRIVALS`.
- Kept by D-87: Ambrose 5,201 (west griffins 6, melee).

## S32 (2026-11-22, A6 32nd session: merge point 41 and the feedback fixes)

Rebuilt on merge point 41, installed with its bake 01:11: the gate's whole `swdoora` per 256 leaf (doors.part_picture 0). F16: Alamar's gate checks Corak's Soul Box before the move (m33.arrival's refusal on the status line; DD-17 no longer throws a party out), then the window with row 5049; the adit's Yes/No gone (row 5040). F10: the eye at (74, 27) to the north-west corner (28, 28): 738 -> 499 tiles. Walk (gate with and without the Soul Box), hostility, daily pass; audits 0.

## Rim rebuild (agent xeen-rimmap-b, 2026-11-23; U-12, D-109, D-114, F28; run files output/xeen_rimmap_b/d6/)

- **The void and the burnt hull.** The rim sea is `void:rim_sea` (`terrain.void`); 64 hull pieces along the north
  and west rims, one in three on the burnt plating (`*bn`). The two lava falls stand on the land's edge
  (`lavafall_1` (44, 24.02) pouring north, `lavafall_2` (24.02, 51) pouring west). D-114 (no spillway for sand and
  lava): their gaps hold plain burnt faces (`xeen_hullfbn`, new), so from the void the lava pours in front of hull
  (`cap_extra/05`, `06`, `08`). From the land the falls show as the lava river's glowing lip (`03`, `07`), as before.
  Rescue: 24 return points along both rims. Campfire events (Ambrose's and the archers' fires, D-104) come with it.
- **F28: the Necropolis gate on its road.** `NP_GATE` and `NP_ARRIVAL` 91.0 → 91.5 (the gate lane on x 91 lays the
  tiles 91–92); gatehouse, walls and leaves follow; `gen_walk.py`'s four gate poses and `tools/xeen/town_walls.yml`'s
  seal moved with them. `town_fit_check` 0 (was `gates.road_off` 249 off); the entry is dropped from
  `tools/xeen/town_fit_pending.yml`. Picture `cap_extra/01-gate_from_road.png`: the cobbles run into the arch.
- Kit fix found here: a hull piece on the map's last cell (centre 127.5, refused by validate) is skipped
  (`common/rim.py`; X5 and D2 had the same piece).
- **Checks** (private root): audit 0 errors (5 kept back-to-back warnings: the pods, the gatehouse, the wall joint,
  all kept by `check_faces.py`), `void.occupied` 0, door_check 0, wall_check 0, town_fit 0, D-85/D-87 0, empty zones
  pass, props support 0, check_wild clean, check_faces clean, house signs 0. town_feel: 10 figures outside.
- **Tests**: walk (377 steps), daily and hostility 2 of 2, `d6_ambrose_flight`, `hooks_d5_d6`.
- **Pictures**: `output/xeen_rim/after/d6/` (clear weather; against `output/xeen_rim/before/d6/`),
  `output/xeen_rimmap_b/d6/cap_extra/`, sheets `output/xeen_rimmap_b/d6/sheet_extra.jpg`, `sheet_rim.jpg`. The void
  stays dark under the Darkside haze.
- Side quests crossing it, normal and `--reload` (2026-11-23, after the installs): pass (rim doc §6, map agent MB).
  Story segments and promotions: held for the orchestrator's single chain run after all 12 rim maps.

## D-142, D-157, D-162, F59, F63, F66 (2026-11-25, `xeen-fb4-outdoor3` sub-agent D)

- `gen.py d142_enforce()` (common/d142.py, per slot): 6 circles moved: three west griffin circles off DD-10C's adit
  (2,441-3,012 < 4,096; the old D-85 exception west griffins 6 now 7,380 from Ambrose), east griffins 5 off DD-21's
  stair (4,092), two eye circles off the field tracks (D-157). A moved circle keeps build()'s rules (town doors,
  Ambrose, the arrival clearances, D-87.3's 5,888 for the eyes) and F63's 768 from the bounds and the hull.
- Not moved (DECIDE 2026-11-25): Alamar's robots, groups 14-19 (2,985-4,924 from DD-17's gate / FD-01's stair and the
  XD-17 pyramid, 5,888 needed: only the mesa's north rim behind the castle is far enough) and the lake's fire
  elementals, groups 1-4 (no lava 5,888 from both DD-16's hatch and the pyramid but a thin north-shore strip). They
  stay `check_d85` warnings and D6 stays out of `check_arrivals.D142_EXITS` until the decider rules.
- F59: the cinder vent sinks 32 (its foot hung 26 over the cinder slope), the smoke with it. F66: the second tavern
  barrel to (84.25, 82.25) (it stood through the tavern's corner). F63: the nine archers round the fire between the
  tents, (35.0, 85.9) spread 1.0 (the fifth stood inside the first tent).

## D-164 (2026-11-25, agent xeen-fb4-outdoor4; installed with its bake 11:41)

- Alamar's robots: groups 14-19 on the north half of the mesa (`ROBOT_SPOTS`: east flank (58.6, 44), north rim
  (54.8, 39) for the Annihilators, (47.4, 39), (49.3, 37.9), west flank (41.6, 44), (43.2, 42.6)); 11, 12 stay; 13 from
  (58, 40) (one robot in the moat at 1,536, one on the cliff at 2,089) to (57.9, 42.4) under the north-east tower. 16
  Patrols + 2 Annihilators, every robot 0.69+ cells inside the mesa's edge on its top (2,264-2,299). Nearest robot
  6,586 from DD-17's gate / FD-01's stair (was 3,118), 9,291 from the XD-17 pyramid (was 2,731). gen.py refuses a
  robot spot under ROBOT_CLEAR (5,888) and its spread from either, prints one under ROBOT_AIM (6,400).
- The lava dwellers (14, leash 1,024): group 1 in the moat's east arm (63, 46), group 2 in its west arm (36.5, 46)
  spread 0.8 and its Elemental (37, 43.5), groups 3 and 4 on the lake's north shore ((67.9, 57.8), (66.8, 58.5) spread
  0.5; their Elementals (69.5, 57.6), (68.8, 57.3)). `LAVA_CLEAR`: every home 6,144 and its spread from the DD-16
  hatch, the pyramid and the gate (the drawn point and its built whole cell), replacing D-49 (4)'s 2,500 hatch rule.
  The shore's band is narrow: x 67.6-68.2 at y 57.8 for a 0.5 spread. Nearest: 6,275 from the hatch, 6,598 from the
  pyramid. `tools/xeen/check_reach.yml` keeps groups 1, 2, 4 (fliers over the lava; group 3 now stands on the shore).
- `xeen_d6` is in `check_arrivals.D142_EXITS`; no kept groups; `check_d85` 0, `common/d85.py` 0 FF and 0 FFW lines.
- First fight, headless (`output/xeen_fb/p4_outdoor4/d6/fight/`, an immortal level-30 party set down at each arrival,
  every placed hostile logged for 60 s): at the gate the nearest robot stays at 6,586 and none targets the party in
  the minute (inside D-15's 4,096-8,192 band; no ambush, so no mesa leash); at the pyramid the nearest lava dweller
  stays at 6,597. Captures `output/xeen_fb/p4_outdoor4/d6/tour/`.
- `gen_hostility_d6.py` reads a build's scene (argv 1) or the installed map's: it read the lane's stale
  `output/studio_cal/d6/build` and kept the old elemental homes. Rerun it after an install (regen.py runs it before).

## F80/F82/D-203: pins p2, p5 and p1 (2026-11-27, agent `xeen-fb6-outdoor-d56`)

- p5 "tower is floating": Alamar's north-east tower (whole and ruin) stood at the mesa's lip with its walls ending
  128 under the floor; the land at its north-east corner fell to 1,920, so the cliff's foot showed open air under
  the corner. `common/wild.py building_feet` (every outdoor map, a building with a `floor`) gives it `foundation` 512
  (the lowest land 32 outside its walls, + 32). New rule `tools/xeen/town_fit_check.py houses.foot_gap`; the tower's
  `houses.plinth` keep in `town_fit_kept.yml` reworded.
- p2 "make it clickable" (the archers' fire): the fire had D-104's event; a scattered rock (`scatter:rocks_cinder`)
  stood 83 from it between the fire and the camp and took the crosshair. The camp's terrace is cut out of the cinder
  plains' three scatter polygons. New check `tools/xeen/check_click_clear.py` (`click.crowded`). The archers' burn
  was a typed "Destroy? (Yes/No)": now a click (D-144) that hides the three tents, also on load
  (`evt:archers_burned`, 116200; D-152).
- p1 (D-203 item 1): the guild, temple, market, embalmer and tavern take the town door, one `xvtdoor` leaf 128 x 256
  (`common/classic_kit.py` town_door; the halls' `door_height: 288` and `arch: round` removed here).
- The Sardaj cliff (79, 107)-(89, 107), drop 1300, is gone: its foot was a slot down to 0 along the D1 border
  (`check_cliff_feet.py cliffs.trench`); the land function already falls there.

## The boarded mines set into the crag (agent xeen-fb7-outdoor, 2026-11-27; run files output/xeen_fb/p8_outdoor/d6/)

- The crag's foot rises 896 over two cells at the mouths (2,688 at row 96, 3,584 at 98): the two `doorway` frames, 128
  deep, stood with their tops 183 over the slope behind them (`output/xeen_fb/p7_outdoor2/after/d6/01-d6_mine1_close.png`).
  `MINE_DEPTH` 448: each frame reaches back to row 97.8, where the land stands over its top. New check
  `town_fit_check doorways.proud` (a doorway on a slope whose frame top stands over the land behind it): D6 0.
- Installed with its bake 10:07:04; installed checks 0 (door, wall, faces, wild, fit, d85, reach), second regen
  identical. Stage: audit 0 errors, door 0, fit 0, faces 0, reach 0; walk, hostility, `d6_ambrose_flight`,
  `hooks_d5_d6`, `d5_d6_pin_clicks` pass; two builds identical.

## The ruin's floors, the adit's throat, Alamar in hull plating (agent xeen-fb8-outdoor-odm, 2026-11-30; pins p6, p7, p8; D-215, D-216, D-219; run files output/xeen_fb/p10_outdoor/odm/d6/)

- **p8, "The ruin of Castle Alamar": the black floor (F88).** Cause: the outdoor lighting is baked once, from the load
  state (the whole castle), and `bake_outdoor.py` lets every face visible at load shade the land: the land under the
  roofed gatehouse, keep and towers is baked black, and the roofless ruin shown by `evt:alamar_ruin` let it show. Fix
  (`d6/gen.py` `ruin_floor`): a plate floor (`gn_mtl03`, `kind: platform`, hidden, in the ruin's ids) inside each
  ruined piece: `thing:alamar_ruin_floor_gate`, `_keep`, `_nw`, `_ne`, `_sw`, `_se`; 12 over the mesa (4 over the
  sills of the walls' gaps) and 8 in under the walls' inner faces (in the plane of the inner faces, or level with the
  sills, the floor flickered with them: the stage gate found 255 pairs on the first try). The whole castle's baked
  shade on the land round the ruin stays (a darker ring round the keep): the bake REQUEST of the round's report.
- **The ruin's curtain wall is 112 thick** (was 128): its sides lay in the planes of the ruined gatehouse's wall joints
  where its ends run into the gatehouse (2 pairs of faces in one plane, 24,064 sq units each: a flicker in the ruin
  that `check_faces.py` never saw, since it skipped faces hidden at load).
- **p7 and D-219, the adit.** The crag's terrace (slope 2) raised row 97, the ledge's last row, to 3,136: the slope ran
  through the adit's throat (280 over its floor at the dark face) and the two boarded mines stood half-way up it,
  their sills 448 over the ledge. `LEDGE_RUN` (a terrace of the sketch only, after the crag): row 97 at 2,688 from x 42
  to 50, so the ledge runs to the crag's face (896 up to row 98). The adit: `floor: 2688`, `mouth: {width: 512,
  height: 448, depth: 256}`; `thing:adit_frame`: posts 448 high, their inner faces 576 apart, the lintel on them, their
  backs 8 inside the shell's front. `door_check.py` `mouths.small` and `mouths.choked`: 0 on D6 (were 2).
- **The boarded mines** stand on the ledge (`town_fit_check doors.no_ground` 0, was 2): same cause as the adit.
- **p6 and D-216, "the mirage".** `ALAMAR_TEX` wall, posts and gable and the curtain wall's `wall` are `xahull` (were
  `swll4dk`); `square_tower`: the top storey is roofed and the crown stands `CROWN_BACK` 128 in on every side (keep
  1,280, towers 512). Measured at the pin's pose (mean luma, sky minus wall; the same sky, 163, in both captures):
  the keep 34.4 before and 29.9 after, the curtain wall 29.4 before and 24.1 after: xahull is the lighter picture, so
  the castle reads a little paler in the haze than before, and the curtain wall falls just under D-216's 25. The
  silhouette steps in and the whole castle matches its ruin. Said to the orchestrator (DECIDE).
- **D-215:** `thing:ancient_locker` is `chest_kind: ch5` (MM6's Ancient chest).
- **D-220:** nothing here: D6's `atmosphere.yml` says `weather: {}` and `ash: 40`; the rain column is A2's map row.
- **Kept (`tools/xeen/check_faces.yml`, `staged.shade`):** the archers' three tents: burned (the standard's click,
  `evt:archers_burned`) each leaves the soft black square of its baked shade, which reads as its scorch mark
  (`output/xeen_fb/p10_outdoor/odm/before/d6_sheet_c.jpg`). Scorch patches (platforms) were tried and dropped: on the
  camp's uneven land their tops lay on the ground (`faces.on_land`).
- Sheltem's pod: its hatch stands 92 over the crater floor on the pod's skirt, a level step the party climbs: not a
  `doors.no_ground` (that rule is ground falling away from a sill, or a sill over the party's step of 128).
- Installed with its bake 14:24:58; two builds identical; stage: gate (faces 6 kept, town_fit 0), audit 0 errors, door
  0, reach 0, daily, hostility, walk, `d6_ambrose_flight`, `hooks_d5_d6`, `d5_d6_pin_clicks` pass; installed checks 0
  (door, wall, faces, wild, fit, d85), second regen identical. Pictures: `output/xeen_fb/p10_outdoor/odm/after/pair_d6.jpg`
  (original, before, after for p6, p7, p8), `after/d6_sheet_a.jpg`, `after/d6_sheet_b.jpg`; before:
  `before/d6_sheet_a.jpg`, `_b.jpg`, `_c.jpg`.

## D-227 and D-238: Alamar's darker hull, the bake without the hidden models' shade (agent W1 xeen-sl-bake, 2026-12-01; run files output/xeen_fb/p11_w1/)

- **D-227.** `ALAMAR_HULL = 'xahulldk'` in `d6/gen.py` on the castle's walls, posts, gables, crowns (towers, keep,
  gatehouse) and curtain wall; panels, trim, roofs, the ruin, the pods' bands unchanged. `xahulldk` is `xahull` at
  45 % of its value (`level_generation/projects/xeen/common/hull_tone.py --check`; mean luma 36 at x2, xahull 80).
  At the p6 pose, `weather clear` (crop tower x 335-475 y 150-330, sky x 520-800 y 90-240 of the 1600 x 900 shot):
  sky minus tower 23.2 before, 30.3 at 55 %, 31.9 at 45 %: short of D-227's 35, and the decision stops at 0.45. D6's
  haze lifts the dark plates to a grey at that range; near (`d6_castle_south`) the hull is near-black teal and the
  lit `xaenergy` panels read.
- **D-238 (RQ-4).** `bake_profile.json` has `event_hidden_land_shadows: false`: the faces of every cog an event hides
  (the whole castle, the gate leaves, the fields, the archers' tents; cogs 7-14, 25, 27-31) cast no shadow on the
  land. The archers' burned camp leaves no black squares (its three `staged.shade` lines are gone), and the land inside
  the ruin is lit as open ground. The cost: while the castle stands it casts no shadow on the mesa either
  (`d6_castle_nw` in `output/xeen_fb/p11_w1/shots/xeen_d6_sheet3.jpg`).
- **D-241 (2026-12-01, replaces D-238's key).** The key is retired: the castle, the gate leaves and the tents cast at
  load again, and the bake writes `xeen_d6.landshade` with three land-shade states (Alamar 7-14 + 25, the gate 27 + 28,
  the camp 29-31) that the game lays over the land once their faces are hidden: the castle shades the mesa while it
  stands, the ruin and the struck camp are lit (`output/xeen_fb/p11_w4/shots/xeen_d6_sheet.jpg`).
- Rebuilt (regen: only the sketch's texture names changed), stage: `check_faces` (staged lines only, then kept),
  `door_check` 0, `wall_check` 0, playtest, daily, hostility pass; installed with its bake 08:43 and baked again at 08:47
  for the 45 % texture; installed: audit 0 errors, door, town_fit, wall, foot-gap, reach, arrivals pass,
  `stale_bakes.py` 0.

## For the next rebuild (2026-12-23, D-257, D-258)

- The generator now shows the hanging tower storeys' own stone from beneath (`classic_kit.py`): expect those models to
  change.
- `sheltem_pod` has a 1-unit slit at a wall corner; the studio's bay fix closes it.
