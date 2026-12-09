# Slice 0: two throwaway proof maps

Lane W of the Kore baseline, ruling K-27 (2026-12-04). Before slice 1, two small Map Studio maps run every proof
the baseline rests on. They are thrown away afterwards. Each fallback changes room geometry or tree counts, so
the proofs are settled before a real map is generated. Art lanes run beside this slice.

Order: the held hour (ENGINE_WORK.md W-1) lands first; a stand-in deck miniature is made with `mini_deck.py` from
any outdoor map's heights (Kreegfall's will do); then the two maps. Each proof is run in real time, and those
marked T also in turn-based mode (K-24). The proof field is a 180-cell map, the decks' size since K-33, and no deck
work of wave 1 starts before its P14 has passed.

## Map 1: `kr_p0.blv`, the proof house

An indoor map open to the sky, held at 00:00, Rime Alloy textures, six rooms in a row. About 16 M of floor.

| # | Room | Floor, ceiling | What is in it |
| --- | --- | --- | --- |
| 1 | Pad | 2,048 by 2,048, open sky | The arrival. A parapet 96 high on its east side; beyond it a floor flush with the parapet's top for 2,048 that then slopes away, and sky with `below_horizon: sky` (the Limb's construction since revision 4) |
| 2 | Glass court | round, 6,144 across, open sky | A glass disc 4,096 across (four translucent wedge platforms) over a sunk level 1,792 deep holding the stand-in miniature, self-lit. Falling snow |
| 3 | View gallery | 2,048 by 3,072, ceiling 1,280 | A glass wall 2,560 by 1,088 (sill 64, below the eye, as D01's since revision 4) onto a view room 8,192 square with the miniature; a translucent balcony 1,024 square standing out over the view |
| 4 | Drop room | 1,792 by 2,304, ceiling 768 (D01's Decon vestibule) | Two ceiling slabs 1,024 by 768 under recesses 448 high, each with a fault tag and 150 hit points. Slab A: three hidden monsters stand on it. Slab B: empty; three hidden monsters stand in a corner. A floor plate under each |
| 5 | Pool room | 2,304 by 2,048, ceiling 1,024 (D04's Lily tank) | A pool 1,536 square and 512 deep, rim 48 over the water, one ramp. One swimmer bound to it. A chest on the bed |
| 6 | Shaft | eight-sided, 1,536 across, 3,584 high | A lift 1,024 across that travels 3,072 at speed 256 |

| Proof | Room | It passes when | If it fails |
| --- | --- | --- | --- |
| P1 Glass over the miniature | 2 | The party walks the glass; the model shows through it from anywhere on it, and from the rim its glow lights the glass and the well's far wall; the glass draws over the model without flicker; the model is lit at night; the party stands on the glass and never on the model | The well's floor is painted as a simple valley with glowing textures under the same glass (changes the Skylight court's well and drops the model there) |
| P2 A glass wall onto a view room | 3 | The view room and its model draw through the pane from the whole gallery, and from the gallery's middle the model's ground, not only sky, is seen through it; the pane stops the party and its arrows | D01's Window gallery takes a painted panel; D06, D13 and D14 keep sky only |
| P3 A glass deck over a view | 3 | The balcony is walked on with the view under it | D13's gantries get solid floors with glass only in their parapets |
| P4 The slab drop, first form (T) | 4, slab A | Before: the monsters are neither seen nor hit, and the tag reads from the door. On the plate: the slab breaks, they fall, land upright within a second and fight. An arrow at the slab does the same from range. In turn-based mode the break happens on the party's step and the monsters act in their turns | Try the second form |
| P5 The slab drop, second form (T) | 4, slab B | With W-12 in: the slab breaks and the corner's group appears under it in the same instant and falls the same way. Nobody sees them move | The drop rooms take their last resort (`breakables.yml` `last_resort`): 11 rooms change geometry |
| P6 A swimming monster (T) | 5 | It stays in its water, hunts a swimming party and can be fought with blows and spells; bows do not fire under water; breath counts 15 s and returns in air; the chest opens on the bed; the party leaves over the rim. In turn-based mode breath is counted in a way the player can read | Koi become shore ambushers in shallow water, and D09's pools lose their swimmers (lane C); the pools stay |
| P7 The held hour, indoors | 1, 2 | The clock passes midnight and noon and the sky stays night; Sunray is refused; a QBit releases it | No fallback: K-2 needs it |
| P8 A lift of 3,072 | 6 | It carries the party the whole way without a hitch in light or collision | Two lifts of 1,536 with a landing between (D01's and D13's shafts gain a landing) |

## Map 2: `kr_p1.odm`, the proof field

An outdoor map on the 180-cell grid (`terrain: {side: 180}`, K-33: the size of both decks, never built before),
flat at 1,024 except where said, held at 08:30, baked with the lamp due east at 40 degrees, `view_distance` 2.4. Its
`map_navigation` row stops the party at 34,048 either way, as a deck's. Six modules of hull wall (4,096 tall) on its
west edge with a terrace shelf at 2,816, and the built sky: the painted seam layer and the rib ring. Outside the
patches the walkable square carries flower meadow by its rules, as a deck's open ground would, so the plant count is
a whole deck's.

| Patch | Cells | What is planted | Station (where the frame is measured) |
| --- | --- | --- | --- |
| A Lawn | 20 by 20 | Flower meadow and clover from Kore's plant atlas; 40 broadleaf trees | A: in the middle, looking east |
| B Russetwood block | 22 by 22 | 150 russet maples, one to 3.3 cells, with one ride 3 cells wide; leaf fall | B: on the ride, looking along it |
| C Grain | 20 by 10 | Grain 128 tall by the per-cell mask, with a swath 4 cells wide | C: in the swath, looking along it |
| D Parterre quarter | 9 by 9 | A quarter of the maze: 40 hedge walls 512 long, 384 tall; 10 cypresses | D: inside the second ring |
| E Terrace | on the wall | Nothing | E: on the terrace, looking east over A to D: the widest view |

| Proof | Where | It passes when | If it fails |
| --- | --- | --- | --- |
| P9 Frame rate, four patches | stations A to E | Vegetation costs no more than 1.2 ms of GPU a frame at 1600 by 900 on the test card at every station (the method is `tools/PERF_PROFILING.md`) | In this order: the Russetwood thins to one tree in 4.5 cells (1,170 trees become 935); grain's far distance halves; hedge panels lengthen to 1,024 (half the count); `view_distance` falls to 1.8 |
| P10 The held hour, outdoors | the whole map | The clock passes midnight and the sky, the baked sun's weight and the weather's day stay at 08:30; Sunray can be cast at clock night; the QBit releases it and night falls with the baked sun fading | No fallback: K-2 needs it |
| P11 The built sky | station E | The seam layer stands still, the rib ring meets the wall's top in the same colour at 2.4, the lamp sits where the bake's shadows say | A small shader overlay for the seams (S) |
| P12 A hanging fixture | patch A, on a bough | Lane C's Hung Hive row hangs 512 over the ground and stays there; a sword cannot reach it and an arrow can; its tag reads from the ground; its kill hook fires once | Hives and pods stand on posts 512 tall instead of hanging |
| P13 An unseen-box row | patch D, in a hedge panel | Lane C's row with no model of its own, standing inside a structure, takes the blows and arrows aimed at the structure, shows a title and hit points, and its kill hook hides the panel. This is the stand-in used until W-9 lands | Structures wait for W-9: no stand-ins, and slice 1's west third of Firstleaf has no breakable panes until then |
| P14 A 180-cell deck (K-33) | the whole map | Map Studio validates and builds the 180-side project, and its `build.json` side and bounds are read (Studio derives 32,544 for side 180; the map's row says 34,048); the outdoor bake finishes, its time and memory written beside a 160 map's; the map loads windowed with no warning; a walk east from the terrace is stopped at cell 156.5, where the row puts the bound (on a deck the hull wall at 152.5 stops it first); the minimap and the automap show the whole square, sites in the right place and at the right scale; the placed plant cards are counted against the 115,000 ceiling (New Sorpigal's, on a 128 map) with their memory and GPU time at station A; the frame at stations A and E is within P9's budget | The decks go back to 160 (a decider's question): every deck cell and position of the baseline by the inverse scale, 52.5 / 62.5 about the middle, and the counts of `CHANGES.md` revision 3 restored. A plant count over the ceiling alone thins the meadow's rules instead |

## What slice 0 does not prove

Outdoor destructibles themselves (W-9 runs beside slice 1), water tied to a mover (W-7, before slice 3), and the
Hatch Warden in turn-based mode (slice 1, K-24).
