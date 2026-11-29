# Lane BZ: braziers and other light decorations in the Hesper dungeons (2026-11-28)

The user: "check for the placement of the braziers indoor in the dungeons, if they are unfortunately placed either in hallways (blocking passage or making it worse) or them being in front of doors/portals".

## Method

`tests/deco_clearance.py` reads each built dungeon (`hh_d01`-`hh_d14`, Hesper only) and judges every placed decoration whose `decoration_data.txt` light radius is at least 500: the horn fire bowls, the bright braziers (walk-through indoors, judged against openings only), the hot scoria heaps and the hive founts. The footprint is the solid the map build raised under each one (`decoration_collision_faces`, grouped by shared corners) or its collision cylinder (the founts, radius 280). For each placement:

- **Openings**: every doorway (a portal of the built map that is not a join of two rooms along a whole wall, and under 640 wide), every event face (exits, buttons, levers, door leaves) and every stair end (three or more risers with treads on them; daises stepped all round do not count). The strip 256 deep before it, as wide as the opening plus 16 past each jamb: a footprint in it **crowds**; within 48 of the opening, between the jambs, it **blocks**. On a stair: crowds.
- **Corridors** (a room of `rooms.yml` under 768 wide and at least 1.6 times as long, a `path` room or a `slope` room, with two or more openings, narrow at the light too): standing off both walls (128 or more either side) crowds; leaving less than the widest route body plus 32 crowds. Route bodies: the moving monsters the map places or spawns, at most half the median doorway wide and no taller than the tallest doorway, under the headroom at the light.
- **Split**: on a 16-unit floor grid round the light, where the party (37 x 192) and each route body fit (body_fit.py's rule). If the light's solid cuts the floor into parts that join without it, and they still do not join within 1280, it **blocks**; a gap closed with a way round close by is a note.
- **Interactives** (chests, casks, pools, consoles): taking half the floor the party stands on within 160 of one crowds; all of it blocks.
- **Travel line**: the straight line between two doorways (or the party start) of the room passes through it (reported; in a wide room the party walks round).

## Result: 465 placements

- Before: **377 fine, 68 crowd, 20 block**.
- 83 decorations moved in the map sources of 11 dungeons (82 that crowded or blocked, and D08's ore_7 to make room for ore_5). Each moved to the nearest spot that passes every rule, against a wall or into a corner, mirrored where the pair was; its light moves with it (the bowls are their own lights; D14's r2 bowls carry their paired lights).
- Six stay, listed in `ACCEPTED` of the test with their reasons (tiny rooms, a nest, a belt, a plinth, a cask set against the fount by design).
- After (the BZ stage build): **0 failing**; the check passes (exit 0).

| Dungeon | Fine | Crowds | Blocks |
| --- | --- | --- | --- |
| d01 | 20 | 3 | 0 |
| d02 | 13 | 2 | 3 |
| d04 | 13 | 3 | 2 |
| d05 | 86 | 25 | 5 |
| d06 | 15 | 0 | 0 |
| d07 | 30 | 4 | 5 |
| d08 | 34 | 8 | 1 |
| d09 | 13 | 6 | 0 |
| d10 | 20 | 0 | 0 |
| d11 | 22 | 8 | 1 |
| d12 | 50 | 5 | 0 |
| d13 | 43 | 0 | 3 |
| d14 | 18 | 4 | 0 |

## Plans

Top-down plans from the built maps: floors shaded by height (lava red), walls at knee height, doorways yellow, event faces blue, stair ends green; light decorations green (fine), orange (crowds), red (blocks), the failing ones named. Before: `before/plans/hh_dNN.png`; after: `after/plans/hh_dNN.png`; close plans of each failing placement: `before/plans/crops/`.

- d01: [before](before/plans/hh_d01.png), [after](after/plans/hh_d01.png)
- d02: [before](before/plans/hh_d02.png), [after](after/plans/hh_d02.png)
- d04: [before](before/plans/hh_d04.png), [after](after/plans/hh_d04.png)
- d05: [before](before/plans/hh_d05.png), [after](after/plans/hh_d05.png)
- d06: [before](before/plans/hh_d06.png), [after](after/plans/hh_d06.png)
- d07: [before](before/plans/hh_d07.png), [after](after/plans/hh_d07.png)
- d08: [before](before/plans/hh_d08.png), [after](after/plans/hh_d08.png)
- d09: [before](before/plans/hh_d09.png), [after](after/plans/hh_d09.png)
- d10: [before](before/plans/hh_d10.png), [after](after/plans/hh_d10.png)
- d11: [before](before/plans/hh_d11.png), [after](after/plans/hh_d11.png)
- d12: [before](before/plans/hh_d12.png), [after](after/plans/hh_d12.png)
- d13: [before](before/plans/hh_d13.png), [after](after/plans/hh_d13.png)
- d14: [before](before/plans/hh_d14.png), [after](after/plans/hh_d14.png)

## Every placement

Before verdicts; "Moved to" and "After" for the ones moved. W: free width through the light (in a corridor, across it); gaps: the room left either side.

| Map | Light | Decoration | At | Room | Footprint | W | Gaps | Travel line | Verdict | Why | Moved to | After |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| d01 | bowl0 | horn_fire_bowl | 368, 6057, -80 | crucible | 169x117 | 1256 | 514/574 |  | fine | clear |  |  |
| d01 | bowl1 | horn_fire_bowl | -368, 6057, -80 | crucible | 169x117 | 1287 | 519/599 |  | fine | clear |  |  |
| d01 | bowl2 | horn_fire_bowl | -368, 5321, -80 | crucible | 169x117 | 1287 | 519/599 |  | fine | clear |  |  |
| d01 | bowl3 | horn_fire_bowl | 368, 5321, -80 | crucible | 169x117 | 1256 | 514/574 |  | fine | clear |  |  |
| d01 | x_fire_hoard | horn_fire_bowl | 880, 5469, -192 | crucible | 169x117 | 602 | 77/412 |  | fine | clear |  |  |
| d01 | x_fire_mouth_e | horn_fire_bowl | 200, 260, 0 | mouth | 169x117 | 487 | 80/238 |  | fine | clear |  |  |
| d01 | x_fire_mouth_w | horn_fire_bowl | -200, 260, 0 | mouth | 169x117 | 517 | 85/263 |  | fine | clear |  |  |
| d01 | x_fire_pens | horn_fire_bowl | -800, 6060, -192 | crucible | 169x117 | 555 | 85/301 |  | fine | clear |  |  |
| d01 | x_fire_ramp_e | horn_fire_bowl | 330, 1690, -192 | warren | 169x117 | 774 | 108/498 | doorway ramp/warren (192 wide) to doorway warren/niche_se (224 wide) | fine | on the line from doorway ramp/warren (192 wide) to doorway warren/niche_se (224 wide) (a wide room: walked round) |  |  |
| d01 | x_fire_ramp_w | horn_fire_bowl | -330, 1690, -192 | warren | 169x117 | 805 | 112/523 | doorway ramp/warren (192 wide) to doorway warren/cooling (192 wide) | fine | on the line from doorway ramp/warren (192 wide) to doorway warren/cooling (192 wide) (a wide room: walked round) |  |  |
| d01 | x_fire_reliquary_n | horn_fire_bowl | 1533, 5919, -192 | hoard | 169x117 | 194 | -14/37 |  | fine | clear |  |  |
| d01 | x_fire_reliquary_s | horn_fire_bowl | 1533, 5459, -192 | hoard | 169x117 | 194 | -14/66 |  | fine | clear |  |  |
| d01 | x_fire_round_n | horn_fire_bowl | -1473, 6019, -192 | pens | 169x117 | 758 | 112/534 |  | fine | clear |  |  |
| d01 | x_fire_round_s | horn_fire_bowl | -1473, 5359, -192 | pens | 169x117 | 530 | 140/219 |  | fine | clear |  |  |
| d01 | x_fire_slag | horn_fire_bowl | -2420, 5557, -192 | slag | 169x117 | 263 | 41/80 |  | crowds | in front of the doorway pen_niche_180/slag (160 wide); in front of the event face 20 (160 wide) (accepted: the Slag Cache is 448 x 384: all of it east of the chest and the Speed cask lies within 256 of its door; the bowl stands in the south-east corner by the jamb (BZ)) |  |  |
| d01 | x_fire_vent_n_w | horn_fire_bowl | -344, 6520, -192 | crucible | 169x117 | 572 | 83/372 |  | fine | clear |  |  |
| d01 | x_fire_warren_e | horn_fire_bowl | 300, 2800, -192 | warren | 169x117 | 812 | 206/438 | doorway warren/niche_e (224 wide) to doorway warren/span (192 wide) | fine | on the line from doorway warren/niche_e (224 wide) to doorway warren/span (192 wide) (a wide room: walked round) |  |  |
| d01 | x_fire_warren_se | horn_fire_bowl | 520, 2480, -192 | warren | 169x117 | 821 | 254/421 | doorway ramp/warren (192 wide) to doorway warren/niche_ne (224 wide) | crowds | in front of the doorway warren/niche_ne (224 wide) | 400, 2528 | fine |
| d01 | x_fire_warren_sw | horn_fire_bowl | -520, 2480, -192 | warren | 169x117 | 834 | 347/374 | doorway ramp/warren (192 wide) to doorway warren/niche_nw (224 wide) | crowds | in front of the doorway warren/niche_nw (224 wide) | -624, 2408 | fine |
| d01 | x_fire_warren_w | horn_fire_bowl | -300, 2800, -192 | warren | 169x117 | 625 | 211/302 | doorway warren/cooling (192 wide) to doorway warren/span (192 wide) | fine | on the line from doorway warren/cooling (192 wide) to doorway warren/span (192 wide) (a wide room: walked round) |  |  |
| d01 | x_scoria_cool | hot_scoria | -1300, 2610, -384 | sector None | 406x463 | 272 | -174/51 |  | fine | clear |  |  |
| d01 | x_scoria_span_e | hot_scoria | 270, 4185, -576 | sector None | 436x417 | 288 | -105/-43 |  | fine | clear |  |  |
| d01 | x_scoria_span_w | hot_scoria | -260, 3605, -576 | sector None | 396x416 | 288 | -73/-35 |  | fine | clear |  |  |
| d02 | brazier | horn_fire_bowl | -282, -284, 0 | hall | 169x117 | 599 | 167/294 |  | fine | clear |  |  |
| d02 | fire_entry_e | horn_fire_bowl | 250, -1010, 0 | entry | 169x117 | 448 corridor 448 | 25/306 |  | crowds | in front of the doorway entry/feed (192 wide); in front of the event face 8 (192 wide) | -246, -722 | fine |
| d02 | fire_entry_w | horn_fire_bowl | -500, -1010, 0 | entry | 169x117 | 346 | 49/136 |  | fine | clear |  |  |
| d02 | fire_feed | horn_fire_bowl | 1730, -740, 0 | feed | 169x117 | 320 | 54/106 |  | fine | clear |  |  |
| d02 | fire_gate_e | horn_fire_bowl | 262, 2380, 288 | hall | 169x117 | 658 | 124/420 |  | fine | closes a gap for a 56x198 monster body; a way round is close by |  |  |
| d02 | fire_gate_w | horn_fire_bowl | -262, 2380, 288 | hall | 169x117 | 658 | 115/426 |  | fine | closes a gap for a 56x198 monster body; a way round is close by |  |  |
| d02 | fire_hall_e0 | horn_fire_bowl | 294, 768, 0 | hall | 169x117 | 768 | 3/596 | doorway hall/cage_e1 (288 wide) to doorway hall/cage_e2 (288 wide) | fine | on the line from doorway hall/cage_e1 (288 wide) to doorway hall/cage_e2 (288 wide) (a wide room: walked round) |  |  |
| d02 | fire_hall_e1 | horn_fire_bowl | 294, 1536, 0 | hall | 169x117 | 747 | 37/547 | doorway hall/cage_e1 (288 wide) to doorway hall/cage_e3 (288 wide) | blocks | stands in the doorway hall/cage_e3 (288 wide) | 254, 1384 | fine |
| d02 | fire_hall_se | horn_fire_bowl | 294, 192, 0 | hall | 169x117 | 598 | 3/426 | doorway hall/cage_e1 (288 wide) to doorway entry/hall (256 wide) | fine | on the line from doorway hall/cage_e1 (288 wide) to doorway entry/hall (256 wide) (a wide room: walked round) |  |  |
| d02 | fire_hall_sw | horn_fire_bowl | -294, 192, 0 | hall | 169x117 | 628 | 8/451 | doorway hall/cage_w1 (288 wide) to doorway entry/hall (256 wide) | fine | on the line from doorway hall/cage_w1 (288 wide) to doorway entry/hall (256 wide) (a wide room: walked round) |  |  |
| d02 | fire_hall_w1 | horn_fire_bowl | -294, 1536, 0 | hall | 169x117 | 862 | 52/668 | doorway hall/cage_e1 (288 wide) to doorway hall/cage_w3 (288 wide) | blocks | stands in the doorway hall/cage_w3 (288 wide) | -254, 1384 | fine |
| d02 | fire_hall_w2 | horn_fire_bowl | -294, 1920, 0 | hall | 169x117 | 768 | 8/591 | doorway hall/cage_e1 (288 wide) to doorway hall/cage_w4 (288 wide) | fine | on the line from doorway hall/cage_e1 (288 wide) to doorway hall/cage_w4 (288 wide) (a wide room: walked round) |  |  |
| d02 | fire_pen_n | horn_fire_bowl | 330, 3560, 0 | pen | 169x117 | 311 | 81/114 |  | fine | clear |  |  |
| d02 | fire_pen_s | horn_fire_bowl | 330, 2800, 0 | pen | 169x117 | 607 | 47/444 |  | fine | clear |  |  |
| d02 | fire_quarters | horn_fire_bowl | 790, 560, 288 | quarters | 169x117 | 235 | 42/75 | doorway quarters/stash (160 wide) to doorway walk_e/quarters (160 wide) | crowds | in front of the doorway quarters/stash (160 wide); in front of the event face 17 (160 wide) | 862, 216 | fine |
| d02 | fire_walk_e | horn_fire_bowl | 590, 2480, 288 | walk_e | 169x117 | 229 | 26/44 |  | fine | clear |  |  |
| d02 | fire_walk_w | horn_fire_bowl | -590, 2480, 288 | walk_w | 169x117 | 229 | 42/69 |  | fine | clear |  |  |
| d02 | x_fire_stash | horn_fire_bowl | 1080, 740, 288 | stash | 169x117 | 211 | 14/81 |  | blocks | stands in the doorway quarters/stash (160 wide); in front of the event face 17 (160 wide) (accepted: Vharg's Stash is 384 x 352 behind a secret door, chest and Accuracy cask in its far corners: no floor lies 256 clear of the door; 118 of the 160 doorway stay open (BZ)) |  |  |
| d04 | fire_canal_ne | horn_fire_bowl | 300, -90, 0 | canal | 169x117 | 246 | 40/47 |  | fine | clear |  |  |
| d04 | fire_canal_nw | horn_fire_bowl | -300, -90, 0 | canal | 169x117 | 246 | 57/72 |  | fine | clear |  |  |
| d04 | fire_cells | horn_fire_bowl | -1000, 1900, -256 | cells | 169x117 | 221 | 30/32 |  | fine | clear |  |  |
| d04 | fire_dais_e | horn_fire_bowl | 280, 7600, 0 | mother_pit | 169x117 | 480 | 155/210 |  | fine | clear |  |  |
| d04 | fire_dais_w | horn_fire_bowl | -280, 7600, 0 | mother_pit | 169x117 | 480 | 159/200 |  | fine | clear |  |  |
| d04 | fire_den | horn_fire_bowl | 1800, 3420, -512 | den | 169x117 | 335 | 17/177 |  | blocks | stands in the doorway ramp/den (224 wide) | 1480, 3404 | fine |
| d04 | fire_exit_e | horn_fire_bowl | 200, -560, 0 | canal | 169x117 | 347 | 52/183 |  | crowds | in front of the event face 25 (256 wide) | 232, -560 | fine |
| d04 | fire_exit_w | horn_fire_bowl | -200, -560, 0 | canal | 169x117 | 347 | 29/167 |  | crowds | in front of the event face 25 (256 wide) | -232, -560 | fine |
| d04 | fire_hoard | horn_fire_bowl | -200, 8380, 0 | hoard | 169x117 | 194 | 24/57 |  | fine | clear |  |  |
| d04 | fire_iris_e | horn_fire_bowl | 230, 2540, -96 | gallery | 169x117 | 1000 | 42/797 |  | fine | clear |  |  |
| d04 | fire_iris_w | horn_fire_bowl | -230, 2540, -96 | gallery | 169x117 | 991 | 48/826 |  | fine | clear |  |  |
| d04 | fire_ledge | horn_fire_bowl | -1040, 3420, -512 | ledge_w | 169x117 | 496 corridor 496 | 32/347 |  | crowds | in front of the doorway ledge_w/lesser_pit (256 wide) | -1296, 3452 | fine |
| d04 | fire_run | horn_fire_bowl | 1720, 1880, -256 | run | 169x117 | 211 | 45/52 | doorway gallery/run (224 wide) to doorway run/ramp (224 wide) | blocks | in front of the doorway run/ramp (224 wide); cuts the floor for a 64x65 monster body (no way round within 1280) | 1584, 1664 | fine |
| d04 | fire_terrace_e | horn_fire_bowl | 780, 3300, -512 | lesser_pit | 169x117 | 765 | 138/511 |  | fine | clear |  |  |
| d04 | fire_terrace_e2 | horn_fire_bowl | 780, 3870, -512 | lesser_pit | 169x117 | 760 | 123/520 |  | fine | clear |  |  |
| d04 | fire_terrace_w | horn_fire_bowl | -780, 3300, -512 | lesser_pit | 169x117 | 725 | 141/467 |  | fine | clear |  |  |
| d04 | fire_terrace_w2 | horn_fire_bowl | -780, 3870, -512 | lesser_pit | 169x117 | 728 | 127/485 |  | fine | clear |  |  |
| d04 | fire_vault | horn_fire_bowl | -2460, 1760, -256 | vault | 169x117 | 202 | 30/54 |  | fine | clear |  |  |
| d05 | fire_e0 | horn_fire_bowl | 428, 274, 0 | nave | 169x117 | 371 | 56/159 |  | fine | clear |  |  |
| d05 | fire_e1 | horn_fire_bowl | 428, 1138, 0 | nave | 169x117 | 547 | 45/372 | doorway nave/east_north_0 (288 wide) to doorway nave/east_south_0 (288 wide) | fine | on the line from doorway nave/east_north_0 (288 wide) to doorway nave/east_south_0 (288 wide) (a wide room: walked round) |  |  |
| d05 | fire_e2 | horn_fire_bowl | 428, 2002, 0 | nave | 169x117 | 371 | 56/159 | doorway nave/east_north_0 (288 wide) to doorway nave/east_south_0 (288 wide) | fine | on the line from doorway nave/east_north_0 (288 wide) to doorway nave/east_south_0 (288 wide) (a wide room: walked round) |  |  |
| d05 | fire_e3 | horn_fire_bowl | 428, 2866, 0 | nave | 169x117 | 492 | 45/309 |  | crowds | in front of the doorway nave/east_north_0 (288 wide) | 452, 2890 | fine |
| d05 | fire_w0 | horn_fire_bowl | -428, 274, 0 | nave | 169x117 | 371 | 73/184 |  | fine | clear |  |  |
| d05 | fire_w1 | horn_fire_bowl | -428, 1138, 0 | nave | 169x117 | 547 | 46/388 | doorway nave/east_north_0 (288 wide) to doorway nave/west_south_0 (288 wide) | fine | on the line from doorway nave/east_north_0 (288 wide) to doorway nave/west_south_0 (288 wide) (a wide room: walked round) |  |  |
| d05 | fire_w2 | horn_fire_bowl | -428, 2002, 0 | nave | 169x117 | 371 | 73/184 | doorway nave/west_north_0 (288 wide) to doorway nave/west_south_0 (288 wide) | fine | on the line from doorway nave/west_north_0 (288 wide) to doorway nave/west_south_0 (288 wide) (a wide room: walked round) |  |  |
| d05 | fire_w3 | horn_fire_bowl | -428, 2866, 0 | nave | 169x117 | 492 | 50/329 |  | crowds | in front of the doorway nave/west_north_0 (288 wide) | -452, 2890 | fine |
| d05 | pyre_altar_ne | horn_fire_bowl | 470, 4440, 192 | altar | 169x117 | 663 | 116/397 |  | fine | clear |  |  |
| d05 | pyre_altar_nw | horn_fire_bowl | -470, 4440, 192 | altar | 169x117 | 663 | 139/412 |  | fine | clear |  |  |
| d05 | pyre_altar_se | horn_fire_bowl | 470, 4000, 192 | altar | 169x117 | 341 | 110/118 |  | crowds | in front of the stair of 12 steps (top) | 470, 4128 | fine |
| d05 | pyre_altar_sw | horn_fire_bowl | -470, 4000, 192 | altar | 169x117 | 341 | 87/103 |  | crowds | in front of the stair of 12 steps (top) | -470, 4128 | fine |
| d05 | pyre_apse_e | horn_fire_bowl | 470, 5250, 192 | apse | 169x117 | 488 corridor 488 | 38/333 |  | fine | clear |  |  |
| d05 | pyre_apse_w | horn_fire_bowl | -470, 5250, 192 | apse | 169x117 | 488 corridor 488 | 38/333 |  | fine | clear |  |  |
| d05 | pyre_ash | horn_fire_bowl | -920, 2672, 0 | west_north_0 | 169x117 | 441 | 35/264 |  | crowds | in front of the doorway nave/west_north_0 (288 wide) | -888, 2896 | fine |
| d05 | pyre_cells | horn_fire_bowl | 920, 2672, 0 | east_north_0 | 169x117 | 441 | 17/282 |  | crowds | in front of the doorway nave/east_north_0 (288 wide) | 888, 2896 | fine |
| d05 | pyre_door_e | horn_fire_bowl | 330, -1060, 0 | narthex | 169x117 | 512 corridor 512 | 36/359 | doorway narthex/east_first_stair (256 wide) to doorway narthex/procession (384 wide) | fine | clear |  |  |
| d05 | pyre_door_w | horn_fire_bowl | -330, -1060, 0 | narthex | 169x117 | 512 corridor 512 | 36/359 | doorway narthex/east_first_stair (256 wide) to doorway narthex/west_first_stair (256 wide) | fine | clear |  |  |
| d05 | pyre_embers | horn_fire_bowl | -920, 880, 0 | west_south_0 | 169x117 | 441 | 35/264 |  | crowds | in front of the doorway nave/west_south_0 (288 wide) | -888, 1104 | fine |
| d05 | pyre_fire_gallery | horn_fire_bowl | -910, 2672, 384 | west_north_1 | 169x117 | 750 | 115/514 | doorway west_north_1/west_passage (208 wide) to doorway west_south_1/west_north_1 (208 wide) | blocks | stands in the doorway west_north_1/west_passage (208 wide); cuts the floor for a 56x198 monster body (no way round within 1280) | -862, 2856 | fine |
| d05 | pyre_gate_e | horn_fire_bowl | 170, -1700, 0 | entry | 169x117 | 423 | 76/178 |  | fine | clear |  |  |
| d05 | pyre_gate_w | horn_fire_bowl | -170, -1700, 0 | entry | 169x117 | 453 | 81/203 |  | fine | clear |  |  |
| d05 | pyre_high_gallery | horn_fire_bowl | 910, 2672, 768 | east_north_2 | 169x117 | 728 | 47/518 | doorway east_second_stair/east_north_2 (256 wide) to doorway east_south_2/east_north_2 (208 wide) | fine | on the line from doorway east_second_stair/east_north_2 (256 wide) to doorway east_south_2/east_north_2 (208 wide) (a wide room: walked round) |  |  |
| d05 | pyre_lower_choir | horn_fire_bowl | -910, 880, 384 | west_south_1 | 169x117 | 704 | 30/512 | doorway west_first_stair/west_south_1 (256 wide) to doorway west_south_1/west_north_1 (208 wide) | fine | on the line from doorway west_first_stair/west_south_1 (256 wide) to doorway west_south_1/west_north_1 (208 wide) (a wide room: walked round) |  |  |
| d05 | pyre_narthex_e | horn_fire_bowl | 940, -1380, 0 | narthex | 169x117 | 512 corridor 512 | 39/356 |  | fine | clear |  |  |
| d05 | pyre_narthex_w | horn_fire_bowl | -940, -1380, 0 | narthex | 169x117 | 512 corridor 512 | 39/356 |  | fine | clear |  |  |
| d05 | pyre_offering | horn_fire_bowl | 910, 2672, 384 | east_north_1 | 169x117 | 750 | 89/500 | doorway east_north_1/east_passage (208 wide) to doorway east_south_1/east_north_1 (208 wide) | blocks | stands in the doorway east_north_1/east_passage (208 wide); cuts the floor for a 40x189 monster body (no way round within 1280) | 862, 2856 | fine |
| d05 | pyre_ossuary | horn_fire_bowl | 920, 880, 0 | east_south_0 | 169x117 | 441 | 17/282 |  | crowds | in front of the doorway nave/east_south_0 (288 wide) | 888, 1104 | fine |
| d05 | pyre_procession_e | horn_fire_bowl | 340, -480, 0 | procession | 169x117 | 692 | 5/518 |  | fine | clear |  |  |
| d05 | pyre_procession_w | horn_fire_bowl | -340, -480, 0 | procession | 169x117 | 722 | 10/543 |  | fine | clear |  |  |
| d05 | pyre_pyre_gallery | horn_fire_bowl | -910, 2672, 768 | west_north_2 | 169x117 | 728 | 68/531 | doorway west_second_stair/west_north_2 (256 wide) to doorway west_south_2/west_north_2 (208 wide) | fine | on the line from doorway west_second_stair/west_north_2 (256 wide) to doorway west_south_2/west_north_2 (208 wide) (a wide room: walked round) |  |  |
| d05 | pyre_relic_e | horn_fire_bowl | 220, 5880, 192 | reliquary | 169x117 | 277 | 49/69 |  | blocks | in front of the stair of 6 steps (top); cuts the floor for a 72x262 monster body (no way round within 1280) | 228, 5560 | fine |
| d05 | pyre_relic_w | horn_fire_bowl | -220, 5880, 192 | reliquary | 169x117 | 277 | 65/95 |  | blocks | in front of the stair of 6 steps (top); cuts the floor for a 72x262 monster body (no way round within 1280) | -228, 5560 | fine |
| d05 | pyre_upper_choir | horn_fire_bowl | -910, 880, 768 | west_south_2 | 169x117 | 728 | 30/535 | doorway south_loft/west_south_2 (208 wide) to doorway west_south_2/west_north_2 (208 wide) | fine | on the line from doorway south_loft/west_south_2 (208 wide) to doorway west_south_2/west_north_2 (208 wide) (a wide room: walked round) |  |  |
| d05 | pyre_upper_watch | horn_fire_bowl | 910, 880, 768 | east_south_2 | 169x117 | 728 | 43/556 | doorway east_south_2/east_north_2 (208 wide) to doorway south_loft/east_south_2 (208 wide) | fine | on the line from doorway east_south_2/east_north_2 (208 wide) to doorway south_loft/east_south_2 (208 wide) (a wide room: walked round) |  |  |
| d05 | pyre_watch | horn_fire_bowl | 910, 880, 384 | east_south_1 | 169x117 | 704 | 43/533 | doorway east_first_stair/east_south_1 (256 wide) to doorway east_south_1/east_north_1 (208 wide) | fine | on the line from doorway east_first_stair/east_south_1 (256 wide) to doorway east_south_1/east_north_1 (208 wide) (a wide room: walked round) |  |  |
| d05 | w_fire_ambe_1 | horn_fire_bowl | 1600, -1130, 0 | amb_e | 169x117 | 279 corridor 320 | -31/193 |  | fine | clear |  |  |
| d05 | w_fire_ambe_2 | horn_fire_bowl | 2600, -1300, 0 | amb_e | 169x117 | 279 corridor 320 | 23/139 |  | blocks | leaves 139 of a corridor 279 wide (the widest route body is 144 across); cuts the floor for a 72x262 monster body (no way round within 1280) | 2664, -1300 | fine |
| d05 | w_fire_ambw_1 | horn_fire_bowl | -2600, -1300, 0 | amb_w | 169x117 | 279 corridor 320 | -18/180 |  | fine | clear |  |  |
| d05 | w_fire_ambw_2 | horn_fire_bowl | -1600, -1130, 0 | amb_w | 169x117 | 279 corridor 320 | 10/152 |  | crowds | leaves 152 of a corridor 279 wide (the widest route body is 144 across) | -1664, -1146 | fine |
| d05 | w_fire_ante_e | horn_fire_bowl | 660, 6400, 0 | antechamber | 169x117 | 512 corridor 512 | 51/344 |  | fine | clear |  |  |
| d05 | w_fire_ante_w | horn_fire_bowl | -660, 6400, 0 | antechamber | 169x117 | 512 corridor 512 | 51/344 |  | fine | clear |  |  |
| d05 | w_fire_ash | horn_fire_bowl | -5020, 2080, -768 | ash_crypt | 169x117 | 277 | 54/64 |  | fine | clear |  |  |
| d05 | w_fire_cate_1 | horn_fire_bowl | -2100, 3700, -768 | cat_e | 169x117 | 407 corridor 448 | -3/241 |  | fine | clear |  |  |
| d05 | w_fire_cate_2 | horn_fire_bowl | -2100, 5700, -768 | cat_e | 169x117 | 407 corridor 448 | -3/241 |  | fine | clear |  |  |
| d05 | w_fire_catn_1 | horn_fire_bowl | -5500, 6290, -768 | cat_n | 169x117 | 448 corridor 448 | 29/302 | doorway bone_stair/cat_n (320 wide) to doorway cat_w/cat_n (320 wide) | fine | clear |  |  |
| d05 | w_fire_catn_2 | horn_fire_bowl | -4600, 6580, -768 | cat_n | 169x117 | 448 corridor 448 | 12/319 |  | fine | clear |  |  |
| d05 | w_fire_catn_3 | horn_fire_bowl | -3300, 6290, -768 | cat_n | 169x117 | 448 corridor 448 | 29/302 | doorway bone_stair/cat_n (320 wide) to doorway cat_n/hunger (320 wide) | fine | clear |  |  |
| d05 | w_fire_catn_4 | horn_fire_bowl | -2200, 6580, -768 | cat_n | 169x117 | 477 | 11/335 | doorway bone_stair/cat_n (320 wide) to doorway cat_n/first_eaten (192 wide) | fine | on the line from doorway bone_stair/cat_n (320 wide) to doorway cat_n/first_eaten (192 wide) (a wide room: walked round) |  |  |
| d05 | w_fire_cats_1 | horn_fire_bowl | -5300, 2700, -768 | cat_s | 169x117 | 448 corridor 448 | 23/308 | doorway cat_s/ash_crypt (224 wide) to doorway cat_w/cat_s (320 wide) | crowds | in front of the doorway cat_w/cat_s (320 wide) | -5180, 2732 | fine |
| d05 | w_fire_cats_2 | horn_fire_bowl | -2900, 2990, -768 | cat_s | 169x117 | 448 corridor 448 | 18/313 | doorway cat_s/ash_crypt (224 wide) to doorway cat_s/cat_e (320 wide) | fine | clear |  |  |
| d05 | w_fire_catw_1 | horn_fire_bowl | -5930, 3300, -768 | cat_w | 169x117 | 448 corridor 448 | 4/275 |  | fine | clear |  |  |
| d05 | w_fire_catw_2 | horn_fire_bowl | -5930, 5600, -768 | cat_w | 169x117 | 407 corridor 448 | 4/234 |  | fine | clear |  |  |
| d05 | w_fire_court_1 | horn_fire_bowl | 4352, 5280, 0 | court | 169x117 | 179 | 26/37 | doorway walk_e/court (384 wide) to doorway walk_w/court (384 wide) | fine | on the line from doorway walk_e/court (384 wide) to doorway walk_w/court (384 wide) (a wide room: walked round) |  |  |
| d05 | w_fire_court_2 | horn_fire_bowl | 4864, 5280, 0 | court | 169x117 | 179 | 26/37 | doorway walk_e/court (384 wide) to doorway walk_w/court (384 wide) | fine | on the line from doorway walk_e/court (384 wide) to doorway walk_w/court (384 wide) (a wide room: walked round) |  |  |
| d05 | w_fire_court_3 | horn_fire_bowl | 4608, 4600, 0 | court | 169x117 | 1328 | 359/852 | doorway walk_e/court (384 wide) to doorway walk_s/court (384 wide) | fine | on the line from doorway walk_e/court (384 wide) to doorway walk_s/court (384 wide) (a wide room: walked round) |  |  |
| d05 | w_fire_court_4 | horn_fire_bowl | 4608, 5960, 0 | court | 169x117 | 1261 | 360/784 | doorway walk_e/court (384 wide) to doorway walk_n/court (384 wide) | fine | on the line from doorway walk_e/court (384 wide) to doorway walk_n/court (384 wide) (a wide room: walked round) |  |  |
| d05 | w_fire_dais_e | horn_fire_bowl | 470, 8640, 0 | sanctum | 169x117 | 205 | -82/118 |  | fine | clear |  |  |
| d05 | w_fire_dais_w | horn_fire_bowl | -470, 8640, 0 | sanctum | 169x117 | 205 | -77/113 |  | fine | clear |  |  |
| d05 | w_fire_greed_dn | horn_fire_bowl | 7160, 5672, 0 | greed | 169x117 | 354 | 99/138 |  | fine | clear |  |  |
| d05 | w_fire_greed_ds | horn_fire_bowl | 7160, 4760, 0 | greed | 169x117 | 354 | 98/98 |  | fine | clear |  |  |
| d05 | w_fire_greed_n | horn_fire_bowl | 6320, 5670, 0 | greed | 169x117 | 331 | 102/112 |  | fine | clear |  |  |
| d05 | w_fire_greed_s | horn_fire_bowl | 6320, 4760, 0 | greed | 169x117 | 328 | 71/98 |  | fine | clear |  |  |
| d05 | w_fire_hunger_e | horn_fire_bowl | -3780, 6060, -768 | hunger | 169x117 | 460 corridor 640 | 13/278 |  | crowds | in front of the doorway cat_n/hunger (320 wide) | -3780, 5836 | fine |
| d05 | w_fire_hunger_w | horn_fire_bowl | -4220, 6060, -768 | hunger | 169x117 | 490 corridor 640 | 18/303 |  | crowds | in front of the doorway cat_n/hunger (320 wide) | -4156, 5844 | fine |
| d05 | w_fire_hwalk_1 | horn_fire_bowl | 1500, 7700, 0 | harvest_walk | 169x117 | 313 | -3/200 |  | fine | clear |  |  |
| d05 | w_fire_hwalk_2 | horn_fire_bowl | 3000, 7920, 0 | harvest_walk | 169x117 | 343 | 16/210 |  | fine | clear |  |  |
| d05 | w_fire_hwalk_3 | horn_fire_bowl | 4020, 7200, 0 | harvest_walk | 169x117 | 512 | -11/354 |  | fine | clear |  |  |
| d05 | w_fire_landing_e | horn_fire_bowl | 1300, 4790, 384 | east_landing | 169x117 | 256 | 27/68 |  | crowds | in front of the doorway east_passage/east_landing (256 wide) | 980, 4774 | fine |
| d05 | w_fire_landing_w | horn_fire_bowl | -1300, 4790, 384 | west_landing | 169x117 | 256 | 41/94 |  | crowds | in front of the doorway west_passage/west_landing (256 wide) | -1016, 4790 | fine |
| d05 | w_fire_loft_e | horn_fire_bowl | 900, -380, 768 | south_loft | 169x117 | 294 | 82/95 |  | fine | clear |  |  |
| d05 | w_fire_loft_w | horn_fire_bowl | -900, -380, 768 | south_loft | 169x117 | 294 | 66/69 |  | fine | clear |  |  |
| d05 | w_fire_oute_1 | horn_fire_bowl | 1740, 1000, 384 | outer_e | 169x117 | 343 corridor 384 | -3/177 |  | fine | clear |  |  |
| d05 | w_fire_oute_2 | horn_fire_bowl | 1740, 2500, 384 | outer_e | 169x117 | 343 corridor 384 | -3/177 |  | fine | clear |  |  |
| d05 | w_fire_oute_3 | horn_fire_bowl | 1530, 4100, 384 | outer_e | 169x117 | 396 | 13/215 |  | crowds | in front of the doorway outer_e/cloister_stair (256 wide); in front of the stair of 12 steps (top) | 1546, 3844 | fine |
| d05 | w_fire_outw_1 | horn_fire_bowl | -1530, 1000, 384 | outer_w | 169x117 | 398 | 8/215 |  | crowds | in front of the doorway scorched/outer_w (256 wide); in front of the stair of 12 steps (top) | -1546, 1192 | fine |
| d05 | w_fire_outw_2 | horn_fire_bowl | -1740, 2500, 384 | outer_w | 169x117 | 343 corridor 384 | -39/213 |  | fine | clear |  |  |
| d05 | w_fire_outw_3 | horn_fire_bowl | -1740, 4100, 384 | outer_w | 169x117 | 384 corridor 384 | 2/213 |  | fine | clear |  |  |
| d05 | w_fire_pen_1 | horn_fire_bowl | -3760, -1700, 0 | penitents | 169x117 | 962 | 234/611 |  | fine | clear |  |  |
| d05 | w_fire_pen_2 | horn_fire_bowl | -3760, -1000, 0 | penitents | 169x117 | 1440 | 633/638 |  | fine | clear |  |  |
| d05 | w_fire_pen_3 | horn_fire_bowl | -3760, -300, 0 | penitents | 169x117 | 1412 | 596/657 |  | fine | clear |  |  |
| d05 | w_fire_pen_4 | horn_fire_bowl | -4380, 130, 0 | penitents | 169x117 | 320 | 95/107 |  | fine | clear |  |  |
| d05 | w_fire_pit | horn_fire_bowl | -2560, 5240, -768 | bone_pit | 169x117 | 235 | 29/51 |  | fine | clear |  |  |
| d05 | w_fire_pit_2 | horn_fire_bowl | -2560, 4300, -768 | bone_pit | 169x117 | 548 | 60/375 |  | fine | clear |  |  |
| d05 | w_fire_pool_1 | horn_fire_bowl | -5440, 4290, -768 | black_pool | 169x117 | 269 | 11/84 |  | fine | clear |  |  |
| d05 | w_fire_pool_2 | horn_fire_bowl | -4450, 4990, -768 | black_pool | 169x117 | 271 | 22/76 |  | fine | clear |  |  |
| d05 | w_fire_prg_1 | horn_fire_bowl | 2400, 600, 384 | pride_gallery | 169x117 | 238 corridor 320 | -16/137 |  | crowds | leaves 137 of a corridor 238 wide (the widest route body is 144 across) | 2528, 600 | fine |
| d05 | w_fire_prg_2 | horn_fire_bowl | 3600, 770, 384 | pride_gallery | 169x117 | 320 corridor 320 | 8/195 |  | fine | clear |  |  |
| d05 | w_fire_pride_de | horn_fire_bowl | 5172, 984, 384 | pride | 169x117 | 383 | 127/138 |  | fine | clear |  |  |
| d05 | w_fire_pride_dw | horn_fire_bowl | 4300, 984, 384 | pride | 169x117 | 334 | 78/125 |  | fine | clear |  |  |
| d05 | w_fire_pride_e | horn_fire_bowl | 4990, 140, 384 | pride | 169x117 | 566 | 94/358 |  | crowds | in front of the doorway trophy/pride (320 wide) | 5022, 140 | fine |
| d05 | w_fire_pride_w | horn_fire_bowl | 4480, 140, 384 | pride | 169x117 | 639 | 70/413 |  | crowds | in front of the doorway trophy/pride (320 wide) | 4448, 140 | fine |
| d05 | w_fire_sanctum_se | horn_fire_bowl | 300, 7000, 0 | sanctum | 169x117 | 580 | 140/327 |  | fine | clear |  |  |
| d05 | w_fire_sanctum_sw | horn_fire_bowl | -300, 7000, 0 | sanctum | 169x117 | 577 | 118/314 |  | fine | clear |  |  |
| d05 | w_fire_trophy_1 | horn_fire_bowl | 4300, -1600, 384 | trophy | 169x117 | 439 | 99/176 |  | fine | clear |  |  |
| d05 | w_fire_trophy_2 | horn_fire_bowl | 5170, -1600, 384 | trophy | 169x117 | 441 | 115/197 |  | crowds | takes 54% of the stand room before chest:w_trophy | 5138, -1600 | fine |
| d05 | w_fire_trophy_3 | horn_fire_bowl | 4300, -500, 384 | trophy | 169x117 | 1018 | 194/704 |  | fine | clear |  |  |
| d05 | w_fire_trophy_4 | horn_fire_bowl | 5170, -500, 384 | trophy | 169x117 | 996 | 119/708 |  | fine | clear |  |  |
| d05 | w_fire_walke | horn_fire_bowl | 6100, 6760, 0 | walk_e | 169x117 | 541 corridor 512 | -11/383 |  | fine | clear |  |  |
| d05 | w_fire_walke_2 | horn_fire_bowl | 6100, 3800, 0 | walk_e | 169x117 | 545 corridor 512 | -11/387 |  | fine | clear |  |  |
| d05 | w_fire_walkn | horn_fire_bowl | 5560, 6770, 0 | walk_n | 169x117 | 512 corridor 512 | 14/381 |  | fine | clear |  |  |
| d05 | w_fire_walkn_2 | horn_fire_bowl | 4300, 6770, 0 | walk_n | 169x117 | 512 corridor 512 | 14/381 |  | fine | clear |  |  |
| d05 | w_fire_walks | horn_fire_bowl | 5560, 3790, 0 | walk_s | 169x117 | 512 corridor 512 | 25/370 |  | fine | clear |  |  |
| d05 | w_fire_walks_2 | horn_fire_bowl | 4300, 3790, 0 | walk_s | 169x117 | 512 corridor 512 | 25/370 |  | fine | clear |  |  |
| d05 | w_fire_walkw | horn_fire_bowl | 3120, 3800, 0 | walk_w | 169x117 | 238 | 26/52 |  | fine | clear |  |  |
| d05 | w_fire_walkw_2 | horn_fire_bowl | 3120, 6760, 0 | walk_w | 169x117 | 238 | 54/66 |  | fine | clear |  |  |
| d05 | w_fire_westdoor | horn_fire_bowl | -1500, 7700, 0 | west_door | 169x117 | 384 corridor 384 | 31/236 | doorway sanctum/west_door (256 wide) to doorway west_door/bone_stair (320 wide) | crowds | in front of the doorway west_door/bone_stair (320 wide); in front of the stair of 24 steps (top) | -1452, 7884 | fine |
| d05 | w_fire_wrath_de | horn_fire_bowl | -3412, 1240, 0 | wrath | 169x117 | 371 | 116/138 |  | fine | clear |  |  |
| d05 | w_fire_wrath_dw | horn_fire_bowl | -4300, 1240, 0 | wrath | 169x117 | 356 | 99/127 |  | fine | clear |  |  |
| d05 | w_fire_wrath_e | horn_fire_bowl | -3610, 400, 0 | wrath | 169x117 | 685 | 61/507 |  | crowds | in front of the doorway penitents/wrath (320 wide) | -3578, 400 | fine |
| d05 | w_fire_wrath_w | horn_fire_bowl | -4100, 400, 0 | wrath | 169x117 | 685 | 58/511 |  | crowds | in front of the doorway penitents/wrath (320 wide) | -4132, 400 | fine |
| d05 | w_fount | hive_fount | 4608, 5280, 24 | court | 560x560 | 872 | -85/399 | doorway walk_e/court (384 wide) to doorway walk_s/court (384 wide) | crowds | takes 75% of the stand room before w_cask_court (accepted: the Luck cask is set against the court's fount by design; the party drinks from its north side (BZ)) |  |  |
| d05 | w_pyre_greed | horn_fire_bowl | 7312, 5216, 160 | greed | 169x117 | 262 | 67/78 |  | fine | clear |  |  |
| d05 | w_pyre_hunger | horn_fire_bowl | -4000, 4640, -608 | hunger | 169x117 | 461 corridor 640 | 144/149 |  | crowds | stands in the middle of a corridor 461 wide (gaps 144 and 149) (accepted: the Hunger chapel's pyre on its plinth in the chapel's middle, 144 and 149 clear either side (BZ)) |  |  |
| d05 | w_pyre_pride | horn_fire_bowl | 4736, 1136, 544 | pride | 200x200 | - | - |  | fine | no collision indoors (walk-through) |  |  |
| d05 | w_pyre_wrath | horn_fire_bowl | -3856, 1392, 160 | wrath | 200x200 | - | - |  | fine | no collision indoors (walk-through) |  |  |
| d06 | fire_exit_e | horn_fire_bowl | 400, -260, 0 | lips | 169x117 | 567 | 71/383 |  | fine | clear |  |  |
| d06 | fire_exit_w | horn_fire_bowl | -400, -260, 0 | lips | 169x117 | 567 | 76/374 |  | fine | clear |  |  |
| d06 | fire_gall | horn_fire_bowl | 3300, 7880, -1152 | gall | 169x117 | 339 | 68/103 |  | fine | clear |  |  |
| d06 | fire_hoard | horn_fire_bowl | -1250, 8660, -1536 | hoard | 169x117 | 291 | 66/66 |  | fine | clear |  |  |
| d06 | fire_hoard2 | horn_fire_bowl | -1950, 8220, -1536 | hoard | 169x117 | 269 | 52/58 |  | fine | clear |  |  |
| d06 | fire_landing_e | horn_fire_bowl | 450, 5620, -1152 | stomach | 169x117 | 1287 | 64/1102 | doorway shaft/stomach (288 wide) to event face 30 (224 wide) | fine | on the line from doorway shaft/stomach (288 wide) to event face 30 (224 wide) (a wide room: walked round) |  |  |
| d06 | fire_landing_w | horn_fire_bowl | -450, 5620, -1152 | stomach | 169x117 | 1393 | 150/1079 |  | fine | clear |  |  |
| d06 | fire_ledge_e | horn_fire_bowl | 700, 7400, -1152 | stomach | 169x117 | 1238 | 300/777 | doorway stomach/pylorus (256 wide) to event face 30 (224 wide) | fine | on the line from doorway stomach/pylorus (256 wide) to event face 30 (224 wide) (a wide room: walked round) |  |  |
| d06 | fire_ledge_w | horn_fire_bowl | -700, 7400, -1152 | stomach | 169x117 | 1198 | 326/743 |  | fine | clear |  |  |
| d06 | fire_lips_e | horn_fire_bowl | 480, 300, 0 | lips | 169x117 | 201 | 10/40 |  | fine | clear |  |  |
| d06 | fire_lips_w | horn_fire_bowl | -480, 300, 0 | lips | 169x117 | 201 | 25/63 |  | fine | clear |  |  |
| d06 | fire_liver | horn_fire_bowl | -2000, 7880, -1152 | liver | 169x117 | 361 | 67/126 |  | fine | clear |  |  |
| d06 | fire_liver2 | horn_fire_bowl | -3300, 7200, -1152 | liver | 169x117 | 837 | 267/441 |  | fine | clear |  |  |
| d06 | fire_pharynx_e | horn_fire_bowl | 420, 2700, -384 | pharynx | 169x117 | 847 | 128/604 | doorway pharynx/esophagus (256 wide) to doorway pharynx/sal_duct (256 wide) | fine | on the line from doorway pharynx/esophagus (256 wide) to doorway pharynx/sal_duct (256 wide) (a wide room: walked round) |  |  |
| d06 | fire_pharynx_w | horn_fire_bowl | -420, 2700, -384 | pharynx | 169x117 | 847 | 123/606 | doorway pharynx/esophagus (256 wide) to doorway pharynx/windpipe (256 wide) | fine | on the line from doorway pharynx/esophagus (256 wide) to doorway pharynx/windpipe (256 wide) (a wide room: walked round) |  |  |
| d07 | fire_aisle_n1 | horn_fire_bowl | -1536, -3500, -640 | cathedral | 169x117 | 1021 | 140/739 |  | fine | clear |  |  |
| d07 | fire_aisle_n2 | horn_fire_bowl | -512, -3500, -640 | cathedral | 169x117 | 1918 | 862/887 | doorway cathedral/chapel_n1 (256 wide) to doorway cathedral/chapel_n2 (256 wide) | fine | on the line from doorway cathedral/chapel_n1 (256 wide) to doorway cathedral/chapel_n2 (256 wide) (a wide room: walked round) |  |  |
| d07 | fire_aisle_n3 | horn_fire_bowl | 512, -3500, -640 | cathedral | 169x117 | 1272 | 122/976 | doorway cathedral/chapel_n1 (256 wide) to doorway cathedral/chapel_n2 (256 wide) | crowds | in front of the doorway cathedral/chapel_n2 (256 wide) | 448, -3516 | fine |
| d07 | fire_aisle_s1 | horn_fire_bowl | -1024, -5360, -640 | cathedral | 169x117 | 1535 | 134/1227 | doorway cathedral/chapel_n1 (256 wide) to doorway cathedral/grotto (256 wide) | crowds | in front of the doorway cathedral/grotto (256 wide) | -832, -5328 | fine |
| d07 | fire_aisle_s2 | horn_fire_bowl | 0, -5360, -640 | cathedral | 169x117 | 1802 | 141/1508 | doorway cathedral/chapel_s2 (256 wide) to doorway cathedral/grotto (256 wide) | fine | on the line from doorway cathedral/chapel_s2 (256 wide) to doorway cathedral/grotto (256 wide) (a wide room: walked round) |  |  |
| d07 | fire_aisle_s3 | horn_fire_bowl | 1024, -5360, -640 | cathedral | 169x117 | 742 | 114/500 |  | fine | clear |  |  |
| d07 | fire_atlas_n | horn_fire_bowl | -4180, -2090, -384 | atlas | 169x117 | 898 | 10/758 |  | blocks | stands in the doorway foramen/atlas (320 wide) | -4132, -2338 | fine |
| d07 | fire_atlas_s | horn_fire_bowl | -3880, -3700, -384 | atlas | 169x117 | 1012 | 153/712 | doorway atlas/nave (320 wide) to doorway foramen/atlas (320 wide) | blocks | in front of the doorway atlas/nave (320 wide); cuts the floor for a 72x201 monster body (no way round within 1280) | -4072, -3492 | fine |
| d07 | fire_brain_1 | horn_fire_bowl | -3700, 330, 0 | brain | 169x117 | 998 | 298/584 |  | fine | clear |  |  |
| d07 | fire_brain_2 | horn_fire_bowl | -3700, -330, 0 | brain | 169x117 | 1188 | 397/620 |  | fine | clear |  |  |
| d07 | fire_brain_3 | horn_fire_bowl | -4400, 0, 0 | brain | 169x117 | 987 | 311/525 |  | fine | clear |  |  |
| d07 | fire_drowned | horn_fire_bowl | -800, -2830, -640 | chapel_n1 | 169x117 | 259 | 20/65 |  | fine | clear |  |  |
| d07 | fire_gallery_e | horn_fire_bowl | -2100, 620, 320 | palate | 169x117 | 293 | 83/93 | doorway palate/eye_n (192 wide) to doorway palate/eye_s (192 wide) | blocks | in front of the doorway palate/eye_n (192 wide); cuts the floor for a 56x198 monster body (no way round within 1280) | -1988, 556 | fine |
| d07 | fire_gallery_w | horn_fire_bowl | -2800, 620, 320 | palate | 169x117 | 292 | 84/91 |  | fine | clear |  |  |
| d07 | fire_jaw_e | horn_fire_bowl | -2950, -4262, -384 | nave | 169x117 | 558 | 56/389 |  | blocks | in front of the event face 23 (320 wide); in front of the stair of 8 steps (top); cuts the floor for a 64x232 monster body (no way round within 1280) | -2990, -4174 | fine |
| d07 | fire_jaw_w | horn_fire_bowl | -2950, -4600, -384 | nave | 169x117 | 400 | 39/244 |  | blocks | in front of the event face 23 (320 wide); in front of the stair of 8 steps (top); cuts the floor for a 64x232 monster body (no way round within 1280) | -3270, -4584 | fine |
| d07 | fire_jaws_e | horn_fire_bowl | -1180, 300, 0 | jaws | 169x117 | 231 | 27/84 |  | fine | clear |  |  |
| d07 | fire_jaws_w | horn_fire_bowl | -1180, -300, 0 | jaws | 169x117 | 231 | 28/42 |  | fine | clear |  |  |
| d07 | fire_landing_e | horn_fire_bowl | 3870, -4800, -896 | run | 169x117 | 297 | 69/110 |  | fine | clear |  |  |
| d07 | fire_landing_w | horn_fire_bowl | 3300, -4800, -896 | run | 169x117 | 297 | 53/85 |  | fine | clear |  |  |
| d07 | fire_ledge_ne | horn_fire_bowl | 4020, 700, -896 | pelvis | 169x117 | 1372 | 495/708 |  | fine | clear |  |  |
| d07 | fire_ledge_nw | horn_fire_bowl | 3150, 700, -896 | pelvis | 169x117 | 1402 | 500/733 |  | fine | clear |  |  |
| d07 | fire_ledge_se | horn_fire_bowl | 3970, -1300, -896 | pelvis | 169x117 | 1468 | 608/691 |  | fine | clear |  |  |
| d07 | fire_ledge_sw | horn_fire_bowl | 3200, -1300, -896 | pelvis | 169x117 | 1498 | 633/696 |  | fine | clear |  |  |
| d07 | fire_lever | horn_fire_bowl | 990, -2830, -640 | chapel_n2 | 169x117 | 259 | 23/63 |  | fine | clear |  |  |
| d07 | fire_pad_1 | horn_fire_bowl | -4240, -2400, -360 | atlas | 169x117 | 1215 | 418/642 |  | fine | clear |  |  |
| d07 | fire_pad_2 | horn_fire_bowl | -3822, -2900, -360 | atlas | 169x117 | 1647 | 709/821 |  | fine | clear |  |  |
| d07 | fire_pad_3 | horn_fire_bowl | -4240, -3400, -360 | atlas | 169x117 | 1236 | 484/635 |  | fine | clear |  |  |
| d07 | fire_spine_e | horn_fire_bowl | 1430, -4280, -640 | cathedral | 169x117 | 1260 | 270/859 | doorway cathedral/chapel_n2 (256 wide) to doorway cathedral/sternum (320 wide) | crowds | in front of the doorway cathedral/sternum (320 wide); in front of the event face 26 (320 wide) | 1182, -4344 | fine |
| d07 | fire_spine_w | horn_fire_bowl | -2200, -4280, -640 | cathedral | 169x117 | 1260 | 287/860 |  | crowds | in front of the stair of 8 steps (foot) | -1952, -4344 | fine |
| d07 | fire_sternum_n | horn_fire_bowl | 1680, -4150, -640 | sternum | 169x117 | 303 | 75/110 |  | fine | clear |  |  |
| d07 | fire_sternum_s | horn_fire_bowl | 1680, -4712, -640 | sternum | 169x117 | 241 | 24/56 |  | fine | clear |  |  |
| d07 | fire_stone | horn_fire_bowl | 990, -5580, -640 | chapel_s2 | 169x117 | 272 | 45/68 |  | fine | clear |  |  |
| d07 | fire_tooth | horn_fire_bowl | -700, -1000, 0 | tooth_store | 169x117 | 413 | 64/187 |  | fine | clear |  |  |
| d07 | fire_vault | horn_fire_bowl | 3360, 1750, -896 | tail_vault | 169x117 | 239 | 34/84 |  | fine | clear |  |  |
| d07 | fire_vertebra_1 | horn_fire_bowl | 3470, -3900, -880 | run | 169x117 | 730 | 192/373 |  | fine | clear |  |  |
| d07 | fire_vertebra_2 | horn_fire_bowl | 3700, -3388, -880 | run | 169x117 | 697 | 145/377 | doorway run/marrow (192 wide) to doorway run/pelvis (320 wide) | fine | on the line from doorway run/marrow (192 wide) to doorway run/pelvis (320 wide) (a wide room: walked round) |  |  |
| d07 | fire_vertebra_3 | horn_fire_bowl | 3470, -2876, -880 | run | 169x117 | 730 | 177/407 | doorway run/pelvis (320 wide) to doorway tailbone/run (320 wide) | fine | on the line from doorway run/pelvis (320 wide) to doorway tailbone/run (320 wide) (a wide room: walked round) |  |  |
| d07 | fire_vertebra_4 | horn_fire_bowl | 3700, -2364, -880 | run | 169x117 | 730 | 142/423 | doorway run/marrow (192 wide) to doorway run/pelvis (320 wide) | fine | on the line from doorway run/marrow (192 wide) to doorway run/pelvis (320 wide) (a wide room: walked round) |  |  |
| d08 | fire_anvil_1 | horn_fire_bowl | -1250, -9200, -768 | anvil | 169x117 | 740 | 298/330 |  | fine | closes a gap for a 64x240 monster body; a way round is close by |  |  |
| d08 | fire_anvil_2 | horn_fire_bowl | 1250, -9200, -768 | anvil | 169x117 | 789 | 272/395 |  | fine | closes a gap for a 64x240 monster body; a way round is close by |  |  |
| d08 | fire_armoury_1 | horn_fire_bowl | 2450, -3750, -384 | armoury | 169x117 | 388 | 64/183 |  | crowds | in front of the event face 38 (32 wide) | 2482, -3750 | fine |
| d08 | fire_armoury_2 | horn_fire_bowl | 3450, -5280, -384 | armoury | 169x117 | 257 | 62/83 |  | crowds | in front of the event face 41 (32 wide) | 3402, -5240 | fine |
| d08 | fire_armoury_mid | horn_fire_bowl | 2944, -4512, -384 | armoury | 169x117 | 1259 | 546/560 | event face 38 (32 wide) to event face 41 (32 wide) | fine | on the line from event face 38 (32 wide) to event face 41 (32 wide) (a wide room: walked round) |  |  |
| d08 | fire_armoury_n | horn_fire_bowl | 2500, -5280, -384 | armoury | 169x117 | 317 | 48/118 |  | fine | clear |  |  |
| d08 | fire_bay_e | horn_fire_bowl | 3700, -4290, -384 | bay_e | 169x117 | 391 | -34/311 |  | fine | clear |  |  |
| d08 | fire_bay_n | horn_fire_bowl | 4100, -1020, 0 | bay_n | 169x117 | 180 | -32/95 |  | fine | clear |  |  |
| d08 | fire_bay_s | horn_fire_bowl | -4100, -9620, -1152 | bay_s | 169x117 | 392 | -36/281 |  | fine | clear |  |  |
| d08 | fire_bay_w | horn_fire_bowl | -3700, -4290, -384 | bay_w | 169x117 | 391 | -34/295 |  | fine | clear |  |  |
| d08 | fire_bellows | horn_fire_bowl | -2050, -950, 0 | bellows | 169x117 | 313 | 11/166 |  | fine | clear |  |  |
| d08 | fire_cistern_1 | horn_fire_bowl | -5850, -7520, -1152 | cistern | 169x117 | 280 | 65/98 |  | fine | clear |  |  |
| d08 | fire_cistern_2 | horn_fire_bowl | -5850, -8480, -1152 | cistern | 169x117 | 280 | 57/64 |  | fine | clear |  |  |
| d08 | fire_conduit | horn_fire_bowl | 2880, -1180, 0 | conduit_n | 169x117 | 256 corridor 256 | -4/143 |  | crowds | in front of the event face 28 (224 wide); leaves 143 of a corridor 256 wide (the widest route body is 128 across) | 4100, -1400, 0 | fine |
| d08 | fire_gate_e | horn_fire_bowl | 330, -110, 0 | gate | 169x117 | 201 | -26/59 |  | fine | clear |  |  |
| d08 | fire_gate_w | horn_fire_bowl | -330, -110, 0 | gate | 169x117 | 201 | -13/79 |  | fine | clear |  |  |
| d08 | fire_ore_1 | horn_fire_bowl | -1200, -900, 0 | ore_hall | 169x117 | 277 | -6/110 |  | fine | clear |  |  |
| d08 | fire_ore_2 | horn_fire_bowl | 1200, -900, 0 | ore_hall | 169x117 | 338 | 25/150 |  | fine | clear |  |  |
| d08 | fire_ore_3 | horn_fire_bowl | -300, -1560, 0 | ore_hall | 169x117 | 210 | 16/57 |  | fine | clear |  |  |
| d08 | fire_ore_4 | horn_fire_bowl | 300, -1560, 0 | ore_hall | 169x117 | 690 | 32/545 |  | fine | clear |  |  |
| d08 | fire_range | horn_fire_bowl | 1680, -8280, -768 | range | 169x117 | 302 | 32/98 |  | fine | clear |  |  |
| d08 | fire_slag | horn_fire_bowl | -3200, -7000, -1152 | slag_pits | 169x117 | 388 | 71/149 | doorway drain/slag_pits (256 wide) to doorway slag_pits/bay_s (224 wide) | crowds | in front of the doorway drain/slag_pits (256 wide) | -3200, -7224 | fine |
| d08 | fire_soot | horn_fire_bowl | -3300, -1100, 0 | soot | 169x117 | 179 | 32/33 |  | fine | clear |  |  |
| d08 | fire_store_1 | horn_fire_bowl | 1400, -950, 0 | ore_store | 169x117 | 246 | 51/78 |  | fine | clear |  |  |
| d08 | fire_store_2 | horn_fire_bowl | 2650, -1550, 0 | ore_store | 169x117 | 348 | 28/174 |  | fine | clear |  |  |
| d08 | fire_vault | horn_fire_bowl | 1250, -11140, -768 | vault | 169x117 | 265 | 36/91 |  | fine | clear |  |  |
| d08 | fire_yard_1 | horn_fire_bowl | -1430, -7500, -768 | yard | 169x117 | 303 | 82/103 |  | fine | clear |  |  |
| d08 | fire_yard_2 | horn_fire_bowl | 1430, -7500, -768 | yard | 169x117 | 303 | 66/78 |  | fine | clear |  |  |
| d08 | fire_yard_3 | horn_fire_bowl | -1430, -8600, -768 | yard | 169x117 | 297 | 63/75 |  | fine | clear |  |  |
| d08 | fire_yard_4 | horn_fire_bowl | 1430, -8600, -768 | yard | 169x117 | 297 | 79/100 |  | fine | clear |  |  |
| d08 | fire_yard_5 | horn_fire_bowl | -1450, -8050, -768 | yard | 169x117 | 851 | 110/620 |  | fine | clear |  |  |
| d08 | fire_yard_6 | horn_fire_bowl | 1450, -8050, -768 | yard | 169x117 | 855 | 117/617 | doorway yard/anvil (512 wide) to doorway yard/range (288 wide) | blocks | stands in the doorway yard/range (288 wide) | 1226, -8170 | fine |
| d08 | fire_yard_7 | horn_fire_bowl | -700, -7480, -768 | yard | 169x117 | 615 | 85/362 |  | fine | clear |  |  |
| d08 | fire_yard_8 | horn_fire_bowl | 700, -7480, -768 | yard | 169x117 | 615 | 97/382 |  | fine | clear |  |  |
| d08 | ore_1 | hot_scoria | -800, -968, 48 | ore_hall | 431x295 | 695 | 97/270 | doorway gate/ore_hall (320 wide) to doorway ore_hall/bellows (288 wide) | fine | on the line from doorway gate/ore_hall (320 wide) to doorway ore_hall/bellows (288 wide) (a wide room: walked round); closes a gap for the party; a way round is close by |  |  |
| d08 | ore_2 | hot_scoria | -560, -1512, 48 | ore_hall | 431x295 | 499 | -103/274 |  | fine | closes a gap for the party; a way round is close by |  |  |
| d08 | ore_3 | hot_scoria | 700, -968, 48 | ore_hall | 431x295 | 675 | 97/265 | doorway gate/ore_hall (320 wide) to doorway ore_hall/ore_store (288 wide) | fine | on the line from doorway gate/ore_hall (320 wide) to doorway ore_hall/ore_store (288 wide) (a wide room: walked round); closes a gap for the party; a way round is close by |  |  |
| d08 | ore_4 | hot_scoria | 880, -1512, 48 | ore_hall | 431x295 | 522 | -41/264 |  | crowds | in front of the doorway ore_hall/ore_store (288 wide) | 760, -1512 | fine |
| d08 | ore_5 | hot_scoria | 1600, -1450, 0 | ore_store | 431x295 | 496 | -18/81 |  | crowds | in front of the doorway ore_hall/ore_store (288 wide) | 1780, -1500 | fine |
| d08 | ore_6 | hot_scoria | 2300, -1000, 0 | ore_store | 431x295 | 580 | -52/236 |  | fine | clear |  |  |
| d08 | ore_7 | hot_scoria | 2000, -1450, 0 | ore_store | 431x295 | 583 | -41/253 |  | fine | clear | 2180, -1450 | fine |
| d08 | ore_8 | hot_scoria | 1700, -4368, -336 | conveyor_e | 431x295 | 343 corridor 384 | -91/139 |  | crowds | leaves 139 of a corridor 343 wide (the widest route body is 128 across) (accepted: star-iron ore on the conveyor belt along the north wall; 139 left, the widest body (128) passes (BZ)) |  |  |
| d08 | scoria_slag | hot_scoria | -3300, -9300, -1152 | slag_pits | 431x295 | 565 | 33/56 |  | crowds | takes 97% of the stand room before chest:slag | -3468, -9212 | fine |
| d09 | egg_cache | hot_scoria | -6528, 4150, -256 | bone_cache | 431x295 | 632 | 19/194 |  | crowds | in front of the doorway brood_ledge/bone_cache (256 wide); takes 54% of the stand room before chest:bone_cache | -6472, 4182 | fine |
| d09 | eggs_1 | hot_scoria | -4700, 3300, -288 | warrens | 431x295 | 542 | 44/171 | doorway warrens/brood_ledge (384 wide) to doorway warrens/pens (256 wide) | fine | on the line from doorway warrens/brood_ledge (384 wide) to doorway warrens/pens (256 wide) (a wide room: walked round) |  |  |
| d09 | eggs_2 | hot_scoria | -3800, 3300, -288 | warrens | 431x295 | 634 | -10/248 | doorway warrens/brood_ledge (384 wide) to doorway warrens/pens (256 wide) | fine | on the line from doorway warrens/brood_ledge (384 wide) to doorway warrens/pens (256 wide) (a wide room: walked round) |  |  |
| d09 | eggs_3 | hot_scoria | -4250, 3800, -288 | warrens | 431x295 | 569 | -8/235 | doorway warrens/moult (256 wide) to doorway warrens/pens (256 wide) | crowds | in front of the doorway warrens/moult (256 wide) (accepted: the egg heap fills nest 3, a sunken nest the plan sets before the Moult door; the way runs round the nest either side (BZ)) |  |  |
| d09 | eggs_perch_n | hot_scoria | -5888, 1152, -512 | roost | 431x295 | 1223 | -20/948 |  | fine | clear |  |  |
| d09 | eggs_perch_s | hot_scoria | -5888, -1152, -512 | roost | 431x295 | 897 | -80/558 |  | fine | clear |  |  |
| d09 | fire_camp_1 | horn_fire_bowl | -1500, 0, 0 | camp | 169x117 | 838 | 199/479 | doorway camp/vents (384 wide) to doorway mouth/camp (384 wide) | crowds | in front of the doorway mouth/camp (384 wide) | -1692, 0 | fine |
| d09 | fire_camp_2 | horn_fire_bowl | -2500, 0, 0 | camp | 169x117 | 1043 | 315/610 |  | fine | clear |  |  |
| d09 | fire_camp_3 | horn_fire_bowl | -1960, 760, 0 | camp | 169x117 | 60 | -29/-28 |  | crowds | in front of the doorway camp/watch (256 wide) | -1792, 616 | fine |
| d09 | fire_larder | horn_fire_bowl | -1440, 1420, 0 | larder | 169x117 | 247 | 10/64 |  | fine | clear |  |  |
| d09 | fire_overlook | horn_fire_bowl | -4700, -2220, -64 | roost | 169x117 | 76 | -23/-14 |  | fine | clear |  |  |
| d09 | fire_pens_1 | horn_fire_bowl | -3200, 2980, -256 | pens | 169x117 | 277 | 49/69 |  | fine | clear |  |  |
| d09 | fire_pens_2 | horn_fire_bowl | -2120, 2980, -256 | pens | 169x117 | 288 | 76/95 |  | fine | clear |  |  |
| d09 | fire_seep_fire | horn_fire_bowl | -2350, -3880, -1024 | seep | 169x117 | 416 | 130/168 |  | fine | clear |  |  |
| d09 | fire_watch_1 | horn_fire_bowl | -2780, 1650, 0 | watch | 169x117 | 341 | 44/180 |  | crowds | in front of the doorway watch/pens_ramp (256 wide) | -2732, 1466 | fine |
| d09 | fire_watch_2 | horn_fire_bowl | -1680, 1650, 0 | watch | 169x117 | 268 | 54/59 |  | fine | clear |  |  |
| d09 | fire_watch_3 | horn_fire_bowl | -2780, 1250, 0 | watch | 169x117 | 509 | 9/362 |  | fine | clear |  |  |
| d09 | fire_watch_4 | horn_fire_bowl | -1700, 1000, 0 | watch | 169x117 | 424 | 106/205 | doorway camp/watch (256 wide) to doorway watch/larder (256 wide) | crowds | in front of the doorway watch/larder (256 wide); in front of the event face 39 (256 wide) | -1708, 1320 | fine |
| d09 | fire_watch_5 | horn_fire_bowl | -2200, 1650, 0 | watch | 169x117 | 764 | 41/595 |  | fine | clear |  |  |
| d10 | fire_crown_3 | horn_fire_bowl | -1150, 1800, 3584 | crown | 169x117 | 246 | 51/57 |  | fine | clear |  |  |
| d10 | fire_crown_4 | horn_fire_bowl | 1150, 1800, 3584 | crown | 169x117 | 246 | 62/71 |  | fine | clear |  |  |
| d10 | fire_e3 | horn_fire_bowl | 1240, -250, 2560 | e3 | 169x117 | 487 | -12/340 |  | fine | clear |  |  |
| d10 | fire_e4_n | horn_fire_bowl | 1240, 250, 3584 | e4 | 169x117 | 201 | 12/30 |  | fine | clear |  |  |
| d10 | fire_e4_s | horn_fire_bowl | 1240, -250, 3584 | e4 | 169x117 | 487 | -12/340 |  | fine | clear |  |  |
| d10 | fire_hatch_n | horn_fire_bowl | -1440, 360, 0 | hatch | 169x117 | 205 | 3/34 |  | fine | clear |  |  |
| d10 | fire_hatch_s | horn_fire_bowl | -1440, -360, 0 | hatch | 169x117 | 260 | 65/78 |  | fine | clear |  |  |
| d10 | fire_loft_1 | horn_fire_bowl | -2540, -430, 2048 | loft | 169x117 | 235 | 32/44 |  | fine | clear |  |  |
| d10 | fire_loft_2 | horn_fire_bowl | -2540, 560, 2048 | loft | 169x117 | 232 | 42/72 |  | fine | clear |  |  |
| d10 | fire_loft_3 | horn_fire_bowl | -1430, -430, 2048 | loft | 169x117 | 238 | 51/69 |  | fine | clear |  |  |
| d10 | fire_loft_4 | horn_fire_bowl | -1430, 560, 2048 | loft | 169x117 | 235 | 26/49 |  | fine | clear |  |  |
| d10 | fire_r3a_e | horn_fire_bowl | 1240, -1240, 2304 | r3a | 169x117 | 204 | 31/55 |  | fine | clear |  |  |
| d10 | fire_r3a_w | horn_fire_bowl | -1240, -1240, 2304 | r3a | 169x117 | 204 | 15/30 |  | fine | clear |  |  |
| d10 | fire_r3b_e | horn_fire_bowl | 1240, 1240, 2816 | r3b | 169x117 | 204 | 15/30 |  | fine | clear |  |  |
| d10 | fire_r3b_w | horn_fire_bowl | -1240, 1240, 2816 | r3b | 169x117 | 204 | 31/55 |  | fine | clear |  |  |
| d10 | fire_vestry_1 | horn_fire_bowl | -2290, 370, 3072 | vestry | 169x117 | 221 | 40/64 |  | fine | clear |  |  |
| d10 | fire_vestry_2 | horn_fire_bowl | -1420, -370, 3072 | vestry | 169x117 | 218 | 37/64 |  | fine | clear |  |  |
| d10 | fire_w2 | horn_fire_bowl | -1240, 250, 2048 | w2 | 169x117 | 487 | -1/329 |  | fine | clear |  |  |
| d10 | fire_w3_n | horn_fire_bowl | -1240, 250, 3072 | w3 | 169x117 | 487 | -1/329 |  | fine | clear |  |  |
| d10 | fire_w3_s | horn_fire_bowl | -1240, -250, 3072 | w3 | 169x117 | 487 | -15/328 |  | fine | clear |  |  |
| d11 | fire_armoury_1 | horn_fire_bowl | 3200, 5660, 384 | armoury | 169x117 | 277 | 71/89 |  | fine | clear |  |  |
| d11 | fire_armoury_2 | horn_fire_bowl | 3870, 5660, 384 | armoury | 169x117 | 273 | 37/106 |  | fine | clear |  |  |
| d11 | fire_den | horn_fire_bowl | -3520, 420, 0 | den | 169x117 | 157 | 12/28 |  | fine | clear |  |  |
| d11 | fire_gate_n1 | horn_fire_bowl | -300, 180, 0 | gate | 169x117 | 543 | -32/458 |  | fine | clear |  |  |
| d11 | fire_gate_n2 | horn_fire_bowl | 300, 180, 0 | gate | 169x117 | 543 | -23/453 |  | fine | clear |  |  |
| d11 | fire_gate_s1 | horn_fire_bowl | -300, -560, 0 | gate | 169x117 | 244 | 29/65 |  | fine | closes a gap for a 56x198 monster body; a way round is close by |  |  |
| d11 | fire_gate_s2 | horn_fire_bowl | 300, -560, 0 | gate | 169x117 | 244 | 52/80 |  | fine | closes a gap for a 56x198 monster body; a way round is close by |  |  |
| d11 | fire_guard_e | horn_fire_bowl | 1300, 100, 0 | guard_e | 169x117 | 282 | 32/77 |  | fine | clear |  |  |
| d11 | fire_guard_w | horn_fire_bowl | -1300, 100, 0 | guard_w | 169x117 | 309 | 68/105 |  | crowds | in front of the doorway guard_w/kennels (256 wide); in front of the event face 29 (256 wide) | -1172, 100 | fine |
| d11 | fire_hold_e | horn_fire_bowl | 620, 7080, 528 | hold | 169x117 | 329 | 67/94 |  | fine | clear |  |  |
| d11 | fire_hold_w | horn_fire_bowl | -620, 7080, 528 | hold | 169x117 | 336 | 80/143 |  | fine | clear |  |  |
| d11 | fire_kennels_1 | horn_fire_bowl | -1560, -280, 0 | kennels | 169x117 | 337 | 47/143 |  | crowds | in front of the doorway guard_w/kennels (256 wide); in front of the event face 29 (256 wide) | -1560, -312 | fine |
| d11 | fire_kennels_2 | horn_fire_bowl | -1560, 880, 0 | kennels | 169x117 | 363 | 62/133 | doorway guard_w/kennels (256 wide) to doorway kennels/yard (256 wide) | blocks | in front of the doorway kennels/yard (256 wide); in front of the event face 46 (256 wide); cuts the floor for a 64x240 monster body (no way round within 1280) | -1696, 664 | fine |
| d11 | fire_kennels_3 | horn_fire_bowl | -2480, -280, 0 | kennels | 169x117 | 406 | 51/217 |  | crowds | in front of the doorway kennels/pen_1 (256 wide); in front of the event face 49 (256 wide) | -2256, -248 | fine |
| d11 | fire_kennels_4 | horn_fire_bowl | -2480, 880, 0 | kennels | 169x117 | 406 | 55/239 |  | crowds | in front of the doorway kennels/pen_3 (256 wide); in front of the event face 51 (256 wide) | -2256, 848 | fine |
| d11 | fire_muster_1 | horn_fire_bowl | -3200, 5660, 384 | muster | 169x117 | 277 | 54/64 |  | fine | clear |  |  |
| d11 | fire_muster_2 | horn_fire_bowl | -3870, 5660, 384 | muster | 169x117 | 273 | 38/122 |  | fine | clear |  |  |
| d11 | fire_plinth_1 | horn_fire_bowl | -704, 4640, 512 | portal_stair | 169x117 | 1678 | 238/1271 |  | fine | clear |  |  |
| d11 | fire_plinth_2 | horn_fire_bowl | 704, 4640, 512 | portal_stair | 169x117 | 1648 | 233/1246 |  | fine | clear |  |  |
| d11 | fire_plinth_3 | horn_fire_bowl | -1150, 5100, 576 | dais | 169x117 | 978 | 250/611 |  | fine | clear |  |  |
| d11 | fire_plinth_4 | horn_fire_bowl | 1150, 5100, 576 | dais | 169x117 | 955 | 259/566 |  | fine | clear |  |  |
| d11 | fire_plinth_5 | horn_fire_bowl | -1150, 5800, 576 | dais | 169x117 | 458 | -19/318 |  | fine | clear |  |  |
| d11 | fire_plinth_6 | horn_fire_bowl | 1150, 5800, 576 | dais | 169x117 | 504 | 24/306 |  | fine | clear |  |  |
| d11 | fire_rampart_e1 | horn_fire_bowl | 2150, 3300, 384 | rampart_e | 169x117 | 416 corridor 416 | 3/244 | doorway rampart_e/bastion_ne (256 wide) to doorway stair_e/rampart_e (256 wide) | crowds | in front of the doorway stair_e/rampart_e (256 wide); in front of the stair of 12 steps (top) | 2126, 3588 | fine |
| d11 | fire_rampart_e2 | horn_fire_bowl | 2150, 4600, 384 | rampart_e | 169x117 | 416 corridor 416 | 3/244 | doorway rampart_e/bastion_ne (256 wide) to doorway stair_e/rampart_e (256 wide) | crowds | in front of the doorway rampart_e/bastion_ne (256 wide) | 2126, 4024 | fine |
| d11 | fire_rampart_w1 | horn_fire_bowl | -2150, 3300, 384 | rampart_w | 169x117 | 416 corridor 416 | 8/239 | doorway rampart_w/bastion_nw (256 wide) to doorway stair_w/rampart_w (256 wide) | crowds | in front of the doorway stair_w/rampart_w (256 wide); in front of the stair of 12 steps (top) | -2126, 3588 | fine |
| d11 | fire_rampart_w2 | horn_fire_bowl | -2150, 4600, 384 | rampart_w | 169x117 | 416 corridor 416 | 8/239 | doorway rampart_w/bastion_nw (256 wide) to doorway stair_w/rampart_w (256 wide) | crowds | in front of the doorway rampart_w/bastion_nw (256 wide) | -2134, 3960 | fine |
| d11 | fire_yard_e1 | horn_fire_bowl | 1690, 2180, 0 | yard | 169x117 | 286 | 43/88 |  | fine | clear |  |  |
| d11 | fire_yard_e2 | horn_fire_bowl | 1690, 3760, 0 | yard | 169x117 | 267 | 59/88 |  | fine | closes a gap for the party; a way round is close by |  |  |
| d11 | fire_yard_w1 | horn_fire_bowl | -1690, 2180, 0 | yard | 169x117 | 283 | 76/87 |  | fine | clear |  |  |
| d11 | fire_yard_w2 | horn_fire_bowl | -1690, 3760, 0 | yard | 169x117 | 264 | 48/57 |  | fine | closes a gap for the party; a way round is close by |  |  |
| d12 | fire_banquet_1 | horn_fire_bowl | -3900, 2500, 0 | banquet | 169x117 | 397 | 69/167 |  | fine | clear |  |  |
| d12 | fire_banquet_2 | horn_fire_bowl | -3060, 3790, 0 | banquet | 169x117 | 466 | 82/271 | doorway banquet/seneschal (256 wide) to doorway banquet/ssekh_stair (256 wide) | fine | on the line from doorway banquet/seneschal (256 wide) to doorway banquet/ssekh_stair (256 wide) (a wide room: walked round) |  |  |
| d12 | fire_bower_1 | horn_fire_bowl | -3450, 5200, 384 | ssekh | 169x117 | 359 | 100/114 |  | fine | clear |  |  |
| d12 | fire_bower_2 | horn_fire_bowl | -2400, 6050, 384 | ssekh | 169x117 | 355 | 79/108 |  | fine | clear |  |  |
| d12 | fire_bridge_n | horn_fire_bowl | -300, 2450, 0 | petitions | 169x117 | 1109 | 413/522 |  | fine | clear |  |  |
| d12 | fire_bridge_n2 | horn_fire_bowl | 300, 2450, 0 | petitions | 169x117 | 1167 | 38/1014 |  | fine | clear |  |  |
| d12 | fire_cham_1 | horn_fire_bowl | 3200, 4050, 0 | chamberlain | 169x117 | 291 | 70/70 |  | fine | clear |  |  |
| d12 | fire_cham_2 | horn_fire_bowl | 3200, 4720, 0 | chamberlain | 169x117 | 288 | 70/106 |  | fine | clear |  |  |
| d12 | fire_circle_1 | fire_bowl_bright | -900, 4300, 0 | court | 200x200 | - | - |  | fine | no collision indoors (walk-through) |  |  |
| d12 | fire_circle_2 | fire_bowl_bright | 900, 4300, 0 | court | 200x200 | - | - |  | fine | no collision indoors (walk-through) |  |  |
| d12 | fire_circle_3 | fire_bowl_bright | -900, 5300, 0 | court | 200x200 | - | - |  | fine | no collision indoors (walk-through) |  |  |
| d12 | fire_circle_4 | fire_bowl_bright | 900, 5300, 0 | court | 200x200 | - | - |  | fine | no collision indoors (walk-through) |  |  |
| d12 | fire_cistern | horn_fire_bowl | -400, 3450, -384 | cistern | 169x117 | 297 | 71/88 |  | fine | clear |  |  |
| d12 | fire_dais_e | fire_bowl_bright | 380, 5950, 192 | court | 200x200 | - | - |  | fine | no collision indoors (walk-through) |  |  |
| d12 | fire_dais_w | fire_bowl_bright | -380, 5950, 192 | court | 200x200 | - | - |  | fine | no collision indoors (walk-through) |  |  |
| d12 | fire_den_1 | horn_fire_bowl | 150, 2700, -384 | mraal_den | 169x117 | 356 | 93/100 |  | fine | clear |  |  |
| d12 | fire_den_2 | horn_fire_bowl | 1130, 2700, -384 | mraal_den | 169x117 | 356 | 107/121 |  | fine | clear |  |  |
| d12 | fire_egal_1 | horn_fire_bowl | 2400, 3000, 0 | east_gallery | 169x117 | 384 corridor 384 | 67/200 | doorway east_gallery/guard_hall (256 wide) to doorway petitions/east_gallery (256 wide) | crowds | in front of the doorway east_gallery/guard_hall (256 wide); in front of the event face 30 (256 wide) | 2208, 2968 | fine |
| d12 | fire_egal_2 | horn_fire_bowl | 1900, 3150, 0 | east_gallery | 169x117 | 384 corridor 384 | 50/217 | doorway east_gallery/guard_hall (256 wide) to doorway petitions/east_gallery (256 wide) | fine | clear |  |  |
| d12 | fire_guard_1 | horn_fire_bowl | 2750, 2500, 0 | guard_hall | 169x117 | 352 | 86/103 |  | fine | clear |  |  |
| d12 | fire_guard_2 | horn_fire_bowl | 3950, 2500, 0 | guard_hall | 169x117 | 344 | 115/116 |  | fine | clear |  |  |
| d12 | fire_guard_3 | horn_fire_bowl | 3060, 3790, 0 | guard_hall | 169x117 | 770 | 122/519 | doorway e_down/guard_hall (256 wide) to doorway guard_hall/chamberlain (256 wide) | fine | on the line from doorway e_down/guard_hall (256 wide) to doorway guard_hall/chamberlain (256 wide) (a wide room: walked round) |  |  |
| d12 | fire_guard_4 | horn_fire_bowl | 3950, 3780, 0 | guard_hall | 169x117 | 330 | 62/105 |  | fine | clear |  |  |
| d12 | fire_ledge_1 | horn_fire_bowl | -100, 3420, -384 | mraal_pit | 169x117 | 260 | 43/58 |  | fine | clear |  |  |
| d12 | fire_ledge_2 | horn_fire_bowl | 1730, 3420, -384 | mraal_pit | 169x117 | 294 | 14/127 |  | crowds | in front of the doorway mraal_pit/e_down (256 wide); in front of the stair of 12 steps (foot) | 1474, 3452 | fine |
| d12 | fire_ledge_3 | horn_fire_bowl | -100, 4780, -384 | mraal_pit | 169x117 | 249 | 48/83 |  | fine | clear |  |  |
| d12 | fire_ledge_4 | horn_fire_bowl | 1730, 4780, -384 | mraal_pit | 169x117 | 252 | 32/61 |  | fine | clear |  |  |
| d12 | fire_oub_1 | horn_fire_bowl | -900, 5000, -384 | oubliette | 169x117 | 322 | 75/88 |  | fine | clear |  |  |
| d12 | fire_oub_2 | horn_fire_bowl | 900, 5000, -384 | oubliette | 169x117 | 322 | 100/105 |  | fine | clear |  |  |
| d12 | fire_pet_1 | horn_fire_bowl | -1100, 2600, 0 | petitions | 169x117 | 246 | -33/107 |  | fine | clear |  |  |
| d12 | fire_pet_2 | horn_fire_bowl | 1100, 2600, 0 | petitions | 169x117 | 476 | 176/187 |  | fine | clear |  |  |
| d12 | fire_pet_3 | horn_fire_bowl | -500, 3500, 0 | petitions | 169x117 | 1178 | 95/971 | doorway petitions/court (512 wide) to doorway petitions/west_gallery (256 wide) | fine | on the line from doorway petitions/court (512 wide) to doorway petitions/west_gallery (256 wide) (a wide room: walked round) |  |  |
| d12 | fire_pet_4 | horn_fire_bowl | 500, 3500, 0 | petitions | 169x117 | 1227 | 168/896 |  | fine | clear |  |  |
| d12 | fire_pit_1 | horn_fire_bowl | 440, 4440, -768 | mraal_pit | 169x117 | 294 | 76/100 |  | fine | clear |  |  |
| d12 | fire_pit_2 | horn_fire_bowl | 500, 3780, -768 | mraal_pit | 169x117 | 620 | 80/410 |  | fine | clear |  |  |
| d12 | fire_pit_3 | horn_fire_bowl | 720, 4420, -768 | mraal_pit | 169x117 | 605 | 133/303 |  | fine | clear |  |  |
| d12 | fire_pit_4 | horn_fire_bowl | 940, 3780, -768 | mraal_pit | 169x117 | 558 | 112/278 |  | fine | clear |  |  |
| d12 | fire_pit_5 | horn_fire_bowl | 1160, 4420, -768 | mraal_pit | 169x117 | 636 | 126/347 |  | fine | clear |  |  |
| d12 | fire_pit_6 | horn_fire_bowl | 1100, 3740, -768 | mraal_pit | 169x117 | 290 | 15/107 |  | fine | clear |  |  |
| d12 | fire_portico_n1 | horn_fire_bowl | -400, 150, 0 | portico | 169x117 | 508 | 51/321 |  | fine | clear |  |  |
| d12 | fire_portico_n2 | horn_fire_bowl | 400, 150, 0 | portico | 169x117 | 601 | -1/484 |  | fine | clear |  |  |
| d12 | fire_portico_s1 | horn_fire_bowl | -400, -380, 0 | portico | 169x117 | 580 | 40/422 |  | fine | clear |  |  |
| d12 | fire_portico_s2 | horn_fire_bowl | 400, -380, 0 | portico | 169x117 | 621 | 81/422 |  | fine | clear |  |  |
| d12 | fire_senes_1 | horn_fire_bowl | -3200, 4050, 0 | seneschal | 169x117 | 291 | 85/93 |  | fine | clear |  |  |
| d12 | fire_senes_2 | horn_fire_bowl | -3200, 4720, 0 | seneschal | 169x117 | 288 | 55/83 |  | fine | clear |  |  |
| d12 | fire_ssekh_stair | horn_fire_bowl | -2920, 4480, 192 | ssekh_stair | 169x117 | 384 stair room 384 | -26/241 |  | crowds | stands on a stair of 12 steps | -3100, 5150, 384 | fine |
| d12 | fire_treasury_1 | horn_fire_bowl | -600, 6400, 192 | treasury | 169x117 | 357 | 79/115 |  | fine | clear |  |  |
| d12 | fire_treasury_2 | horn_fire_bowl | 600, 6400, 192 | treasury | 169x117 | 368 | 121/134 |  | fine | clear |  |  |
| d12 | fire_vault | horn_fire_bowl | 400, 7700, 192 | crown_vault | 169x117 | 277 | 35/104 |  | fine | clear |  |  |
| d12 | fire_venom | horn_fire_bowl | -3720, 5800, 384 | venom | 169x117 | 214 | 3/43 |  | fine | clear |  |  |
| d12 | fire_wgal_1 | horn_fire_bowl | -2400, 3000, 0 | west_gallery | 169x117 | 384 corridor 384 | 67/200 | doorway petitions/west_gallery (256 wide) to doorway west_gallery/banquet (256 wide) | crowds | in front of the doorway west_gallery/banquet (256 wide); in front of the event face 27 (256 wide) | -2208, 2968 | fine |
| d12 | fire_wgal_2 | horn_fire_bowl | -1900, 3150, 0 | west_gallery | 169x117 | 384 corridor 384 | 50/217 | doorway petitions/west_gallery (256 wide) to doorway west_gallery/banquet (256 wide) | fine | clear |  |  |
| d12 | fire_xith_1 | horn_fire_bowl | 2380, 5200, 384 | xith | 169x117 | 355 | 81/111 |  | fine | clear |  |  |
| d12 | fire_xith_2 | horn_fire_bowl | 2380, 6050, 384 | xith | 169x117 | 335 | 95/105 |  | fine | clear |  |  |
| d12 | fire_xith_stair | horn_fire_bowl | 2920, 4480, 192 | xith_stair | 169x117 | 384 stair room 384 | -31/246 |  | crowds | stands on a stair of 12 steps | 3100, 5150, 384 | fine |
| d13 | fire_1 | horn_fire_bowl | -5450, -260, 0 | breach | 169x117 | 826 | 298/411 |  | fine | clear |  |  |
| d13 | fire_10 | horn_fire_bowl | -4080, 2260, 0 | warrens_n | 169x117 | 843 | 79/596 |  | fine | clear |  |  |
| d13 | fire_11 | horn_fire_bowl | -380, 2260, 0 | gal_n1 | 169x117 | 333 | 57/163 |  | fine | clear |  |  |
| d13 | fire_12 | horn_fire_bowl | 380, 2260, 0 | gal_n1 | 169x117 | 333 | 46/141 |  | blocks | cuts the floor for a 72x251 monster body (no way round within 1280) | 348, 2260 | fine |
| d13 | fire_13 | horn_fire_bowl | -2400, 2780, 0 | nav | 169x117 | 402 | 103/139 |  | fine | clear |  |  |
| d13 | fire_14 | horn_fire_bowl | 4600, -800, 0 | stern | 169x117 | 371 | 95/162 |  | fine | clear |  |  |
| d13 | fire_15 | horn_fire_bowl | 4600, 800, 0 | stern | 169x117 | 371 | 91/124 |  | fine | clear |  |  |
| d13 | fire_16 | horn_fire_bowl | 3560, -800, 0 | stern | 169x117 | 371 | 77/138 |  | fine | clear |  |  |
| d13 | fire_17 | horn_fire_bowl | 3560, 800, 0 | stern | 169x117 | 371 | 115/142 |  | fine | clear |  |  |
| d13 | fire_18 | horn_fire_bowl | 1600, 380, 0 | gal_e1 | 169x117 | 448 corridor 448 | 9/270 |  | fine | clear |  |  |
| d13 | fire_19 | horn_fire_bowl | -380, -2260, 0 | gal_s1 | 169x117 | 333 | 58/130 |  | blocks | cuts the floor for a 72x251 monster body (no way round within 1280) | -380, -2292 | fine |
| d13 | fire_2 | horn_fire_bowl | -5450, 260, 0 | breach | 169x117 | 833 | 341/379 |  | fine | clear |  |  |
| d13 | fire_20 | horn_fire_bowl | 380, -2260, 0 | gal_s1 | 169x117 | 333 | 80/140 |  | blocks | cuts the floor for a 72x251 monster body (no way round within 1280) | 348, -2260 | fine |
| d13 | fire_21 | horn_fire_bowl | -4600, -1100, 0 | warrens_s | 169x117 | 62 | -37/-16 |  | fine | clear |  |  |
| d13 | fire_22 | horn_fire_bowl | -3560, -1100, 0 | warrens_s | 169x117 | 300 | 66/75 |  | fine | clear |  |  |
| d13 | fire_23 | horn_fire_bowl | -4080, -2260, 0 | warrens_s | 169x117 | 843 | 113/595 |  | fine | clear |  |  |
| d13 | fire_24 | horn_fire_bowl | -1150, -2500, 0 | trophy | 169x117 | 325 | 71/137 |  | fine | clear |  |  |
| d13 | fire_25 | horn_fire_bowl | 1150, -2500, 0 | trophy | 169x117 | 325 | 54/112 |  | fine | clear |  |  |
| d13 | fire_26 | horn_fire_bowl | -1150, -3480, 0 | trophy | 169x117 | 331 | 75/97 |  | fine | clear |  |  |
| d13 | fire_27 | horn_fire_bowl | 1150, -3480, 0 | trophy | 169x117 | 331 | 100/113 |  | fine | clear |  |  |
| d13 | fire_28 | horn_fire_bowl | 4600, -800, -768 | arming | 169x117 | 62 | -37/-16 |  | fine | clear |  |  |
| d13 | fire_29 | horn_fire_bowl | 4600, 800, -768 | arming | 169x117 | 371 | 91/124 |  | fine | clear |  |  |
| d13 | fire_3 | horn_fire_bowl | -4600, -800, 0 | bow | 169x117 | 371 | 77/138 |  | fine | clear |  |  |
| d13 | fire_30 | horn_fire_bowl | 3560, -800, -768 | arming | 169x117 | 371 | 77/138 |  | fine | clear |  |  |
| d13 | fire_31 | horn_fire_bowl | 3560, 800, -768 | arming | 169x117 | 371 | 115/142 |  | fine | clear |  |  |
| d13 | fire_32 | horn_fire_bowl | -3300, -340, -1536 | keel_mid | 169x117 | 328 | 81/88 |  | fine | clear |  |  |
| d13 | fire_33 | horn_fire_bowl | -3300, 340, -1536 | keel_mid | 169x117 | 328 | 82/129 |  | fine | clear |  |  |
| d13 | fire_34 | horn_fire_bowl | -1850, -340, -1536 | keel_mid | 169x117 | 325 | 102/106 |  | fine | clear |  |  |
| d13 | fire_35 | horn_fire_bowl | -1850, 340, -1536 | keel_mid | 169x117 | 325 | 66/100 |  | fine | clear |  |  |
| d13 | fire_36 | horn_fire_bowl | -1600, -380, -1536 | approach_w | 169x117 | 448 corridor 448 | 14/265 |  | fine | clear |  |  |
| d13 | fire_37 | horn_fire_bowl | -1600, 380, -1536 | approach_w | 169x117 | 448 corridor 448 | 14/265 |  | fine | clear |  |  |
| d13 | fire_38 | horn_fire_bowl | -380, -2280, -1536 | approach_s | 169x117 | 333 | 35/153 |  | fine | clear |  |  |
| d13 | fire_39 | horn_fire_bowl | 380, -2280, -1536 | approach_s | 169x117 | 333 | 57/163 |  | fine | clear |  |  |
| d13 | fire_4 | horn_fire_bowl | -4600, 800, 0 | bow | 169x117 | 371 | 115/142 |  | fine | clear |  |  |
| d13 | fire_40 | horn_fire_bowl | -1000, -700, -1536 | atrium | 169x117 | 458 | 12/295 |  | fine | clear |  |  |
| d13 | fire_41 | horn_fire_bowl | -1000, 700, -1536 | atrium | 169x117 | 458 | 15/331 |  | fine | clear |  |  |
| d13 | fire_42 | horn_fire_bowl | 1000, -700, -1536 | atrium | 169x117 | 458 | 35/310 |  | fine | clear |  |  |
| d13 | fire_43 | horn_fire_bowl | 1000, 700, -1536 | atrium | 169x117 | 458 | 0/308 |  | fine | clear |  |  |
| d13 | fire_44 | horn_fire_bowl | -380, 2260, -1536 | regalia | 169x117 | 294 | 82/95 |  | fine | clear |  |  |
| d13 | fire_45 | horn_fire_bowl | 380, 2260, -1536 | regalia | 169x117 | 294 | 66/69 |  | fine | clear |  |  |
| d13 | fire_5 | horn_fire_bowl | -3600, -800, 0 | bow | 169x117 | 420 | 133/175 |  | fine | clear |  |  |
| d13 | fire_6 | horn_fire_bowl | -3600, 800, 0 | bow | 169x117 | 430 | 132/139 |  | fine | clear |  |  |
| d13 | fire_7 | horn_fire_bowl | -1600, -380, 0 | gal_w1 | 169x117 | 448 corridor 448 | 14/265 |  | fine | clear |  |  |
| d13 | fire_8 | horn_fire_bowl | -4600, 1100, 0 | warrens_n | 169x117 | 300 | 60/81 |  | fine | clear |  |  |
| d13 | fire_9 | horn_fire_bowl | -3560, 1100, 0 | warrens_n | 169x117 | 300 | 76/106 |  | fine | clear |  |  |
| d13 | fount | hive_fount | 0, 3000, -704 | font | 560x560 | 1260 | 342/359 |  | fine | clear |  |  |
| d14 | fire_barracks_e | horn_fire_bowl | -1650, -3400, 0 | barracks | 169x117 | 363 | 63/139 |  | fine | clear |  |  |
| d14 | fire_barracks_w | horn_fire_bowl | -2600, -3400, 0 | barracks | 169x117 | 357 | 85/154 |  | fine | clear |  |  |
| d14 | fire_bore_e | horn_fire_bowl | 3250, -1952, -384 | bore | 169x117 | 845 | 359/370 |  | fine | clear |  |  |
| d14 | fire_bore_n | horn_fire_bowl | 2406, -1100, -384 | bore | 169x117 | 821 | 312/337 |  | fine | clear |  |  |
| d14 | fire_camp1 | horn_fire_bowl | -2900, -5200, 0 | dig_camp | 169x117 | 385 | 87/136 |  | fine | clear |  |  |
| d14 | fire_camp2 | horn_fire_bowl | -1400, -5200, 0 | dig_camp | 169x117 | 62 | -36/-16 |  | fine | clear |  |  |
| d14 | fire_camp3 | horn_fire_bowl | -2900, -4200, 0 | dig_camp | 169x117 | 376 | 89/158 |  | fine | clear |  |  |
| d14 | fire_camp4 | horn_fire_bowl | -1400, -4200, 0 | dig_camp | 169x117 | 429 | 76/191 |  | fine | clear |  |  |
| d14 | fire_court1 | horn_fire_bowl | -4050, 3850, -3840 | court | 169x117 | 428 | 128/139 |  | fine | clear |  |  |
| d14 | fire_court2 | horn_fire_bowl | -2600, 3850, -3840 | court | 169x117 | 420 | 145/154 |  | fine | clear |  |  |
| d14 | fire_court3 | horn_fire_bowl | -4050, 4800, -3840 | court | 169x117 | 412 | 111/181 |  | fine | clear |  |  |
| d14 | fire_court4 | horn_fire_bowl | -2600, 4800, -3840 | court | 169x117 | 404 | 97/146 |  | fine | clear |  |  |
| d14 | fire_marrow1 | horn_fire_bowl | 5500, 1056, -2048 | marrow | 169x117 | 757 | 158/443 | doorway marrow/ossuary (192 wide) to doorway marrow_stair/marrow (320 wide) | crowds | in front of the doorway marrow_stair/marrow (320 wide) | 5708, 904 | fine |
| d14 | fire_marrow2 | horn_fire_bowl | 6700, 1056, -2048 | marrow | 169x117 | 467 | 145/166 |  | fine | closes a gap for a 64x248 monster body; a way round is close by |  |  |
| d14 | fire_ore | horn_fire_bowl | -3360, -4600, 0 | ore_store | 169x117 | 342 | 15/191 |  | fine | clear |  |  |
| d14 | fire_r2_1 | horn_fire_bowl | -2128, -4704, 0 | dig_camp | 169x117 | 1283 | 563/598 |  | fine | clear |  |  |
| d14 | fire_r2_2 | horn_fire_bowl | 1700, -1952, -384 | bore | 169x117 | 1229 | 368/740 |  | crowds | in front of the doorway seam/bore (320 wide) | 1788, -1984 | fine |
| d14 | fire_r2_3 | horn_fire_bowl | 2406, -2700, -384 | bore | 169x117 | 1191 | 332/684 |  | crowds | in front of the doorway drift_e/bore (320 wide) | 2398, -2604 | fine |
| d14 | fire_r2_4 | horn_fire_bowl | -2128, -3400, 0 | barracks | 169x117 | 753 | 30/607 |  | fine | clear |  |  |
| d14 | fire_shaft | horn_fire_bowl | -800, -6150, 0 | shaft_foot | 169x117 | 430 | 61/227 |  | crowds | in front of the doorway breach/shaft_foot (256 wide) | -800, -6182 | fine |
| d14 | fire_shard_e | horn_fire_bowl | 900, -5300, 0 | shard | 169x117 | 533 | 157/255 |  | fine | clear |  |  |
| d14 | fire_shard_w | horn_fire_bowl | -900, -4500, 0 | shard | 169x117 | 565 | 168/238 |  | fine | clear |  |  |

## Rebuilt and checked

See `checks.md` beside this file.

