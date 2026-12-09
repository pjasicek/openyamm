# Lane W: review of lanes S and C, second pass (2026-12-04)

Read: `SECOND_PASS.md`; `systems/REVIEW.md`, then `systems/cradles.md` section 9, `systems/directives.yml` (beacons,
triggers, the Lantern's lines about places), `systems/progression.md` sections 4 and 8; `combat/REVIEW.md` (section 3
is written for this lane), then `combat/BODIES.md`, `combat/bosses.md` (every "Needs from lane W"),
`combat/abilities.md` section 7 and `combat/placement.yml` (every outdoor group's cell, every room name).

Lane W went last. Everything below is done in this lane's files and the three generated documents are rebuilt
(`tools/build_docs.py`, which now also refuses a halt without exactly one Cradle, a type bed more than three cells
from its halt, and an opening a dungeon's largest roamer cannot pass). Nothing was built or run.

## 1. Contradictions found, and what was done

| # | Between | The contradiction | Owner | Done in this lane |
| --- | --- | --- | --- | --- |
| 1 | W and S | 21 Cradle sites (W) against 14 Cradles, one a halt (S, ruling 1) | Ruling 1 | Sites c8, c9 (Firstleaf) and c8 to c12 (Lastleaf) removed. The fourteen left carry lane S's bed numbers 1 to 14. The build checks one Cradle within three cells of every halt |
| 2 | W and S | No type beds, beacon lamps, seed canister or death points in lane W's maps | S asks, W owns sites | Five type beds, the Terrace's seed canister, the gate ring and two beacon lamps as things to click, three arrival points and two death points with heights (section 3) |
| 3 | W and S | "A halt wakes when the party first walks up to it" (W) against "lit", with QBits (S) | S owns the words | "Lit", within 768 of the platform, QBit 121130 + bed number |
| 4 | W and S | The ship's voice at D01's door against the Lantern's six seconds at every arrival | S | The voice first speaks in D01's second room. No dungeon has an arrival text of its own |
| 5 | W and C | The Thawed's ground: a canyon 768 wide | Ruling 4 | A pocket 3,072 across at the canyon's end, a meltwater pool, three ice floes, the six icicles 640 over it |
| 6 | W and C | Eight carpet patches as destructibles (W) against monster rows on spots (C) | C owns monsters; the engine does not decide it against C | **Settled for lane C.** Eight marked spots and a mound for Old Mould. A broken destructible is not known to come back, and it takes every kind of damage alike, so it cannot do what the fight needs |
| 7 | W and C | Mirror mounts as turning movers (W) against Lamp Mirror rows on the mounts (C) | C | Fixed plinths with hand wheels as click events. Three stops marked on the rail beam |
| 8 | W and C | Boss rooms without index lamps, starter coils, brake levers, hulks | Ruling 4 | All placed (section 4). Hit points on every boss breakable are lane C's asks |
| 9 | W and C | Lane W's door sizes assumed a Tiller and the Sire "huge" by height | Ruling 3; C owns bodies | Classes are by radius. Each dungeon carries lane C's largest roamer; every opening is checked against it (section 2) |
| 10 | W and C | Zone names: "First Tree hill"; nothing between the Nursery and the orchards; the rim inside the Skylight's zone | W owns names; taken from C where free | "The First Tree"; new zones "North meads and the aqueduct" and "Service track and the Skylight rim". The first look down is at (80, 96), lane C's cell |
| 11 | W and C | Koi "leashed to their water" with no pool sizes; hydras at a pool in the Russetwood that was not there; koi on D09's stair, which had no water | W owns space | A radius for every pool; a pond at (110, 108); a sluice channel with two pools beside D09's stair |
| 12 | W and C | The props entry counted 36; lane C places 58 fixture rows | Ruling 5 | 58: the 36 and the 22 hung things outdoors. Counts are unchanged (section 5) |
| 13 | W and C | What hazards do to monsters; whether the Mister slows | Ruling 6 | Lane C's answers written into `environment.yml`. W-5 withdrawn. W-6 now also starts and stops a spin (the drum's start, the Miller's brake levers) |
| 14 | W, S and C | QBits | S | Lane S's numbers in `outdoor.yml` (`qbits`, and on each leak, post and bank), `environment.yml` and W-1's example |
| 15 | All | The ending | Ruling 9 | Section 6 |

## 2. Doors against bodies

Lane C's `BODIES.md` tests each room's largest roamer against that room's **widest** opening and finds all 71 rooms
pass. This lane's test is harder: each dungeon's largest roamer, with the dungeon's tallest body, against **every**
opening a monster can use in that dungeon. It also passes, and is now part of the build.

| Dungeon | Largest roamer (lane C) | Needs | Narrowest and lowest opening | To spare |
| --- | --- | --- | --- | --- |
| D01 | Glass Widow 80 x 126 | 224 x 336 | 512, 448 | 288, 112 |
| D02 | Rime Colossus 91 x 286 | 246 x 336 | 384, 384 | 138, 48 |
| D03 | Rime Colossus 91 x 286 | 246 x 336 | 512, 448 | 266, 112 |
| D04 | Ghost Mantis 72 x 240 | 208 x 256 | 512, 448 | 304, 192 |
| D05 | Sower 70 x 170 | 204 x 336 | 512, 448 | 308, 112 |
| D06 | Royal Pheasant Griffin 90 x 213 | 244 x 362 | 512, 448 | 268, 86 |
| D07 | Hunting Griffin 80 x 190 | 224 x 206 | 640, 448 | 416, 242 |
| D08 | Sporemother 88 x 238 | 240 x 362 | 512, 448 | 272, 86 |
| D09 | Pavonine Hydra 180 x 396 | 424 x 412 | 768, 640 | 344, 228 |
| D10 | Great Cull 168 x 360 | 400 x 376 | 512, 448 | 112, 72 |
| D11 | Iron Bull 134 x 291 | 332 x 336 | 512, 448 | 180, 112 |
| D12 | Tiller 150 x 220 | 364 x 362 | 512, 448 | 148, 86 |
| D13 | Solar Array 115 x 345 | 294 x 362 | 512, 448 | 218, 86 |
| D14 | Deep Tiller 168 x 246 | 400 x 362 | 768, 640 | 368, 278 |

Three openings were widened so that nothing passes with less than 48 to spare: D09's Drowned seedbank door (the
widest roamer indoors lives behind it) and D10's first door to 768 by 640, D06's Root gallery door to 512 by 448.
All twenty bosses are confined to their rooms (lane C), so no door is sized for a boss. Old Share (380 x 520) and
the Sire use no door.

## 3. What lane S asked for

| Ask | Done |
| --- | --- |
| W-a | Fourteen Cradles; `outdoor.md` and `environment.md` say fourteen |
| W-b | Type beds: Glasshouse (46, 42), Apiary (106, 43), Lakeside (113, 98); Terraces (49, 56), Russetwood (71, 108). Each within three cells of its halt and at least five cells from every group lane C places |
| W-c | The seed canister at (34, 76), beside Cradle 1: a plain chest |
| W-d | Beacon lamps at (29, 71) beside the lift door and (30, 83) beside Lastleaf's Lock halt; the gate ring on the Dock's pad |
| W-e | A handcar at each halt; the halt is lit within 768 of its platform's middle |
| W-f | Death points: the Dock's pad, position (0, -24,576, 1,696), facing north; the Arrival Terrace, (-25,600, 4,608, 2,816), facing east. Lastleaf's beacon arrives at (-25,088, -1,024, 1,024) |
| W-g, W-h | `until_qbit` 121060; leaks 121401 to 121408; posts 121411 to 121416; the honey taps' day marks on player bits 13091 to 13095 |
| W-i | Nothing placed for food. Windfall is a heal |
| W-j | No dungeon has an arrival text; D01's voice moved one room in |

## 4. What lane C's fights asked for

| Fight | Asked | Done |
| --- | --- | --- |
| Hatch Warden | Two clear floor spots under the rail's ends, 1,536 or more apart | The rail's ends are 2,560 apart; tanks stand off its line |
| Archivist | Four drawer banks with an index lamp each (400) | In the stack's long walls |
| Winter Warden, Pale Lady, Comb Queen, Spring Warden, Husbandman | Hit points: couplings 600, orchid banks 400 with a sway clip, wall cells 500, anchors 500, bloom nodes 900 | Written into each room |
| The Thawed | A pocket at least 2,560 across, a shallow pool, three shelves to stand on, the icicles over it | 3,072 across. The things to stand on are called ice floes here, since "Ice Shelf" is the leaks' row |
| White Hart | 4,096 x 4,096 flat on the herd road, no tree within 1,024 of it | An 8 by 8 cell square round (74, 92); the herd road is lane C's path |
| Miller | Two brake levers (a wish) | In the north-east and south-west bays; needs W-6's stop and start |
| Seven-Crowned | Each brazier a click event | Done |
| Old Mould | Marked spots, not destructibles; a mound for a body 300 x 620 | Done (contradiction 6). The ceiling is 2,304 |
| First Bull | Pillars the script breaks | `trigger_only`: the party cannot break them by accident |
| Harvest Warden | A starter coil in each of the six bays (300) | Done |
| Old Share | A clear floor 5,120 x 4,096; eight solid hulks 512 x 768 | Round (124, 112); hulks 448 tall in the bays; six parked Tillers in the north row |
| The Sire | Edge trees 256 thick, at most 1,024 apart | 24 trunks about 800 apart round the hollow |
| Lamplighter | Three stops on the beam; hand wheels as click events | Done |

## 5. Lane C's fixture rows against this lane's counts

| Row | Lane C places | Lane W's count | Agrees |
| --- | --- | --- | --- |
| Ice Shelf 1 to 8 | 8 | 8 leaks, one shelf each | yes |
| Sensor Post 1 to 6 | 6 | 6 lanes (p1 to p6), two Tillers a lane | yes |
| Hung Hive | 8 | 8 in the Blossom Orchards (4 more in D05 are destructibles) | yes |
| Icicle | 6 | 6 over the Thawed's pocket (6 in D01 and 6 in D03 are destructibles) | yes |
| Hung Seed Pod | 8 | 8 over the Russetwood's rides | yes |
| Decanting Bank | 10 and 12 | b1 to b10 and b1 to b12, with lane S's QBits | yes |
| Canisters in the Drift | 6 stock, 8 loot | 14 | yes |

## 6. The ending (ruling 9)

Every file of this lane now says the same thing: the Lantern cannot move the lamp, so it turns it down. The lamp
stays in its dock over the Season Lock wall, dims at dusk and brightens at dawn, and at night the panels clear to
stars. It does not cross the sky. `ENGINE_WORK.md` W-2 (the decision), `outdoor.yml` (`after_ending` on both
decks), `outdoor.md` ("Held time and light"), `dungeons.yml` (D14's helm), `CHANGES.md` row 12 and P-table. The
ending's script moves the clock to the next 21:30 so the first thing seen is night.

## 7. Fixes made to this lane's files

| File | Fix |
| --- | --- |
| `outdoor.yml` | 14 Cradles with bed numbers; five type beds; seed canister; beacons, arrival and death points; `qbits`; three zones renamed or added; the Thawed's pocket and pool; the herd road and the Hart's ground; Old Share's floor and hulks; the Sire's trunks; pool radii; the wood pond; heights of the hung things; the ending's words |
| `dungeons.yml` | A `roamer` for every dungeon from lane C's bodies and the class rule by radius; three doors widened; every fight's fittings and hit points; D10's spots and mound; D13's plinths and stops; D09's sluice channel; D01's voice |
| `environment.yml` | Lane C's share of every hazard; the flare as D13's only flare, ended by QBit 121061; brake levers and braziers; 38 boss breakables with hit points; carpet spots, hulks and beacons as their own rows; 58 fixture rows; 19 beds; lane S's QBits and player bits |
| `ENGINE_WORK.md` | W-1's example with 121060; W-2 in ruling 9's words; W-5 withdrawn; W-6 with stop and start |
| `CHANGES.md` | Rows 5, 7 and 12 brought up to date; the second-pass table P-1 to P-14 |
| `tools/build_docs.py`, `tools/heads/` | The new checks and tables; the bodies paragraph |
| `outdoor.md`, `dungeons.md`, `environment.md` | Rebuilt |

## 8. Still different across the lanes after this pass

For the orchestrator. Each is small; none blocks slice 1.

1. **The Lock's hatch and the great dish (lane S).** `systems/directives.yml` says "the hatch under the dish is the
   Lock" (three lines). In this lane and in lane C's placement the dish stands at (40, 90) and the hatch at
   (35, 70), twenty cells north of it. Either lane S says "north of the dish", or the dish moves to the hatch and
   lane C moves its two Glass Widows with it.
2. **Two crews close to a Cradle (lane C).** Lane C keeps groups three cells from a halt, but the Cradle stands two
   cells beyond the halt: `fl.part.crew` at (60, 108) is 2.2 cells from Cradle 7, and `fl.orch.smokers` at
   (106, 48) is 3.6 from Cradle 4. Moving each group three cells further is one line each. This lane kept the
   Cradle cells, because lane S's table and mock-up copy them.
3. **A name in lane C's `placement.yml`.** Its area "Season Lock gate" is this lane's zone "Lock Forecourt", which
   lane C's own `placement.md` already uses.
4. **"No rim" (lane S).** `directives.yml`'s note and `systems/REVIEW.md` row 11 say the Skylight has no rim. It has
   a rim walk 1,280 wide, flush with the glass, and no parapet. The trigger (stepping onto the glass) is right.
5. **"Ice shelves" in the Thawed's pool (lane C's `bosses.md`).** They are ice floes here, to keep the name for the
   leaks' row.
6. **The handcar's fade (lane S).** `progression.md` 4.2 has a fade either side of a ride. The engine's move inside
   a map has none (`game/app/GameApplication.cpp:18064`); a cinematic's fade can wrap it, or the line is dropped.
7. **`BODIES.md` is one door behind.** It lists D09's seedbank door as 512 x 448; it is now 768 x 640. Its result
   does not change.
8. **Untested, not disputed.** Hanging fixture rows (lane C's item 3) and the three proofs of W-3 are slice 1's.

## Revision 2 (2026-12-04): what changed here and what lanes C and S must now do

Lane W went first. The rulings are K-11 to K-14; the changes are `CHANGES.md` R-1 to R-14. New files:
`breakables.yml` and `breakables.md`. `outdoor.yml` now holds two maps; the Rind is R00 in `dungeons.yml`.

### Corrections to this lane's earlier statements

| Earlier | Now |
| --- | --- |
| "Outdoor destructibles run no event and Studio cannot place them" (first pass) | True of what can be authored today, and incomplete: the engine has them, dormant, on a scene profile no map uses. Full statement and both working routes in `breakables.md`; the fix is W-9 |
| "Nobody swims" (first pass) | Withdrawn. Three places to dive |
| "View rooms 8,000 to 16,000 across: to prove" (first pass) | Proven in size by Studio's Xeen maps |
| Second pass, open item 1 (the hatch and the dish) | Closed: the hatch is under the dish |

### For lane C (next)

1. **The Rind is `kr_rind.blv`.** Eleven rooms (`dungeons.md`, R00). Re-place what the outdoor Rind held into its
   courts: the Antenna Field and the Drift are 8,960 by 8,192, the Rimeworks' foot 9,216 by 4,608. Quiet: the
   Dock, the heated track's end at the rim, the glass. It is an indoor map: monsters notice by sight
   through openings, and the map is in `openAirMaps`, so spells follow the outdoor rules there.
2. **Rows to drop.** Ice Shelf 1 to 8 and the outdoor Icicle: both are indoor destructibles now. Fixture rows
   placed fall from 58 to 44.
3. **Rows to add, unless W-9 is done first.** Ten kinds, 43 placed, each harmless and stationary with a kill hook
   (`breakables.md`, "Built as"): thin hedge panel 12 (120 hit points), cracked pier 1 (400), ice block 1 (150),
   wax cap 6 (80) on Firstleaf; cracked silo wall 2 (400), fence panel 8 (200), crust plate 6 (100), hollow log 2
   (300), fuel cell 4 (150; its blast is yours), side hatch 1 (300) on Lastleaf. The 18 glasshouse panes need no
   row.
4. **Ambush spaces: 41**, in `breakables.yml` with what each holds. Who waits is yours. In a Studio map the
   occupants are `hidden: true` in a `group` and appear with `show_actors`; there is no dormant key (W-10).
   Occupants that should be seen waiting stand behind bars. Slab recesses are 448 high, or 640 where Arborists
   fit. A floor hatch releases flyers unless its pit has sloped sides (D10-1, L-2 do). Ask for one more where a
   map needs it.
5. **Water.** Swimmers are bound to their pool; bows do not fire under water; missiles pass the surface. The
   Thawed's pool is 2,560 across and 768 deep. The Seven-Crowned has a well 2,048 across and 768 deep inside a
   shelf 1,024 wide under 64 of water. D09's first three cisterns are 448 to 640 deep until drained; koi can be
   anywhere in them. Rules for a swimming party are yours.
6. **Breakables your fights can use:** D01's scan emitters, D03's valve covers, D04's spray valve, D11's stall
   gates, the Tiller Yard's fuel cells, and every vault wall with hit points.
7. **Unchanged:** door sizes and the body check, the decks' zones, halts and Cradles, the Regard, the hazards'
   numbers.

### For lane S (after lane C)

1. The arrival is an indoor map. The Web beacon and the death point are on the Dock's pad at
   (0, -13,312, -352) on `kr_rind.blv`, facing north. From the gate to the glass is 11 s at a run.
2. "The hatch under the dish" is now true. Look Down still completes on stepping onto the glass. Eight leaks, with
   the same QBits; Seal the Hull stands.
3. What a first-time player must learn, and where it is first met: breaking (the ice shelf beside the first leak,
   in plain view of the track); the tell of each ambush kind (`breakables.yml` `tells`; the first is D01's lit
   ceiling drawers); swimming (D09's First cistern, on the surface, no breath spent); diving and breath (the
   Thawed's pool after the fight, or the Lily tank: three seconds down).
4. The star chart, the first hour and every line that named the Rind as a place walked for minutes: it is a
   place of eleven rooms now.

### Added after lanes C and S

- The Drift's two ice-cased canisters are loot canisters 6 and 7, counted from the west (lane C's choice; it fits the
  layout). Canister 6 holds the Clover seed and 7 loot only, so exactly one of the pair holds a seed (lane S);
  seeds stay in 2, 4, 6 and 8. Written into `breakables.yml`, `dungeons.yml` (R00, the Drift) and `environment.yml`.

### Still open after this lane's revision

- W-9 (outdoor destructibles) is a choice for the orchestrator: several days of engine and Studio work, or 43
  more fixture rows.
- W-7 (water tied to a mover) decides whether D09's water moves.
- The ceiling drop is built from two proven pieces that nobody has combined: slice 1 proves it in D01.

## Rulings K-15 to K-30 (2026-12-04): what changed here and what lanes C and S must now do

Lane W went first. The changes are `CHANGES.md` "Rulings K-15 to K-30". New file: `SLICE_0.md`.

### Two new names (K-26)

| Old | New |
| --- | --- |
| The Docking Cradle | **The Dock** (room 1 of `kr_rind.blv`; the Web beacon reads "The Dock, the Rind") |
| The Cradle of the Lamp | **The Lamp Room** (room 1 of `kr_d14.blv`) |

### For lane C (next)

1. **Names.** The Dock and the Lamp Room, everywhere.
2. **Rows (K-15).** Four kinds stay rows: Hung Hive (8), Hung Seed Pod (8), Sensor Post (6), Decanting Bank (22):
   44 placed. The eleven structure kinds (61 placed, `breakables.yml` `built: structure`) are outdoor destructibles
   once W-9 lands: any row standing in for one is marked as retiring and never ships.
3. **The fault tag (K-25).** Every row that stays carries it (hung under hives and pods, tied to posts and banks).
   Nothing untagged breaks, and nothing tagged is unbreakable: the Rind's six ice blisters have 100 hit points
   (one Rime Walker each: breaking one from range wakes one), and the Byre's four pillars have 600, so the party
   can break one as well as the Bull's charge.
4. **Drops (K-19).** Eleven drop ambushes, each slab 150 hit points and tagged. First form: your hidden group
   stands on the slab. Second form: the same group stands hidden elsewhere in the room and is moved under the
   breaking slab (W-12). Each has a `last_resort` kind if both fail. Floor plates have 100 hit points.
5. **The Rind (K-16).** The party arrives facing east over the Limb. The heated track is 2,048 further east
   (x 1,024 to 3,072) with the Limb on its east side. The Dock and the track stay quiet.
6. **Slice 0 (K-27).** `SLICE_0.md` asks for three of your rows as stand-ins: a swimmer (P6), a Hung Hive (P12)
   and an unseen-box row (P13), and three hidden walkers for each slab (P4, P5), also in turn-based mode.
7. **`dormant` is in (W-10)**: occupants of cells and stalls may stand in view and wake on the event.

### For lane S

1. The two names, in every line and on the star chart's beacon.
2. The arrival faces east; its position is unchanged, (0, -13,312, -352) on `kr_rind.blv`. "A moon first, then
   a ship": the first sight is the Limb, the second the glass.
3. The Lantern's breaking rule is the fault tag: an enamel plate with a broken ring and a blinking cyan lamp.
4. Lastleaf's death point is at the Lock halt, (-25,088, -1,024, 1,024), for Lastleaf and D08 to D14;
   Firstleaf's Arrival Terrace serves Firstleaf and D04 to D07; the Dock serves the Rind and D01 to D03.
5. The build order gains slice 0 and the W-9 lane (`SLICE_0.md`, `ENGINE_WORK.md`).

### Added after lane S's final review

- **K-30.** The Regard, the halts' lighting, the outdoor canisters and the decks' eight ambushes ask where the party
  is only through lane C's `Kore.partyNear(point, radius)`; `environment.yml` (`party_near`) and `breakables.yml`
  (`deck_triggers`) say so wherever a deck hazard or ambush is built.
- **Ice blisters.** Lane C found that a Rime Walker in a blister's pit could not climb out. The six blisters are now
  domes of clear ice on the floor (768 across, 320 high, 100 hit points, tagged) with no pit: a freed walker walks
  out. Changed in `dungeons.yml` (R00, the Antenna Field) and `breakables.yml` (the breakable and ambush R-2).

### Still open

Nothing disagrees that this lane knows of. Thirteen proofs wait for slice 0.

