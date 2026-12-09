# Lane W: changes to the concept

Kore baseline, 2026-12-04. Every place where this lane's files differ from `kore_data.py`, with the reason. The
concept file itself is not edited; the orchestrator merges.

## Blocked decisions

None. K-2 (held time) needs the small engine change W-1 and is then buildable. K-7 (no Fly) is what makes the
decks' edges hold. K-5's two optional dungeons stand on the maps as sealed landmarks (the Aviary's dome, the Byre's
mound). K-6's drawers are one click. K-9 is met with measured margins.

## The flags the deciders gave lane W

| Flag | Resolution | Where |
| --- | --- | --- |
| No held clock exists | A `hold_time` on the map's entry in `weather.yml`, read by one accessor on the world runtime, released by the entry's `then` stage. Size S | ENGINE_WORK.md W-1 |
| One `.lighting` per map, so the returned day runs over the stalled lamp's shadows | Kept, on purpose. One bake with the lamp in its dock; after the ending the baked sun fades at dusk and returns at dawn as on every MM6 to MM8 map, and the sky keeps the lamp pinned, so light and shadow agree. The lamp no longer crosses the sky | ENGINE_WORK.md W-2 |
| Five set pieces look down on a deck | One deck miniature per deck, made by a script from the deck's own heights, used in all five. Three proofs in slice 1, a fallback for each | ENGINE_WORK.md W-3; outdoor.md "The look down" |
| Meshy makes no trees or hedges; the West Lawns are not the worst case | Trees from the Blender scripts that made MM6 to MM8's; hedges as textured walls; grain as plant cards. Budget set from Murmurwoods. Slice 1 measures a Russetwood block, a grain patch and a quarter of the Parterre as well as the lawns | outdoor.md "Vegetation", "Performance budget" |
| Many room lists read as corridors | Seven rooms renamed and resized as halls. One corridor is left on all of Kore. Every dungeon names two to six big rooms | dungeons.md |
| Sunray's daylight check reads the clock | `currentHour()` returns the shown hour; all five of its callers are rules about the sky. Sunray works on both decks before the ending and never on the Rind | ENGINE_WORK.md W-1 |

## Changes to the outdoor maps

| # | Concept | Baseline | Reason |
| --- | --- | --- | --- |
| 1 | "A kilometre of glass"; a tree "three hundred metres tall"; the lift goes "through a kilometre of hull" | The Skylight is 17,408 units across; the First Tree's crown tops out 6,400 over its hill; the lift travels 3,072 | One unit is about a centimetre. A kilometre is 100,000 units on a grid 81,920 wide, and heights end at 8,160. Lines that give these figures aloud are lane S's to reword |
| 2 | The Skylight has "a walkable rim" | The party walks on the glass itself | A parapet tall enough to stop the party (over 218: step and jump) would hide the view from an eye at 176. Looking straight down is also where a miniature looks best |
| 3 | The Rind's edges: "the Limb on every side" | Ice ridges, the Rimeworks' fins and the dock's gantry close it; the hull falls away behind them into `terrain.void` | The engine stops the party at a line in the open otherwise. The Limb is still seen, from the Skylight's rim |
| 4 | Decks have "hull walls on every side" | Walls 4,096 tall four cells inside the engine's stop, raised land behind them, painted ribs above; the Season Lock wall 3,072 | Sizes and the three layers that make the closure hold; the Lock wall is lower so its shadow is 7 and 10 cells, not 14 |
| 5 | Six halts a deck; a deck's monorail runs when all its banks are shut | Seven halts a deck (added: Parterre halt, Yard halt). A halt is lit when the party first comes within 768 of it | K-7. With six, the Fall, the Parterre and Old Share were 40 to 52 cells from a halt; the rule is now 30 |
| 6 | The monorail "crosses the valley as roads" | A rail on pylons from decoration models; nobody walks on it; the handcar moves the party at once | Walking under raised structures is unproven, and the outdoor light bake refuses moving parts |
| 7 | 21 Cradles scattered, up to 40 cells from a halt | Fourteen: one beside every halt, and a type bed at five halts (second pass, ruling 1; the first pass listed 21 sites) | K-7 and lane S: one rule for the player, a bed at every halt |
| 8 | "Clear shallow water", "see-through water: the Sluice, the Lilymere" | Outdoor water is the engine's opaque water with waves and reflections, shallow everywhere | See-through water is for indoor faces only. Shallow means no drowning anywhere outdoors |
| 9 | Honey is "a world liquid that slows" | It slows in the Apiary only | `wade_speed` is read for indoor faces only |
| 10 | Petal, leaf and pollen fall need "new sheets and one shader variant" | Three flake looks, data only: discs in pink, amber and white | Flakes are discs without a texture; at flake size they read. A textured flake stays an optional S |
| 11 | After the ending: "taller grass", "snow settles on the stubble" | Sky and weather change; the ground does not. Snow falls and does not settle | No QBit key on terrain materials or plant layers; the weather plan lists snow cover as a later idea |
| 12 | The ending: "shadows move across Firstleaf"; "the lamp runs its rail again" | The Lantern cannot move the lamp, so it turns it down: the lamp dims in its dock at dusk and brightens at dawn, and the panels clear to stars. It does not cross the sky | One bake per map has one sun direction (W-2; second-pass ruling 9). The script moves the clock to the next 21:30 so the first sight is night |
| 13 | The lamp's rail drawn with the orbit ring | Painted into the sky's seam layer | The orbit ring fades with the stars and is a ghost by day |
| 14 | Leaks are plugged "by breaking the ice shelf above" | The ice shelf is a stationary monster row three cells from the leak | Outdoor destructibles run no event and Studio cannot place them. The same holds for sensor posts and hung hives outdoors |
| 15 | The broken sky panel above the Fall | It is in the sky's painted layer; on the ground are the frost circle and a column of falling snow (a shell with a scrolling texture) | Weather is map-wide; a hole in a wall would show the border |
| 16 | Sunshowers | Kept only if a rain day can run beside the daily petal fall | To try in slice 1 (W-4) |
| 17 | Standing grain | 128 tall, under the party's eye at 176 | A wolf hides in it; the party still sees a Tiller coming |
| 18 | Zone outlines reach cells 27 and 133 | Clipped to the walls at 27.5 and 132.5; a Lock Forecourt zone added on Lastleaf | The walls stand there |
| 19 | The Drift's canisters, uncounted | Fourteen: eight with loot, six with stock | A number to place and balance against |

## Changes to the dungeons

| # | Concept | Baseline | Reason |
| --- | --- | --- | --- |
| 20 | Honey galleries, Chute maze, Warm tunnels, Spore galleries, Belt galleries, Fern tunnel, Entrance slit | Honey hall, Chute hall, two Warm cellars, Spore hall, Belt hall, Fern house, Entrance cleft | K-9 and the deciders' flag. Sizes in dungeons.md |
| 21 | D01: the lift "stops at a window over the valley" | The lift opens on a Window gallery with a glass wall onto the valley's miniature; the Terrace door is beside it | The real view is one door further, on the Arrival Terrace. If the view room fails its proof, the wall takes a painting |
| 22 | D06 Burl chambers | One Burl chamber, and a quiet room (the Knot) before the crown | Fewer, larger rooms |
| 23 | D07: five rooms in a row | One dome 5,120 across and 3,840 high with three decks inside it | The concept's own words: "one tall dome" |
| 24 | D08: the Dust loft also leads to the Mill room | It is a side branch with the Seed vault behind it | A straight plan; the choice to light the dust is free of the way on |
| 25 | D08: "a fire spell lights all of it" | Six spark lamps; breaking one with anything lights it | A script cannot tell what kind of damage a spell did |
| 26 | D08: "two great wheels turning through the arena" | One four-arm sweep turning round the middle | A mover turns in place; it cannot roll across a room |
| 27 | D09: Cistern hall, "three halls" | First, Second and Third cistern, named and sized; the first is waded, the other two are shut until drained | Nobody swims: no drowning rule to teach |
| 28 | D12 | An Engine room added beside the drum | A place for the start lever |
| 29 | D12 Driver's cab | Windows with sills above the eye, showing sky only | A sixth view of a deck is not needed |
| 30 | D13: the Panel store off the gantries | Off the Sky hatch | The gantries are decks in the open; a closed room cannot hang there |
| 31 | D14 | The Lamp gallery added: Kore's one corridor, 768 wide | The lamp's cradle and the calendar need a threshold between them |
| 32 | D06's petal storm as weather | Mist and scrolling shells | An indoor open sky's weather is rain or snow only |
| 33 | Wheels, the drum and the orrery "exist" as rotating movers | They need Studio to expose spinning (W-6); the drum's and the sweep's damage is map Lua | The engine spins; Studio writes only turns by degrees; movers deal no damage |
| 34 | D09's drains "exist" | A falling water level needs a Studio key (W-7); until then the water drops in one step | The engine has the tie; Studio does not write it |

## Changes to wells and interactables

| # | Concept | Baseline | Reason |
| --- | --- | --- | --- |
| 35 | Honey tap: "+30 Might and Endurance until rest, and slowed while it lasts" | +30 Might, +30 Endurance, -20 Speed until rest; once a day for each member | Scripts cannot slow the party. A daily mark per member is the deciders' "replace, not stack" |
| 36 | Sap tap: "spell points come back faster until rest" | Fills the party's spell points, once a day for each tap | No such buff exists |
| 37 | Dew basins "refill each morning that the lamp gives, which before the ending means once" | Refill at the calendar's midnight; the dry text gives the hours left | K-2: the clock runs and every wait states its time in words |
| 38 | The Regard "shares Hesper's storm strike circles" | The same Lua loop with its own numbers and a list of shade | Hesper's strikes are a script, not an engine feature; shade makes the fields playable |
| 39 | Things to shoot down, uncounted | 38: twelve hives, eighteen icicles, eight seed pods | Numbers to place |

## Second pass (2026-12-04): what changed to agree with lanes S and C

The reasons and what is still open are in [REVIEW.md](REVIEW.md).

| # | First pass | Second pass | Whose rule |
| --- | --- | --- | --- |
| P-1 | 21 Cradle sites, some at dungeon doors | 14 Cradles, one a halt, with lane S's bed numbers; five type beds; the Terrace's seed canister | Ruling 1; lane S |
| P-2 | No beacon lamps, no death points | The gate ring and two beacon lamps to click; three arrival points and two death points with heights | Lane S; ruling 11 |
| P-3 | Zones "First Tree hill"; no zone north of the Tree; the rim inside the Skylight's zone | "The First Tree"; "North meads and the aqueduct"; "Service track and the Skylight rim" | Lane C's area names, where they cost nothing |
| P-4 | The Thawed at the end of a canyon 768 wide | The canyon opens into a pocket 3,072 across with a meltwater pool, three ice floes and the six icicles over it | Ruling 4; lane C |
| P-5 | River Meads, the Tiller Yard and the Sire's hollow without fight ground | A flat square for the White Hart and the herd road; a clear floor 5,120 by 4,096 and eight hulks for Old Share; 24 thick trunks round the hollow | Ruling 4 |
| P-6 | Pools without sizes; no pond in the Russetwood; no water on D09's stair | Every koi pool has a radius; a pond at (110, 108); a sluice channel beside the stair | Lane C's leashes and groups |
| P-7 | Eight carpet patches as destructibles in D10 | Eight marked spots for lane C's Mould Carpet rows; a mound for Old Mould | Lane C owns monsters; a destructible is not known to come back |
| P-8 | Mirror mounts as turning movers in D13 | Fixed plinths with hand wheels (click events); the mirrors are lane C's rows. Three stops marked on the rail beam | Lane C |
| P-9 | Boss rooms without the fights' fittings | Index lamps (D02), starter coils (D12), brake levers (D08), braziers as click events (D09), hit points on every boss breakable | Ruling 4; lane C's asks |
| P-10 | Doors sized by assumed classes | Each dungeon carries lane C's largest roamer and the build checks every opening against it. D10's first door and D09's seedbank door widened to 768 by 640 | Ruling 3 |
| P-11 | The props entry counted 36 | 58 fixture rows placed: the 36 and the 22 hung things outdoors. Counts unchanged | Ruling 5 |
| P-12 | The monsters' share of hazards open; W-5 open | Lane C's numbers in environment.yml; W-5 withdrawn; W-6 also starts and stops a spin | Ruling 6 |
| P-13 | QBits unnamed | Lane S's numbers for the year, the Regard, halts, beacons, banks, leaks, lanes and the taps' player bits | Lane S |
| P-14 | D01's Outer hatch had the ship's voice at the door | The voice first speaks in the second room: the Lantern's line has the first six seconds | Lane S |

## Revision 2 (2026-12-04): rulings K-11 to K-14

The user asked for two outdoor maps, destructible geometry indoors and out, swimmable water, and surprise
encounters like MM9's Verhoffin Ruins. The reasons and the checked facts are in `breakables.md`, `dungeons.md`
("The arrival map") and `outdoor.md` ("How big a deck is").

| # | Before | Revision 2 | Reason |
| --- | --- | --- | --- |
| R-1 | The Rind is an outdoor map, `kr_rind.odm` | The Rind is the arrival map `kr_rind.blv` (R00 in `dungeons.yml`): an indoor map open to the sky, eleven rooms, 33,536 by 26,880. It is a map of its own, not part of the Lock | K-11. One map has one sky: the Rind's night and the Lock's view of a morning cannot share a map |
| R-2 | The Skylight 17,408 across on an outdoor map, under a translucent structure | 9,216 across in a court 13,312 across; eight translucent platforms over a sunk level with the miniature at 0.16 | Indoors the pieces are documented and the far clip is no issue: the look down is easier here (W-3) |
| R-3 | The Lock's hatch 20 cells north of the great dish | The hatch is under the great dish, at the west end of the Antenna Field | The arrival map is compact; lane S's lines already say so (the second pass's open item 1 is closed in lane S's favour) |
| R-4 | The Rind's edges: ice ridges and `terrain.void` | Walls of ice ridge and hull, sky over them, and one overlook where stars lie below the parapet | An indoor map has no void. The overlook keeps the Limb |
| R-5 | Ice shelves and the Spill's icicles as monster rows | Ordinary indoor destructibles (150 and 40 hit points) | They are indoors now |
| R-6 | Three outdoor maps; whether a deck could grow was not asked | Two, both on the 160-cell grid. A larger side is allowed up to 256 but has never been built; the decks stay at 160 | K-11. A 160 deck is already 1.56 times an MM6 to MM8 map, and with no Fly a larger one is only a longer walk |
| R-7 | "Outdoor destructibles run no event and cannot be placed": so outdoor breakables were three kinds of monster row | Corrected in full (`breakables.md`). The engine has them but no ordinary map can load them. Kore's decks get 43 new breakables in ten kinds, built today as fixture rows and missile faces, and as true destructibles once W-9 is done | K-12. The user is right that the code exists; the first pass was right that it cannot be authored today |
| R-8 | Indoor breakables only where a boss or a hazard needed one (about 100) | 234 indoors on fifteen maps: short cuts, secrets with a vault behind them, things that cancel an ambush, fight tools | K-12: breaking is a main verb |
| R-9 | "Nobody swims": D09's cisterns waded or shut, the Lily tank 96 deep | Withdrawn. The party swims and dives in three places: the Thawed's pool (768 deep), the Lily tank (512), and D09, which is now a diving dungeon with six pools, a culvert, an air pocket and a valve on a cistern's bed | K-13 |
| R-10 | The Lilymere and the Sluice shallow because drowning is harsh | Still shallow, for another reason: an outdoor map's water cannot be dived in | Checked: outdoor scenes take no water volumes |
| R-11 | No ambush spaces | 41 on seventeen maps: ceiling drops, wall bursts, cells, floor hatches, thaws, reveals and one rising water, each with a trigger and a tell. Twelve vaults (six hold an ambush, six are secrets) and five sets of cells are placed against the floor plans | K-14 |
| R-12 | D09's Root siphon a dry sloping room | It floods 448 in 12 s when the party is at its low point; air and both doors stay | K-14: Verhoffin's rising water. Needs W-7 |
| R-13 | D09's deep cistern under 64 of water | A shelf 1,024 wide under 64 of water round a well 2,048 across and 768 deep | K-13: the hydra has water to be in. Lane C's fight |
| R-14 | D06's Root cellar plain | A root nest behind a breakable lattice: a secret only, because it is the map's first room | The fairness rule |

Unchanged by revision 2: room sizes (K-9; no room was made smaller for a pocket), doors, halts, Cradles, the two
decks' zones and edges, the held hours, the ending.

## Rulings K-15 to K-30 (2026-12-04)

A second panel of deciders ruled on every open question. What changed in this lane's files:

| # | Ruling | Before | Now |
| --- | --- | --- | --- |
| N-1 | K-26 | The Docking Cradle (the arrival map's first room) | **The Dock** |
| N-2 | K-26 | The Cradle of the Lamp (D14's first room) | **The Lamp Room**. Only the planting bed is a Cradle |
| N-3 | K-16 | The Limb seen only from an optional overlook behind an ice sheet | On the main way: the Dock's east side and the whole east side of the heated track are open over a parapet onto the Limb (a new view room, 6,144 by 8,192). The track moved 2,048 east to run along the edge. The party arrives facing east. The overlook stays as an optional closer look |
| N-4 | K-15 | Deck breakables as fixture rows or missile faces, with W-9 as a choice | 61 structures (outdoor destructibles once W-9 is in, before slice 2) and 44 monster rows that stay rows (hives, pods, posts, banks). `breakables.yml` marks each. W-9 rewritten to the ruled scope: the indoor contract, trigger volumes with an event, the bake reading destructibles, thin panels without a baked shadow |
| N-5 | K-25 | Each kind of breakable had its own look; two were script-only | Every breakable carries the fault tag, placed by the generator from `breakables.yml`'s `tag`; the build refuses one without. Nothing unmarked breaks. The Rind's ice blisters (100) and the Byre's pillars (600) now have hit points; ambush slabs (150) and plates (100) too, so the party may spring them early |
| N-6 | K-19 | The ceiling drop had one form and "wall bursts" as its fallback | Two forms and a last resort for each of the eleven drops (`last_resort`). The second form needs W-12, a walker placed in the air |
| N-7 | K-20 | W-7 optional; W-10 a `dormant` key and a box trigger | W-7 in, before slice 3. W-10 is the `dormant` key only; the box trigger is out. A death point on Lastleaf at the Lock halt (lane S's S-10) |
| N-8 | K-27 | Proofs spread over slice 1 | `SLICE_0.md`: two throwaway maps, thirteen proofs, each with what passes and what changes if it fails |
| N-9 | K-17, K-18 | Decks at 160 and no outdoor swimming as this lane's findings | Confirmed as rulings; no change |

## Revision 3 (2026-12-04): ruling K-33, the decks on a 180-cell grid

The user: "the 'garden' map can be bigger if that helps something, e.g. 180x180 cells". Both decks went from side
160 to side 180 (walked 23.5 to 156.5, walls at 27.5 and 152.5, the map row's bound 34,048). The layout scaled by
62.5 / 52.5 about each deck's middle: a cell became `90 + (cell - 80) x 1.19`, rounded to the half cell; heights did
not change. The Rind and the dungeons did not change. Sources changed: `outdoor.yml`, `breakables.yml` (`first`,
`last`), `tools/heads/outdoor_head.md`, `SLICE_0.md`, `ENGINE_WORK.md` (W-3 and the closing note), the miniature
notes of `dungeons.yml` (rooms unchanged), and lane C's `placement.yml`, `ambushes.yml`, `placement.md`, `bosses.md`.

| # | Before (160) | Revision 3 (180) | Reason |
| --- | --- | --- | --- |
| K33-1 | Grid 160; walk 23.5 to 136.5 (28,928); walls 27.5 and 132.5 | Grid 180; walk 23.5 to 156.5 (34,048); walls 27.5 and 152.5; 125 cells between the walls (105) | K-33. Studio's own grid gives 23,143 x 180 / 128 = 32,544 for side 180 and writes it to `build.json`; the map row states 34,048 by hand. Proof P14 checks both |
| K33-2 | Zones, fields, woods, water, river courses, roads, the herd road, hill radii | Scaled about the middle: the First Tree's hill radius 9 to 10.5; the Fall's frost circle 6 to 7; the Arrival Terrace 6 to 7 deep (its ramp keeps 12 cells and 16 degrees); the Lilymere's radius 5,120 to 6,080, the wood pond's 1,536 to 1,824 (7 cells across), the paddies' 2,048 to 2,432 | Landscape grows |
| K33-3 | Widths of rivers (3 and 2), rides (3), Tiller lanes (3), the swath (4), the river pools (1,024), the reed bed and leaf drifts (4) | Kept | A width is a design number (a fight in a ride, a Tiller's lane, a trigger space); only the courses lengthened |
| K33-4 | Built things | Kept their size and moved with their middle: walls and their modules, gates, halts, the Parterre's maze (18 cells, now with a gravel walk round it inside a zone of 21), the Combine, the Granary's plinth and silo ring (zone kept at 16 by 16 round (128, 42.5)), the First Tree, the Aviary's dome, Old Share's floor, the White Hart's square, mist volume sizes | K-33 |
| K33-5 | Cradles and type beds 2.2 cells from their halt | Re-placed at the same offset from the moved halt (2.2 cells, every one); the seed canister beside the Terrace halt's Cradle and Lastleaf's beacon lamp beside its halt likewise | Scaling alone would have put them 2.5 to 2.9 cells out, and the halt tables would no longer read alike |
| K33-6 | Things against a wall | The lift door kept its 2.5 cells from the west wall (30, 78), with the beacon lamp (29, 79) and the arrival (30, 79) beside it; the Sluice's fall, its mist and the aqueduct pier kept their rows by the north wall (68.5, 29), (68.5, 30), (72.5, 30); Lastleaf's tower guard stays at the tower's foot (28, 70.5) | The wall did not move; what hangs on it moved only along it |
| K33-7 | Things inside a built complex | Kept their offset from it: the Parterre's mantises, snapdragons, panels and F-2's hedge room (77.5, 134.5); the root door's two treants (90, 74.5); the door spire's guard and wax caps; the Combine's hatch and crew (96.5, 87), (94.5, 87); the two cracked silos, L-3 and the Granary's crew (134, 38.5), (130, 40.5); Old Share's fuel cells and parked row (142.5, 124), (142.5, 122); the Byre's fence (54.5, 119) | Their complex kept its size |
| K33-8 | The scripted first sweep at the middle of the Terrace to Glasshouse leg (38.5, 58) | (40.5, 64), the same leg's new middle: 20 cells from either halt, 13 from the herd | `derive.py` requires a sweep to arrive on a rail drop point |
| K33-9 | `travel.max_cells_to_halt` 30 | 34 (the Sire, 33.9 cells from the Yard halt; Firstleaf's farthest is the Sluice's fall, 26.8) | Re-measured |
| K33-10 | Walks: lift to Season Lock 124 cells, 82 s at a run, 51 with Fleet Foot; Lastleaf's Lock to the Granary 112, 75 s, 46 s; a deck 70 s across (43) | 148 cells, 98 s, 61 s; 133 cells, 89 s, 55 s; a deck 83 s across (51). Every leg is 19 % longer; the halt loops are 327 and 307 cells (275 and 257) | Re-derived by `tools/build_docs.py`; the handcar carries the long ones |
| K33-11 | Trees: Firstleaf 514, Lastleaf 1,170 | Firstleaf 684: woods and orchards by area (x 1.42), rows, the avenue and banks by length (x 1.19), the Parterre's 40 kept. Lastleaf 1,482 of the 1,500 budget: by the rule it would be 1,624, so the extra went to the Russetwood (900 to 1,170, one tree to 3.6 cells instead of 3.3), the orchards (60 to 85) and the windbreaks (90 to 107, shade from the Regard); the dike willows (60), bare trees (40) and giant caps (20) kept their counts. P9's first fallback is now 935 maples (1,247 trees) | K-33 names the Russetwood and the orchards; the windbreaks are play |
| K33-12 | Hedges 200 (160 Parterre, 40 Nursery), about 2,000 faces; about 70 wall modules and 135 pylons a deck | 208 (the Nursery's rows lengthened to 48), about 2,100 faces; about 84 wall modules and 160 pylons a deck | Lengths grew |
| K33-13 | Deck miniatures at 0.16, 1:4, 1:8, 1:16 | 0.135 (the Skylight's well, 9,216), 1:4.5 (D01's and D06's view rooms, 16,384), 1:10 (both decks side by side in D13's 15,104 by 10,240), 1:16 kept (D14). The mesh is 67 by 67 quads, 17 units a texel | A 180 deck's walked square is 68,096; the old scales overran three rooms, and the rooms did not change |
| K33-14 | Grass ceiling of 115,000 plant cards, stated for a 128 map | Kept as a number; measured on a whole 180 map in slice 0 (P14) | The system's ceiling was never measured on a larger map |
| K33-15 | Slice 0: thirteen proofs on a 160 proof field | Fourteen: `kr_p1.odm` is built at 180 and P14 checks Studio's build, the bake, the load, the bound, minimap and automap, the plant count and the frame before wave 1's deck work. If it fails, the decks go back to 160 by the inverse scale | No 180 map has ever been built |

Re-placed to fix a rule: none. Every group, marker, ambush and sweep point kept lane C's quiet distances, the
ambush rule (6 cells from a halt, Cradle, type bed or beacon) and the lair rule after the scaling (`derive.py`; the
nearest placed group is now `fl.tree.felling`, 6.4 cells from the Tree halt, and every rail leg keeps a drop point).
`derive.py` still reports one error that predates K-33: `ambushes.yml` says nothing of the `dome` kind in turn-based
mode since the Rind's R-2 became a dome.

## Revision 4 (2026-12-04): what the intended views found

Two agents placed 63 cameras for the intended views (`kore/views/dungeons_a.yml`, `dungeons_b.yml`) and listed
where the baseline could not be built as written (`kore/views/BASELINE_GAPS.md`). Each gap is closed in the files
that own it, in the direction the view assumed unless noted; the views whose paintings no longer match are listed
for repainting in that file's report. The prose for all of it is `dungeons.md`, "Light, view rooms and the lamp".

| # | Gap | What changed | Where |
| --- | --- | --- | --- |
| A1 | D01's sill (256) above the eye: the pane showed only sky; slice 0 copied it | The Window gallery's glass runs from a sill of 64 to 1,152 (pane 2,560 by 1,088); the miniature's land outside its walls is flattened so its west wall is the nearest thing seen; slice 0's view gallery and P2 copy the low sill and check that ground shows | `dungeons.yml` D01 rooms 5, 6, link 5-6; `ENGINE_WORK.md` W-3; `SLICE_0.md` room 3, P2; `tools/heads/outdoor_head.md` |
| A2 | The Limb's slope hidden by the parapet from more than about 200 back | The Limb's first 2,048 lie flush with the parapet's top (rising with the track), then curve down to -2,432: from anywhere in the Dock and on the track the ice runs to a near horizon and curves away to stars. Slice 0's pad copies it. `rind_v1` and `rind_v2` repainted | `dungeons.yml` R00 rooms 1, 12; `tools/heads/dungeons_head.md`; `SLICE_0.md` room 1 |
| A3 | The look down works only from the glass | "The first look down" is now "the first sight of the glow"; the look down is taken on the glass; P1 checks the glow from the rim and the model from the glass | `dungeons.yml` R00 rooms 3, 4; `ENGINE_WORK.md` W-3; `SLICE_0.md` P1; lane C's `placement.yml`, `placement.md` |
| A4 | D06's crown: lamp at 40 degrees, and a miniature under the crown passed room 10's west edge | The crown takes its own preset, `kr_first_crown` (the lamp due east at 4 degrees); the 1:4.5 miniature is centred in room 10 (x 16,000), the crown over its west third, and this copy has no First Tree | `dungeons.yml` D06 rooms 9, 10 and needs; `ENGINE_WORK.md` W-3; lane C's `bosses.md` |
| A5 | D03-2's giant "in the ice wall" (the east wall) but its vault outside the west wall | An ice panel 1,280 wide in the west wall by the second landing holds the giant; the breakable is renamed Ice panel | `dungeons.yml` D03 room 5; `breakables.yml` D03; lane C's `ambushes.yml`, `placement.yml` |
| A6 | Miniatures' orientation not stated | Every miniature lies with its deck's north at the map's north, except D13's (laid along the rail) | `ENGINE_WORK.md` W-3; `dungeons.yml` vista notes |
| A7 | Ice shelves "over" their leaks but "three cells from" them | Each shelf hangs over its leak from the ridge, fin or mast beside it, underside 512 over the crack | `environment.yml` `leak`; `dungeons.yml` R00 room 2 |
| A8 | The Thawed's pocket roofed or open | Roofed: a vault of clear river ice at 2,560, the icicles hang from it, one cold glow in it | `dungeons.yml` R00 room 10; lane C's `bosses.md` |
| A9 | D05's Royal cell clear floor 4,096 by 3,548 put the gate on a corner | Flat sides west (the gate) and east, 4,096 across them, 4,730 corner to corner; the room's box grows north and south to fit | `dungeons.yml` D05 room 6, arena; lane C's `bosses.md` |
| A10 | Rimeworks foot h 5,120 hid the fins behind the north wall | The court's ridges are 2,560; the fins (5,120) stand over them | `dungeons.yml` R00 room 8 |
| A11 | Rime Alloy has no clear glass | The Skylight and the Window gallery take the set's clear glass face (lane T to add it) | `dungeons.yml` R00 room 4, D01 room 5 |
| A12 | Placements the views chose | Written in: the fins at x -3,072, 0, 3,072; the Vane stair's landings at 0, 1,536, 3,072; the Hollow's at 2,560, 3,328, 4,096, 4,864; the Stove house's banks on the diagonals; the impellers in the Pump hall's diagonal walls; the coolant channels at x 3,328 and 4,864; the Honey hall's channels across the way at x 2,432, 3,712, 4,992; the sap pool 1,792 across with an island 384; D07's first garden deck the north-west one | `dungeons.yml` R00, D03, D04, D05, D06, D07 |
| B1 | D09's Sluice stair: a flat ceiling 128 over its head; its foot under the cistern's water | The ceiling follows the stair, 896 over every step; the last 448 of the fall is under the First cistern's water | `dungeons.yml` D09 room 1 |
| B2 | D12's third sieve deck inside the Chaff pit | Decks at 512, 256 and 0; the Driver's cab drops to 0, level with both gates (a cab 512 over them could not be entered by a Tiller) | `dungeons.yml` D12 rooms 4, 8; lane C's `bosses.md` |
| B3 | The lamp east beyond Lastleaf in D13 and D14, but over the Season Lock wall from both decks | One lamp, in its dock over the Lock wall above the gate; the Sun Rail runs south along the wall's top from the tower; `kr_d13.blv` is laid along the rail (its east is the ship's south), both decks either side of the wall under it, the lamp ahead at 15 degrees (`kr_sun_rail`); D14 has no sun (`kr_midsummer`), the lamp a sphere in the Lamp Room centred 960 up, the bridge looking south along the wall. The Sky hatch is in the ceiling's east edge over the ramp's head. D13's vista grows to 14,336 north to south. `d13_v2`, `d13_v3`, `d13_v4` repainted | `dungeons.yml` D13 rooms 2, 3, 4, 6, 8 and needs, D14 rooms 1, 9; `outdoor.yml` both skies; `tools/heads/dungeons_head.md`, `tools/heads/outdoor_head.md`; `ENGINE_WORK.md` W-3 |
| B4 | D10-1 placed in the map's first room; lane C's tipping gantry not in lane W's rooms | D10-1's group moved to the First warm cellar; the tipping crew stands on the ledge at the pit's rim (no gantry). `derive.py` passes; its old error (no turn-based text for R-2's `dome` kind) is fixed too, with the dome's scripting text and R-2's script | lane C's `placement.yml`, `placement.md`, `ambushes.yml` |
| B5 | D08's drift sank 384 under an arch 640 tall | The drift is heaped 640 high and sinks 640 | `dungeons.yml` D08 room 2 and needs |
| B6 | D12's Belt hall: 3,328 of belts and lanes in 3,072 | Belts 768 wide against both walls and in the middle, two floor lanes 384 wide | `dungeons.yml` D12 room 2 |
| B7 | D12's cab windows: no wall named; the lamp could not show | Windows in the east wall, sills 512, heads 1,792; the map's sky is `kr_last_cab`, Lastleaf's afternoon with the lamp turned to the map's east at 30 degrees (the cab looks forward over the reel toward the lamp) | `dungeons.yml` D12 room 8 |
| B8 | D12's drum: axis and catwalk height | A north-south axle in the north and south walls; catwalks at floor level, west and east | `dungeons.yml` D12 room 3 |
| B9 | D10: Spore hall pillars, veils on nothing, floors with no stair | The two great caps' stems (384 across, placed) are the hall's pillars; veils hang to the floor from rails 640 up on chains; a stair inside the boss gate falls 512 to the cathedral, and the pit's door opens off its ledge at -512; the cathedral's pillars placed | `dungeons.yml` D10 rooms 4 to 7 |
| B10 | D14's miniatures need light; D13's sun disagreed with each deck's painted light | Every miniature lights itself and stays out of its room's bake | `ENGINE_WORK.md` W-3 |
| B11 | D14 placements left open; lane C's exhibit cases and case levers not in lane W's files | The tree at (13,824, -768); bloom nodes two each on the north, east and south walls; the panes reach the floor, centred at x 11,648, 13,056, 14,464; Firstleaf west and Lastleaf east of the wall seen ahead; the lamp sphere centred 960 up; the rings level and concentric at 1,280, the pedestals 1,100 out; two exhibit cases and a case lever in the Winter and Spring rings | `dungeons.yml` D14 rooms 1, 3, 4, 5, 7, 9; `environment.yml` `valves` |
| B12 | Rooms with no named light; no glowing or grate face in the Granary set | A table of light by tile set for rooms whose note names none; named lights in the silo, the Chaff pit, the Calendar hall, the Winter ring and the bridge; the Granary set asked for a glowing vent and a grate face (lane T) | `tools/heads/dungeons_head.md`; `dungeons.yml` D08, D12, D14 |
| B13 | D11: eight stalls left no wall for the Feed store's door | The door is in the back of the first south stall; the Feed store moves west to meet it | `dungeons.yml` D11 rooms 2, 3 |
| B14 | D09-2: the boss gate half under the flood | As painted: the two water volumes meet at the gate's plane, which opens at any level; a party in the flood swims out over the cistern's shelf | `dungeons.yml` D09 room 7; `breakables.yml` D09-2 |

## Production, wave 0 (2026-12-05): lane O, the owner of `outdoor.yml`

| # | What the baseline said | What it says now | Where |
| --- | --- | --- | --- |
| O1 | The land behind every closing wall at 6,144, "never in view" | The land behind a wall lies 32 under that wall's top (5,088 behind the 4,096 walls, 4,064 behind the Season Lock wall); the first two nodes behind a face keep the land in front of it. Land higher than a wall's top shows over it from across the deck (an eye at 1,200, 30,000 units from the north wall, sees land at 6,144 up to 7,800 behind it), and the sky's rib ring must meet the wall's top (P11) | `outdoor.yml` `heights.beyond`, `edges[].beyond`; `tools/heads/outdoor_head.md` "How a deck is closed" |

## Production, wave 1 (2026-12-05): lane D, the owner of the indoor entries of `breakables.yml`

| # | What the baseline said | What it says now | Where |
| --- | --- | --- | --- |
| D1 | The fault tag on a ceiling slab at twice its size (192 by 256) | One and a half times (144 by 192): a size change under K-25, not a change of the ruling. The orchestrator's read of kr_d01's first sheet: the views paint slab tags small, and a tag that fills the door's frame gives the drop away. Lane D checks in each capture that a slab's tag still reads from the room's door and from under the slab, and goes back to two only where it does not | `breakables.yml` `rules.fault_tag`; `breakables.md` "On a ceiling slab"; `kore/maps/indoor/tags.py` `SCALE` |
| D2 | K-25: the tag on a ceiling slab at one and a half times its size (144 by 192), hung flush 96 under the slab's near edge | The hung tag itself: lane P's `kr_fault_tag_hung`, the plate at its own size (96 by 128) on its short chain, 64 under the slab's near edge, the form and size of the tags under the icicles. The orchestrator's read of kr_d01's second sheet: the views paint every tag as a small enamel plaque on a short chain, and the 1.5x square plate still read as a large sign high on the far wall. Lane D checks that the plaque reads from the room's door and from under the slab; only where it does not, it goes to 1.5 times the hung tag. Not a change of the ruling | `breakables.yml` `rules.fault_tag` and its `tag` key; `breakables.md` "On a ceiling slab"; `kore/maps/indoor/tags.py` `SLAB_FORM` |

## Production, wave 1 (2026-12-05): lane O, the owner of `outdoor.yml` (ruling K-36; W-4's rain)

| # | What the baseline said | What it says now | Where |
| --- | --- | --- | --- |
| O2 | `view_distance` 2.4 on both decks (38,900 units, 76 cells); a failing station falls back to 1.8 | 4 on both decks (64,768 units, 126 cells, haze from about 35,600), each deck's `atmosphere.yml` written from it. The intended views paint the far wall from the terrace (about 62,700 units), past 2.4's clip; P9 measured 4 within budget (frame 498 to 769 us, vegetation at most 245, memory unchanged). A failing station takes the existing order first (the Russetwood thinned to 935 trees, grain's far distance halved, hedge panels at 1,024), then that deck alone steps to 3.4, then 2.4; never smaller decks. Lane O measures its five stations at 4 on each built deck at its slice-1 measure and at its gate | `outdoor.yml` `budget.view_distance`; `tools/heads/outdoor_head.md` "Firstleaf" and the budget table |
| O2 amended (K-37) | `view_distance` 4 on both decks (K-36) | 5 on both decks (80,960 units, 158 cells, haze from about 44,500): at 4 the far wall stood at 97 to 98 % of the clip inside the clear-day fog band and its corners beyond the clip; at 5 its centre draws about 54 % sky colour, the pale band of `first_v1`'s paint-over. Lane O re-measures stations at 5 on the built Firstleaf at its slice-1 measure and at the gate; a failing station takes the thinning order first, then 4, 3.4, 2.4 | `outdoor.yml` `budget.view_distance`; `tools/heads/outdoor_head.md` "Firstleaf" and the budget table |
| O3 | Firstleaf: petals every day and a sunshower on 15 days in 100 if rain can run beside the petals; Lastleaf: leaves and rain on 25 days on the same condition (W-4) | Petals and leaves every day, no rain before the ending on either deck (W-4's fallback, "no sunshowers before the ending"): the engine gives a map entry with `always` that spell every day and rolls no other weather (`game/outdoor/WeatherModel.cpp`, the day plan returns the `always` spell before the rain roll); lane O's test on Firstleaf with `rain: 100` beside the petals showed petals only (`output/kore/O/firstleaf/views/r1rain/`). After the ending each deck's `weather_after_ending` stands | `outdoor.yml` `maps.first.weather`, `maps.last.weather` |
| O4 | The Arrival Terrace a shelf 7 cells deep (27.5 to 34.5), its balustrade 4.5 cells before the arrival; the Terrace halt at (34, 83), Cradle 1 at (33, 85), the seed canister at (35, 85), the beacon lamp at (29, 79) | The shelf 3.5 cells deep (27.5 to 31), a waist-high balustrade (about 100) 0.7 cell before the arrival (amended 2026-12-05 21:4x with the tours at the painted eye: the valley shows over it from about 14 cells out), the ramp east off its face from cells 74 to 78 (north of the arrival); the Terrace halt at (28.9, 81.4), Cradle 1 at (29.5, 84.25) (2.9 cells from it), the seed canister at (28.25, 85.75), the beacon lamp at (28.75, 75.6) (north of the lift house, whose front stands where the lamp was). Reason: the orchestrator's notes on Firstleaf's round 1 (the camera of `first_v1_arrival` does not move): the painting looks over a balustrade close and low in the frame into the valley, and from the old edge (2,048 ahead) the land beyond hid the valley nearer than about 45 cells; the sites move onto the shallower shelf, not the edge, and the ramp's head leaves that frame so the balustrade runs unbroken across it | `outdoor.yml` `maps.first.heights.arrival_terrace`, zone `Arrival Terrace`, sites `h_terrace`, `c1`, `seedcan`, `beacon` |

## Production, wave 2 (2026-12-05): lane D, the owner of `dungeons.yml`

- **D06 room 10, the deck view: the miniature's base raised from 1,536 to 144 below the crown's floor** (z 6,000).
  The orchestrator's ruling on `d06_v5_crown` (K-34: the view wins over the room note): from the view's camera
  (8,192, 0, 6,320, level), with 4,352 of platform and a parapet 128 high ahead, the line over the parapet passes about
  1,600 over a ground 1,536 down, so no valley showed. Raised, the miniature's near land hides behind the parapet and
  the valley and its walls rise in the band over it, as the painting has them. Its scale (1:4.5, 15,132 across), its
  centre (x 16,000) and the room's box are unchanged. Lane P's Firstleaf miniature (from lane O's land) is the model.

