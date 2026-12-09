# Kore: monsters and kill experience per map

Written by `tools/derive.py` from `placement.yml`; do not edit. Placed = fighting monsters the map places (bosses included). Spawned = spawn markers at the middle of their slot's range, at the family's B row. Fixtures = bodies that do not attack (decanting banks, ice shelves, sensor posts, hung things, carpets). Scripted = arrive during a fight or an event (not in the total). Kill XP is what the fighting monsters pay; fixtures' XP is beside it. Budget XP = every sweep and every bank young the budgets allow.

| Map | Placed | Markers | Spawned | Total | Gardeners | Stock and herd | Bosses | Fixtures | Scripted | Kill XP | Fixtures' XP | Budget XP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| The Rind (A) | 74 | 19 | 60 | 134 | 31 | 102 | 1 | 0 | 0 | 0.36 M | 0.00 M | 0.03 M |
| Firstleaf (ODM) | 176 | 21 | 84 | 260 | 49 | 211 | 2 | 56 | 7 | 1.24 M | 0.11 M | 0.28 M |
| Lastleaf (ODM) | 209 | 27 | 80 | 289 | 82 | 207 | 2 | 49 | 4 | 3.53 M | 0.32 M | 1.10 M |
| The Lock (S) | 15 | 3 | 11 | 26 | 19 | 7 | 2 | 0 | 0 | 0.08 M | 0.00 M | 0.00 M |
| The Cold Stacks (M) | 43 | 1 | 2 | 45 | 24 | 22 | 1 | 0 | 1 | 0.17 M | 0.00 M | 0.00 M |
| The Rimeworks (M) | 46 | 3 | 9 | 55 | 24 | 31 | 1 | 0 | 0 | 0.21 M | 0.00 M | 0.00 M |
| The Glasshouse (M) | 42 | 2 | 7 | 49 | 14 | 35 | 1 | 0 | 0 | 0.24 M | 0.00 M | 0.00 M |
| The Apiary (M) | 73 | 3 | 15 | 88 | 11 | 77 | 1 | 0 | 0 | 0.38 M | 0.00 M | 0.00 M |
| Heartwood (L) | 50 | 14 | 30 | 80 | 15 | 64 | 1 | 0 | 6 | 0.50 M | 0.00 M | 0.00 M |
| The Aviary (S) | 37 | 3 | 12 | 49 | 3 | 46 | 1 | 0 | 0 | 0.42 M | 0.00 M | 0.00 M |
| The Granary (M) | 59 | 6 | 19 | 78 | 37 | 41 | 1 | 0 | 0 | 0.82 M | 0.00 M | 0.00 M |
| The Sunken Terraces (M) | 25 | 8 | 16 | 41 | 0 | 42 | 1 | 0 | 0 | 0.64 M | 0.00 M | 0.00 M |
| The Rot (M) | 36 | 8 | 20 | 56 | 3 | 53 | 1 | 3 | 0 | 0.83 M | 0.01 M | 0.00 M |
| The Byre (S) | 20 | 3 | 4 | 24 | 3 | 22 | 1 | 0 | 0 | 0.40 M | 0.00 M | 0.00 M |
| The Threshing Hall (L) | 67 | 12 | 33 | 100 | 58 | 42 | 1 | 0 | 0 | 1.17 M | 0.00 M | 0.00 M |
| The Sun Rail (M) | 33 | 6 | 16 | 49 | 49 | 0 | 1 | 0 | 0 | 0.73 M | 0.00 M | 0.00 M |
| Midsummer (L) | 40 | 7 | 14 | 54 | 44 | 11 | 1 | 0 | 3 | 0.83 M | 0.00 M | 0.00 M |
| **All of Kore** | 1045 | | | 1477 | | | | 108 | | **12.55 M** | 0.44 M | 1.41 M |

## Hesper, by the same rule (tools/hesper_xp.py)

Placed monsters from the installed scenes (outdoor) and the map projects' `objects.yml` (dungeons); spawn markers at the middle of the slot's count and the family's B row. Cinder Reach is the frozen slice map that Kreegfall replaced and is not part of the planet.

| Map | Fighting | Kill XP | Fixtures' XP (pods, eggs, hearts, columns) |
| --- | --- | --- | --- |
| Kreegfall | 300 | 1.28 M | 0.38 M |
| Imp Crucible | 35 | 0.12 M | 0.00 M |
| The Kennels | 20 | 0.16 M | 0.00 M |
| The Derelict | 11 | 0.10 M | 0.00 M |
| Spawning Pits | 32 | 0.20 M | 0.05 M |
| Hall of Sins | 158 | 0.99 M | 0.03 M |
| The Gullet | 51 | 0.31 M | 0.04 M |
| Ossuary of the Eaten | 43 | 0.29 M | 0.00 M |
| Vharakesh | 365 | 4.71 M | 0.33 M |
| The Hellforge | 81 | 1.17 M | 0.10 M |
| Hellwyrm Roost | 70 | 1.08 M | 0.00 M |
| Storm Spire | 80 | 1.15 M | 0.00 M |
| The Demon Gate | 62 | 0.93 M | 0.02 M |
| The Forsaken Palace | 60 | 1.11 M | 0.00 M |
| The Hive-Ship | 161 | 2.48 M | 0.14 M |
| The Brood Throne | 168 | 2.72 M | 0.23 M |
| **Fourteen dungeons** | | **12.81 M** | 0.61 M |
| **Two outdoor maps** | | **5.99 M** | 0.71 M |

Lane S's estimate of Hesper's dungeons, 13.41 M, **holds**: it is the fights (12.81 M) plus the fixtures (0.61 M), 13.41 M by this tool.

## The two planets, stage by stage (ruling 8)

For one member of a party of four: kills are shared, a Directive pays each member. Kills here include fixtures on both planets (like with like) and half of Kore's budgets, as lane S counts them. Directive experience per stage is lane S's (`systems/progression.md` section 2.1).

| Stage | Hesper kills | Hesper Directives | Hesper, a member | Kore kills | Kore Directives | Kore, a member | Kore / Hesper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. The Rind, D01-D03 | 1.21 M | 0.60 M | 0.90 M | 0.84 M | 0.65 M | 0.86 M | 95 % |
| 2. Firstleaf, D04-D07 | 2.74 M | 1.00 M | 1.68 M | 3.02 M | 0.90 M | 1.65 M | 98 % |
| 3. Lastleaf, D08-D12 | 10.61 M | 2.75 M | 5.40 M | 8.27 M | 3.20 M | 5.27 M | 97 % |
| 4. The Sun Rail, Midsummer | 5.57 M | 0.90 M | 2.29 M | 1.57 M | 1.90 M | 2.29 M | 100 % |
| **All** | **20.12 M** | **5.25 M** | **10.28 M** | **13.70 M** | **6.65 M** | **10.07 M** | **98 %** |

## Quiet round Cradles, type beds, halts and beacon lamps (third pass)

Lane W's cells (`world/outdoor.yml`). The rule is 3 cells for a placed group and 5 for a spawn marker; every group is kept 2 cells beyond that, and no group stands within 6 cells of an arrival point or the first look. Fixtures (banks, shelves, posts, hung things) are not hostile and are not counted. The tool refuses a group that breaks this.

| Map | Sites checked | Nearest placed group | Nearest spawn marker |
| --- | --- | --- | --- |
| Firstleaf | 19 | `fl.tree.felling`, 6.4 cells from Tree halt | `fl.mere.bees`, 10.5 cells from Lakeside halt |
| Lastleaf | 17 | `ll.terr.hydras`, 7.0 cells from Terraces halt | `ll.terr.wolves`, 8.5 cells from Cradle 9 |

## Where a sweep comes down

A sweep never arrives at a halt. It comes down from the rail between two halts, at a drop point at least 6 cells from every halt, Cradle, type bed, beacon lamp and seed canister (lane W's rule for ambushes and hostile arrivals), and it uses the point nearest the party that is at least 5 cells from it. The points are the quarter, half and three-quarter points of each rail leg, lane W's halts joined in their listed order; the rail's true line is lane W's, and the points move with it. Cells (x, y), with the distance to the nearest protected site.

| Deck | Rail leg | Drop points |
| --- | --- | --- |
| Firstleaf | Terrace halt to Glasshouse halt | (33.9, 72.3): 6.1; (38.2, 63.2): 15.6; (42.6, 54.1): 8.9 |
| Firstleaf | Glasshouse halt to Apiary halt | (66.1, 45.5): 17.1; (85.2, 46): 36.2; (104.4, 46.5): 17.1 |
| Firstleaf | Apiary halt to Lock halt | (129.4, 57.1): 9.5; (135.2, 67.2): 21.1; (141.1, 77.4): 11.7 |
| Firstleaf | Lock halt to Lakeside halt | (138.8, 98.2): 11.3; (134.6, 103.6): 6.8 |
| Firstleaf | Lakeside halt to Tree halt | (119.8, 103): 12.3; (109, 97): 22.8; (98.2, 91): 10.5 |
| Firstleaf | Tree halt to Parterre halt | (81.6, 93.4): 9.4; (75.8, 101.8): 19.5; (69.9, 110.1): 10.3 |
| Firstleaf | Parterre halt to Terrace halt | (55.4, 109.2): 12.7; (46.8, 100): 23.4; (38.1, 90.7): 10.8 |
| Lastleaf | Lock halt to Terraces halt | (37.2, 84.1): 10.2; (43, 75.8): 18.1; (48.8, 67.4): 7.9 |
| Lastleaf | Terraces halt to Combine halt | (62.8, 63.8): 7.8; (71, 68.5): 17.2; (79.2, 73.2): 9.6 |
| Lastleaf | Combine halt to Granary halt | (95.9, 70.2): 11.5; (104.2, 62.5): 22.3; (112.6, 54.8): 11.0 |
| Lastleaf | Granary halt to Midden halt | (128, 59): 11.7; (131.5, 65): 6.9 |
| Lastleaf | Midden halt to Yard halt | (134.5, 82.2): 9.3; (134, 93.5): 20.6; (133.5, 104.8): 11.2 |
| Lastleaf | Yard halt to Russetwood halt | (119.9, 117.2): 13.2; (106.8, 118.5): 25.7; (93.6, 119.8): 12.5 |
| Lastleaf | Russetwood halt to Lock halt | (68.2, 113.9): 14.2; (56, 106.8): 26.5; (43.8, 99.6): 12.4 |

## Rows that stay and rows that retire (K-15)

Lane W's `world/breakables.yml` marks each deck breakable `row` or `structure`. A **row that stays** carries the fault tag and, bar the banks, the KoreTag shield: one point that takes nothing from spells, so Armageddon (50 + skill to every actor on the map, no resistance roll) cannot break it; blows, arrows and blasters can. A **stand-in** is the unseen box for a structure until W-9 and never ships. All of them are in `maw_balance.yml` `completion_exclude`, and each has a `bosses` multiplier there: MAW sizes every row as a monster of its level, so without it a hive would have the health in the last column.

| Lane W's thing | Deck | Count | Built | Row | Hit points | Tag | Guard against map-wide spells | MAW multiplier | Health under MAW, with and without it |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thin hedge panel | Firstleaf | 12 | stand-in, retires with W-9 | 12570 Thin Hedge Panel | 120 | hedge | none: a structure breaks under a spell's missile | 0.3 | 209 / 696 (level 83) |
| Glasshouse pane | Firstleaf | 18 | stand-in, retires with W-9 | 12580 Glasshouse Pane | 30 | pane | none: a structure breaks under a spell's missile | 0.075 | 52 / 696 (level 83) |
| Cracked aqueduct pier | Firstleaf | 1 | stand-in, retires with W-9 | 12571 Cracked Pier | 400 | wall | none: a structure breaks under a spell's missile | 1 | 696 / 696 (level 83) |
| Ice block | Firstleaf | 1 | stand-in, retires with W-9 | 12572 Ice Block | 150 | tied | none: a structure breaks under a spell's missile | 0.375 | 261 / 696 (level 83) |
| Wax cap | Firstleaf | 6 | stand-in, retires with W-9 | 12573 Wax Cap | 80 | wall | none: a structure breaks under a spell's missile | 0.2 | 139 / 696 (level 83) |
| Hung hive | Firstleaf | 8 | stays a row | 12560 Hung Hive | 60 | hung | KoreTag shield | 0.15 | 104 / 696 (level 83) |
| Decanting bank | Firstleaf | 10 | stays a row | 12350 to 12359 Decanting Bank | 2100 | tied | none: its health (20 casts of Armageddon at a Dark skill of 60) | 3 | 2,497 / 832 (level 93) |
| Cracked silo wall | Lastleaf | 2 | stand-in, retires with W-9 | 12574 Cracked Silo Wall | 400 | wall | none: a structure breaks under a spell's missile | 0.308 | 435 / 1,413 (level 122) |
| Brass fence panel | Lastleaf | 8 | stand-in, retires with W-9 | 12575 Brass Fence Panel | 200 | wall | none: a structure breaks under a spell's missile | 0.154 | 218 / 1,413 (level 122) |
| Crust plate | Lastleaf | 6 | stand-in, retires with W-9 | 12576 Crust Plate | 100 | stake | none: a structure breaks under a spell's missile | 0.077 | 109 / 1,413 (level 122) |
| Hollow log | Lastleaf | 2 | stand-in, retires with W-9 | 12577 Hollow Log | 300 | tied | none: a structure breaks under a spell's missile | 0.231 | 326 / 1,413 (level 122) |
| Fuel cell | Lastleaf | 4 | stand-in, retires with W-9 | 12578 Fuel Cell | 150 | tied | none: a structure breaks under a spell's missile | 0.115 | 162 / 1,413 (level 122) |
| Side hatch | Lastleaf | 1 | stand-in, retires with W-9 | 12579 Side Hatch | 300 | wall | none: a structure breaks under a spell's missile | 0.231 | 326 / 1,413 (level 122) |
| Sensor post | Lastleaf | 6 | stays a row | 12550 to 12555 Sensor Post | 200 | tied | KoreTag shield | 0.154 | 218 / 1,413 (level 122) |
| Hung seed pod | Lastleaf | 8 | stays a row | 12561 Hung Seed Pod | 60 | hung | KoreTag shield | 0.046 | 65 / 1,413 (level 122) |
| Decanting bank | Lastleaf | 12 | stays a row | 12510 to 12521 Decanting Bank | 4600 | tied | none: its health (42 casts of Armageddon at a Dark skill of 60) | 2.968 | 4,470 / 1,506 (level 126) |

Placed: 44 rows that stay and 61 stand-ins. Rows left out of MAW's map completion: 41 (12350 to 12580).

## Stand-in rows for slice 0 (K-27)

Lane W's two proof maps (`world/SLICE_0.md`). The rows wear their `borrow` bodies until Kore's art exists.

| Proof | Map and place | Rows | Body (radius x height) | Note |
| --- | --- | --- | --- | --- |
| P4 | kr_p0.blv, Drop room | 3 Rime Walker (12320) | 70 x 220 | three walkers hidden on slab A (70 x 220 each under a recess of 448; a slab 1,024 by 768 holds four) |
| P5 | kr_p0.blv, Drop room | 3 Rime Walker (12320) | 70 x 220 | three walkers hidden in the corner, moved under slab B in the event that breaks it (W-12) |
| P4 | kr_p0.blv, Drop room | 3 Pruner (12010) | 45 x 70 | a second run of slab A with three flyers: five of the eleven drops hold flyers only, and a flyer may be placed in the air today, so those five do not wait on W-12 (asked of lane W) |
| P6 | kr_p0.blv, Pool room | 1 Koi Serpent (12280) | 100 x 260 | the swimmer (`YS`, 100 x 260) bound to the pool, 1,536 square and 512 deep |
| P12 | kr_p1.odm, patch A, on a bough | 1 Hung Hive (12560) | 70 x 160 | the Hung Hive 512 over the ground, with its KoreTag shield: an arrow breaks it, a Fire Bolt and an Armageddon do not (K-15), and its kill hook fires once |
| P13 | kr_p1.odm, patch D, in a hedge panel | 1 Thin Hedge Panel (12570) | 256 x 384 | the Thin Hedge Panel stand-in: the unseen-box row |

## Deck triggers that ask where a party is (K-30)

One helper: `Kore.partyNear(point, radius)` in worlds/kore/events/common/kore_common.lua (hand-written; the Lantern library of K-22 may host it for both planets). It returns true and the nearest such party's x, y, z when any player's party is within `radius` units of `point` ([x, y] in map units); false otherwise. Today: one party: evt.GetPartyPosition(), the host's (Hesper's hesper_crown.lua has the same test as a local function). With CO-111 it asks every party; no caller changes. One deck clock of 1 s drives every caller. Every other deck trigger of this lane is an event somebody set off (a broken structure or row, a click, with W-9 a trigger volume).

| Caller | Radius | Asks | Callers | Which |
| --- | --- | --- | --- | --- |
| sweep clock | 5 cells from each drop point | which valid drop point is nearest a party and at least five cells from every party; no party on the deck, no sweep | 2 | `pruning sweep (kr_firstleaf)`, `harvest sweep (kr_lastleaf)` |
| first sweep | 2000 | a party within 2,000 units of the West Lawns herd, once | 1 | `fl.lawns.first_sweep` |
| bank decant | 2500 | a party within reach of this bank (bank.lua asks the map Lua, which asks the helper) | 22 | `fl.lawns.bank1`, `fl.lawns.bank10`, `fl.north.bank2`, `fl.north.bank3`, `fl.orch.bank4`, `fl.orch.bank5` and 16 more |
| reveal by distance | the group's `reveal` | a party within the reveal distance: the Invisible bit is cleared | 2 | `fl.part.mantis`, `fl.fall.rime` |
| deck ambush | lane W's trigger space | a party in the trigger space (between the houses, on the crust, under the crack, within 768 of a drift) or standing by for ten seconds | 8 | `fl.rows.house`, `fl.part.crew`, `fl.fall.yetis`, `fl.mere.koi`, `ll.gold.bays`, `ll.wood.alphas` and 2 more |
| wake by distance | the group's `wakes` | a party within the wake distance of a sleeping hunt | 2 | `ll.wood.sire`, `ll.yard.share` |
| the Regard hook | 4096 | a party within 4,096 units of a living Heliostat on the Gold Fields or the Fallow; lane W's Regard loop must pick its target through the same helper | 3 | `ll.gate.tower`, `ll.gold.heliostats`, `ll.yard.mirror` |

Not covered: The gleaners' rule asks what a party carries (evt.CountItems over the seven seeds), not where it is. It reads the host's party until CO-111. Noted for the co-op list; it is not a nearness test.

## Both planets under MAW's formulas (K-29)

A desk check, not a balance. The formulas are the engine's, ported into `tools/derive.py`: a row's level from its map's band and natives (`resolveMawMonsterLevels`); its health from the level of its family's B row on the balance model's curve (`devdocs/maw/data/balance_golden.csv`, MAW difficulty, a party of five), times its table ratio to that B row within 0.6 to 1.8, times its balance file's multiplier; its experience `(e 20 + e^1.8) L / e` with `e` its table level, at least L / 3 and at most 100; the first clearing of a map `m^0.7 (C 20 + C^1.8) / 3` rounded up to a thousand (`MawMonsterRules.cpp`, `MawExperienceRules.cpp`). Kore's bands are `maw_balance.yml`'s; Hesper's are its installed balance file's. The same monsters as the tables above (placed, and spawn markers at their B row), fixtures included on both planets; sweeps, bank young and summons are not. **Paid** is what the kills pay one member of five: MAW multiplies a kill's experience by the monster's health over the health of a monster of the member's own level, taken here as Hesper's mean monster level of that stage. Directive experience is scaled by one MAW rule on both planets and is not in the table. A **gap** is Kore over Hesper, less one; over a tenth it is bold and is corrected in MAW's own Kore balance file in slice 5 (K-29).

### Free progression, no banked levels

| Stage | Monsters, Kore / Hesper | Mean level | Health, M | Paid for kills, M | First clearings, M | Directives, M | A member of five, M | **Gap** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1. The Rind, D01-D03 | 260 / 261 | 100 / 98 | 0.26 / 0.27 (-6 %) | 0.26 / 0.29 (-12 %) | 0.17 / 0.14 (+18 %) | 0.65 / 0.60 (+8 %) | 1.07 / 1.03 | +4 % |
| 2. Firstleaf, D04-D07 | 582 / 504 | 104 / 105 | 0.62 / 0.59 (+5 %) | 0.64 / 0.59 (+7 %) | 0.33 / 0.29 (+12 %) | 0.90 / 1.00 (-10 %) | 1.87 / 1.89 | -1 % |
| 3. Lastleaf, D08-D12 | 641 / 742 | 132 / 134 | 1.09 / 1.32 (-17 %) | 1.01 / 1.25 (-19 %) | 0.48 / 0.58 (-16 %) | 3.20 / 2.75 (+16 %) | 4.69 / 4.57 | +3 % |
| 4. The Sun Rail, Midsummer | 104 / 360 | 141 / 136 | 0.22 / 0.67 (-68 %) | 0.21 / 0.63 (-67 %) | 0.12 / 0.27 (-57 %) | 1.90 / 0.90 (+111 %) | 2.22 / 1.79 | **+24 %** |
| **All** | 1586 / 1868 | 117 / 121 | 2.18 / 2.86 (-24 %) | 2.11 / 2.76 (-23 %) | 1.09 / 1.28 (-14 %) | 6.65 / 5.25 (+27 %) | 9.85 / 9.29 | +6 % |

### Free progression, 100 levels banked

| Stage | Monsters, Kore / Hesper | Mean level | Health, M | Paid for kills, M | First clearings, M | Directives, M | A member of five, M | **Gap** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1. The Rind, D01-D03 | 260 / 261 | 182 / 180 | 0.92 / 0.96 (-4 %) | 0.47 / 0.49 (-4 %) | 0.40 / 0.33 (+21 %) | 1.30 / 1.20 (+8 %) | 2.17 / 2.02 | +7 % |
| 2. Firstleaf, D04-D07 | 582 / 504 | 186 / 186 | 2.17 / 2.00 (+9 %) | 1.08 / 0.98 (+10 %) | 0.73 / 0.66 (+11 %) | 1.80 / 2.00 (-10 %) | 3.61 / 3.64 | -1 % |
| 3. Lastleaf, D08-D12 | 641 / 742 | 208 / 210 | 3.25 / 3.91 (-17 %) | 1.57 / 1.90 (-18 %) | 0.95 / 1.12 (-16 %) | 6.40 / 5.50 (+16 %) | 8.91 / 8.53 | +5 % |
| 4. The Sun Rail, Midsummer | 104 / 360 | 215 / 211 | 0.63 / 1.99 (-68 %) | 0.31 / 0.95 (-68 %) | 0.22 / 0.52 (-57 %) | 3.80 / 1.80 (+111 %) | 4.33 / 3.27 | **+32 %** |
| **All** | 1586 / 1868 | 196 / 199 | 6.97 / 8.85 (-21 %) | 3.43 / 4.32 (-21 %) | 2.29 / 2.62 (-13 %) | 13.30 / 10.50 (+27 %) | 19.02 / 17.45 | +9 % |

### Horizontal progression

| Stage | Monsters, Kore / Hesper | Mean level | Health, M | Paid for kills, M | First clearings, M | Directives, M | A member of five, M | **Gap** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1. The Rind, D01-D03 | 260 / 261 | 248 / 253 | 2.26 / 2.54 (-11 %) | 0.74 / 0.86 (-14 %) | 0.68 / 0.60 (+14 %) | 0.65 / 0.60 (+8 %) | 2.07 / 2.06 | +0 % |
| 2. Firstleaf, D04-D07 | 582 / 504 | 256 / 266 | 5.80 / 5.68 (+2 %) | 1.78 / 1.76 (+1 %) | 1.40 / 1.23 (+14 %) | 0.90 / 1.00 (-10 %) | 4.08 / 3.99 | +2 % |
| 3. Lastleaf, D08-D12 | 641 / 742 | 331 / 338 | 13.27 / 16.35 (-19 %) | 2.49 / 3.12 (-20 %) | 2.17 / 2.58 (-16 %) | 3.20 / 2.75 (+16 %) | 7.87 / 8.45 | -7 % |
| 4. The Sun Rail, Midsummer | 104 / 360 | 348 / 341 | 2.73 / 8.41 (-68 %) | 0.52 / 1.57 (-67 %) | 0.51 / 1.19 (-57 %) | 1.90 / 0.90 (+111 %) | 2.93 / 3.66 | **-20 %** |
| **All** | 1586 / 1868 | 291 / 307 | 24.06 / 32.98 (-27 %) | 5.54 / 7.32 (-24 %) | 4.76 / 5.59 (-15 %) | 6.65 / 5.25 (+27 %) | 16.96 / 18.17 | -7 % |

**Reading it.** Free progression, no banked levels: a member's total +6 %, kills alone -23 %; stages over a tenth: 4 (+24 %). Free progression, 100 levels banked: a member's total +9 %, kills alone -21 %; stages over a tenth: 4 (+32 %). Horizontal progression: a member's total -7 %, kills alone -24 %; stages over a tenth: 4 (-20 %).
Three things make the gaps. (1) Kore has fewer monsters in its last stage (the Sun Rail and Midsummer are set pieces: 104 bodies against 360 in the Hive-Ship and the Brood Throne) and pays for it in Directives (1.90 M against 0.90 M), so that stage moves with what a kill is worth. In free progression a kill pays a member about a third of its Standard experience and the stage tips toward Kore; in horizontal progression monsters stand near level 340, kills pay more, and it tips toward Hesper. (2) MAW gives every family the health of its B row's level, so Kore's light swarm bodies (60 to 70 % health under Standard rules) are whole monsters under MAW, and Hesper's too. (3) The bands follow one rule on both planets, so mean levels agree within 5 %. The levers MAW's Kore balance file has are a map's `band` and `density`; they move kills and clearings only. A stage whose gap comes from Directives needs a Directive factor in that file, read by the Directive Lua under MAW as Hesper's Lua reads its meteor factor: lane S's, slice 5.
