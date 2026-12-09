# Kore: which monsters where

Baseline, lane C; second pass 2026-12-04. The data is [placement.yml](placement.yml) (every group, with its cell or
room, its rows and how it starts). The counts and the kill experience per map are [TOTALS.md](TOTALS.md); every
body's size and each room's largest roamer against lane W's doors are [BODIES.md](BODIES.md). Both are written by
`tools/derive.py`. This page explains the rules.

**Second pass.** Sites and counts are lane W's and this file follows them: seven halts a deck with a Cradle at
each, six Tiller lanes with one sensor post each, eight hung hives, eight hung seed pods, lane W's bank numbers, and
lane W's room names in every dungeon.

**Revision 2 (K-11 to K-14).** Kore has two outdoor maps. The Rind is the arrival map `kr_rind.blv`, indoors and
open to the sky, eleven rooms: what stood on the outdoor Rind stands in its courts (section 3). Forty-one ambush
spaces are filled ([AMBUSH_TABLE.md](AMBUSH_TABLE.md)). The Sunken Terraces is a diving dungeon and its monsters
are placed for water (abilities.md section 9).

**Rulings K-15 to K-30.** Lane W's first rooms are the Dock (the Rind) and the Lamp Room (Midsummer); only a
planting bed is a Cradle (K-26). Of lane W's deck breakables 44 stay rows for good (posts, hung hives, hung seed
pods, banks) and 61 are structures whose stand-in rows retire with W-9 (K-15; rule 9). The Rind's Dock and heated
track stay quiet with the track on the hull's edge (K-16; section 3). What is seen waiting behind bars stands
`dormant` in view (K-20). Every deck trigger that asks where a party is goes through `Kore.partyNear` (K-30;
`placement.yml` `party_near`, the callers in TOTALS.md). Stand-in rows for lane W's slice 0 are in `placement.yml`
`slice0` (K-27).

## 1. The rules of placement

1. **Two sides, and the party is the third.** Gardeners and stock are hostile to each other at short range (2,560
   units, on sight) and both to the party (`monsters.yml` `relations`). A monster attacks the nearest target it
   has, so two groups that are closer to each other than to the party fight each other first. Every place marked
   `three_way` in placement.yml is built for that: the two groups stand 1,000 to 2,000 units apart and the party's
   approach is from farther off. There are 27 such places: 12 outdoors, 15 in dungeons.
2. **Grazers are a third kind.** Bloomstags, unicorns, furrowbacks and the Islandback are the `herd` faction: they
   notice the party only inside 2,560 units, so a party can walk round a herd. Gardeners prune them all the same.
3. **Nothing happens out of sight.** Outdoors only monsters within 5,632 units of the party think, 48 at most
   (`OutdoorWorldRuntime`). A three-way fight therefore starts when the party comes near, never before, and no
   group is larger than 36 bodies.
4. **Quiet where the game shows something, and at every Cradle.** No hostile within six cells of the gate, the
   first sight of the glow (where the track meets the Skylight's rim), the Arrival Terrace or Lastleaf's Lock
   Forecourt. A Cradle stands beside each of lane W's fourteen halts: no placed group within three cells of a
   Cradle, a type bed, a halt, a beacon lamp or the seed canister, no spawn marker within five. Every group is
   placed two cells beyond those numbers, measured from lane W's cells, and the tool refuses less (TOTALS.md). A
   sweep never arrives at a halt: it comes down from the rail between two halts, at least six cells from every
   halt, Cradle, type bed, beacon lamp and the seed canister, at the drop point nearest the party that is five
   cells or more from it. The tool works the drop points out from lane W's halts (TOTALS.md, "Where a sweep comes
   down": 19 on Firstleaf, 19 on Lastleaf) and refuses a rail leg that keeps none.
5. **No Fly, so:** flying monsters outdoors are melee and come down (Pruners, pollinators, griffins, damselflies,
   gleaners, seedlights, mycoids), except the Mister, which is weak and is there to be shot. Nothing with a missile
   is placed above the party on a ledge it cannot reach on foot, and nothing with a missile looks down a ladder.
   Water monsters are leashed to their water. Lane W's valve deck in the Aviary is reached by a ladder: only
   flyers are placed on it.
6. **Ambushes show themselves once.** A hidden group (Rime Walkers in the ice, mantises in flowers, Culls behind
   veils, stock in tubes and canisters) cannot be fought or hurt until it is revealed, appears with an effect and a
   sound when the party is within its `reveal` distance, and on the Rind only off the heated track.
7. **Respawn.** MM's own: a map refills after 672 days, as Hesper's do (its DECISIONS H-79). What the story ended
   stays ended through QBits re-applied at every map load: bosses, marked hunts, shut banks, plugged leaks, broken
   posts, the First Griffin. Midsummer never refills.
8. **Budgets on what is endless.** A decanting bank: two young every 40 s while the party is within 2,500, six alive
   per bank, **twelve in a whole campaign**. A deck's sweeps: one at a time, at least 8 minutes apart, **twelve in
   all** (six de-icing flights on the Rind), none after that deck's Almanac is taken. Both counts are saved
   globals, not map variables, so a refill does not reset them.
9. **Fixtures (K-15).** Four kinds stay rows of `monsters.yml` and groups here for good: sensor posts (6), hung
   hives (8), hung seed pods (8) and decanting banks (22), 44 in all. The posts, hives and pods carry a one-point
   shield that no spell passes, so a spell that strikes the whole map cannot break them; blows, arrows and
   blasters do. Lane W's eleven kinds of deck structure (61: hedge panels, panes, fuel cells and the rest) are
   outdoor destructibles from W-9 on; until then each has a stand-in row here, marked as retiring, and no deck is
   released with one. None of them fights; TOTALS.md counts them apart and lists each with its tag, its guard and
   its numbers under MAW, which leaves all of them out of a map's clearing. What each does is in abilities.md
   section 7. On the Rind, indoors, ice shelves, blisters and icicles are lane W's destructibles.
10. **Ambushes (K-14).** Each of lane W's 41 spaces holds a group marked `ambush: <id>`. Almost all are monsters
   that stood in that room before and now start out of sight, so the totals did not rise. Never in a map's first
   room, never within six cells of a halt or Cradle, never sealing the way back; one tell for each kind. Every
   slab, plate and blister has hit points and the tag and may be broken first for three free seconds, two turns
   in turn-based mode (K-25, K-24). Each ceiling drop names where its group waits if the slab drop fails its
   proof (K-19).
11. **Water (K-13).** Swimmers (koi) are placed, never drawn from a spawn slot, and only in water that is there
   when the map loads. Nothing is in the First cistern while the party makes its first swim. No shooter has sight
   of water the main way must cross.

## 2. Totals against Hesper

| Map | Fighting monsters | Fixtures | Kill XP on the map | Hesper |
| --- | --- | --- | --- | --- |
| The Rind (indoor, 11 rooms) | 134 (74 placed, 19 markers) | - (its breakables are destructibles) | 0.36 M | (Kreegfall's lowlands) |
| Firstleaf | 260 (176 placed, 21 markers) | 56: 10 banks and 8 hung hives that stay; 38 stand-ins for structures | 1.24 M | Kreegfall: 300, 1.28 M, and 90 pods and eggs |
| Lastleaf | 289 (209 placed, 27 markers) | 49: 12 banks, 6 posts and 8 hung pods that stay; 23 stand-ins for structures | 3.53 M | Vharakesh: 365, 4.71 M, and 14 pods and hearts |

Firstleaf matches Kreegfall. The Rind is extra: Kore's first two maps together hold a quarter more than Kreegfall.
Lastleaf holds three quarters of Vharakesh's kill XP on the map itself. The budgets close part of the gap: twelve
harvest sweeps are 96 more Gardeners (about 0.76 M XP) and twelve banks are up to 144 whelps. On Lastleaf the open
ground itself is the danger (Tiller lanes, the Regard), and half of what stands there will be fighting the other
half. The dungeons hold 7.5 M against Hesper's 12.8 M: bigger rooms, fewer and larger groups (six to twelve in a
fight room against Hesper's three to five a marker). Lane S's Directives make up the difference (difficulty.md
section 2; TOTALS.md has the stage table).

By side: the Rind 31 Gardeners to 102 stock; Firstleaf 49 to 211; Lastleaf 82 to 207. Gardeners are fewer and
stronger per head, and the sweeps add to them.

## 3. The Rind (levels 30 to 75): the arrival map

Since revision 2 an indoor map open to the sky (lane W's R00): eleven rooms joined by arches 2,048 wide. Monsters
notice by sight through the arches, so each court is its own fight. It is in `openAirMaps`: spells follow the
outdoor rules. Indoors every flyer stays in sword reach. Slots: Frost Weavers (3 to 5), Rime Walkers (2 to 3),
Yetis (2 to 3). The Gardeners are Pruners (five flights of de-icers, 28 in all) and three Arborists at the three
hatches.

| Room (lane W) | What is there | The idea |
| --- | --- | --- |
| The Dock, Heated track | Nothing (K-16). The party arrives facing east over the Limb; the track runs along the hull's edge with the Limb on its east side and the first leak and its ice shelf in plain view on its west | The arrival is quiet: a moon first, then a ship. Breaking the shelf is the first thing the player is shown |
| Skylight court (13,312 across) | A Pruner flight on the west arc of the rim walk, in view across the glass from the first sight of the glow (21 cells); another on the east arc north of the Drift's arch (16 cells at the nearest) with the north arc's weavers on it; three pairs of Rime Walkers under the ice outside the cleared lane, none on the arc between the track and the Drift's arch; two yetis at a leak | The first enemy is a machine doing its job. Where the track meets the rim, and the glass itself, are quiet |
| Antenna Field | Weavers between the masts, two Glass Widows in the great dish; the Lock's hatch crew under the dish (6 Pruners, an Arborist) with weavers on them; **ambush R-2:** six ice blisters off the cleared way (100 hit points each, tagged), a Rime Walker in each | The first three-way, and shapes under the ice that the party may leave alone |
| The Drift | Yetis; lane W's fourteen canisters: **ambush R-1**, six steam and hold stock (12 bodies), eight hold loot. Loot canisters 2, 4, 6 and 8 from the west hold lane S's seeds; 6 and 7 are the two cased in ice, so the ice pays one seed (the Clover seed); the Cold Stacks crew | A steaming canister is a gamble the player sees coming |
| Rimeworks foot | A flight on the fins, six Rime Sentries and Colossi under the ice below it, an Arborist at the door, yetis at a leak, a Silverback and two Yetis at the canyon's mouth | The second three-way, and the Rind's hardest ground |
| Spill canyon | Weavers' webs across a canyon 1,024 wide; Rime Walkers | A narrow way on purpose: the one place on the Rind where the party is channelled |
| The Thawed's pocket | The Thawed, a swimmer in a pool 768 deep, under six icicles | Marked hunt; the first water to dive in |
| The Limb overlook | Nothing | A reward for breaking the ice sheet: stars below the parapet |

De-icing flights: six more over a campaign, from the arch of the Rimeworks foot or of the Antenna Field, never the
track, until Winter's Almanac is taken.

## 4. Firstleaf (levels 45 to 92)

Slots: Pollinators (4 to 6), Bloomstags (3 to 5), Orchid Mantises (1 to 3).

| Zone | What is there | The idea |
| --- | --- | --- |
| Arrival Terrace | Nothing: the lift door, the first halt and Cradle, a dew basin | The view, and the first planting in peace |
| West Lawns | A herd of eight; pollinators at the clover; banks 1 and 10; **the first sweep**, scripted once: six Pruners and a Sower come down from the rail at the middle of the Terrace to Glasshouse leg, 20 cells from either halt, and go for the herd | The Lantern's "It is not angry. It is tidy." The player learns that the sides fight, that the herd can be walked round, and what a bank is |
| Nursery Rows | Fourteen snapdragons in two straight rows; a crew of three Sowers, two Misters and six Pruners weeding them, nine and a half cells west of the Glasshouse halt; mantises in the flower rows | Rooted spitters in rows: pick the gap. Misters appear here first |
| North meads | Couatls at the Sluice's foot, seedlights, stags; banks 2 and 3 | |
| The First Tree | Six treants rooted in a ring, two Crown treants at the root door, and **the felling**: three Arborists and six Pruners sawing at one | The clearest three-way on the deck |
| Blossom Orchards | Five pollinator markers, four Soldiers at the Apiary's door, five couatls, four griffins on the spires, a smoking crew under attack; banks 4 and 5; **eight hung hives** | Shoot a hive down on whatever stands under it: the bees go for the nearest body, Gardener or party |
| River Meads | The White Hart and its twelve on the herd road; seven unicorns; twelve damselflies along the Sluice; three koi in the pools; bank 8 | Marked hunt; a sweep may reach the herd |
| The Parterre | Five mantises hidden in the hedges, six snapdragons at the dead ends, a clipping crew; banks 7 and 9 | A maze with a three-way in it; lane W's chest and dew basin at the centre |
| The Fall | Four Rime Walkers under the snow, two Silverbacks, lane W's canister | Rind stock on the spring deck |
| The Lilymere | The Islandback; four koi; eight damselflies; three griffins on the Aviary's cliff; bank 6 | |
| Lock Approach | The strongpoint, ten cells from the Lock halt and thirteen from the Lock itself: three Arborists (one Head Arborist), two Sowers, a Mister, six Topiary Pruners | The gate to Lastleaf is held |

Pruning sweeps: six Hedge Pruners, a Sower and a Mister (every third adds an Arborist). They come down from the
rail between two halts, never at one (rule 4).

## 5. Lastleaf (levels 100 to 125)

Slots: Greenwolves (3 to 5), Mycoids (2 to 4), Basilisks (1 to 3).

| Zone | What is there | The idea |
| --- | --- | --- |
| Lock Forecourt | Nothing. The Sun Rail tower's guard (two Lamp Arborists, two Solar Arrays) appears with the third Almanac | The reveal, then a locked door in view |
| Sunken Terraces | Six koi in the paddies, four hydras in the third pool, seedlights, a replanting crew beside the hydras; bank 12 | |
| The Fallow | A column of four Tillers ploughing east and west through a herd of six furrowbacks; basilisks; banks 6 and 7. The Regard works here too | Tillers against the biggest stock |
| Gold Fields | Lane W's **six Tiller lanes**, two Tillers and one sensor post each; nine Heliostats on mirror stands; four gleaner flocks; a herd on the swath; wolves in the grain; the Combine's door guard; banks 1 to 5 | The Regard works here. Heliostats bring it faster; a broken post parks its lane for good; gleaners leave a party alone once Lastleaf's Cradles are planted |
| The Russetwood | Seventeen russet treants in threes, six wolf markers and three Alphas, six basilisk markers and two Kings, fourteen seedlights, three hydras at a pool, a felling crew nine cells from the halt; banks 8 and 9; **eight hung seed pods** over the rides; **the Sire** in its hollow | No Regard and no Tillers under the trees, but the pack outruns a party without Fleet Foot. A pod shot down on the pack roots and bites it |
| The Granary | A crew of three Arborists, two Sowers and twelve Pruners; a gleaner flock at the spilled grain | |
| The Midden | Nine Culls, eight mycoid markers, basilisks, a tipping crew the Culls come for; bank 11 | |
| Tiller Yard | **Old Share**, six parked Tillers, three Heliostats; bank 10 | Marked hunt |

Harvest sweeps: six Orchard Pruners, a Sower and an Arborist, down from the rail between two halts (rule 4).

## 6. Dungeons, room by room

Every room's groups are in placement.yml under `rooms`, with lane W's room names. The shape of each dungeon:

| Dungeon | Natives (slots) | Rooms that are fights | Three-way rooms |
| --- | --- | --- | --- |
| D01 The Lock (S) | Pruners, Frost Weavers | Outer hatch (4 weavers), Decon vestibule (crew of 9), Pressure hall (boss). The lift and the Window gallery are quiet | - |
| D02 The Cold Stacks (M) | Pruners, Rime Walkers, Yetis | Index hall, Tube gallery (twelve tubes: five hold a specimen), Thaw bay (8 thawed, then the First Griffin), Pest file (2 Senior Arborists), Manifest console (a light guard), the stack (boss) | Tube gallery; the boss room by design |
| D03 The Rimeworks (M) | Rime Walkers, Frost Weavers, Pruners | Fin root, Coolant gallery, Pump hall (crew of 11 against 4 Sentries), Vane stair, Cold room (2 Colossi), Fin crown (boss) | Coolant gallery, Pump hall |
| D04 The Glasshouse (M) | Mantises, Snapdragons, Pollinators | Potting hall, Palm house (8 mantises, two per mist cycle), Fern house, Orchid house, Lily tank, Stove house (boss) | Orchid house |
| D05 The Apiary (M) | Pollinators, Seedlights | Entrance cleft, Honey hall, Brood comb (12 brood from cells), the dance floor (crew of 11 against 14; three smokers, four hung hives), Wax works, Royal cell (boss) | The dance floor |
| D06 Heartwood (L) | Mantises, Seedlights, Griffins | Root cellar, Sapwood spiral, the Hollow (5 griffins), Burl chamber, Sap cistern, Bough hall (garrison of 14), the crown (boss). The Root gallery and the Knot are quiet | Bough hall |
| D07 The Aviary (S, optional) | Shrikes | Wire gate, Lower perches, Hanging gardens, the valve deck (flyers only), the nest (boss) | The valve deck |
| D08 The Granary (M) | Pruners II, Mycoids, Seedlights II | Weighhouse, Silo floor, Chute hall, Dust loft (16 light bodies in flour, six spark lamps), Seed vault, Mill room (boss) | Silo floor, Dust loft |
| D09 The Sunken Terraces (M) | Hydras, Seedlights II, Basilisks (koi are placed) | A diving dungeon. Sluice stair (a koi in each landing pool), First cistern (the first swim: nobody; four basilisks behind the grates), Valve gallery, Second cistern (two hydras on the bed, seen from above), Third cistern (three koi over the valve wheel), Drowned seedbank (a Cistern Dragon), Root siphon (it floods; three koi come in), the deep cistern (boss, in its well) | - (stock only) |
| D10 The Rot (M) | Mycoids, Culls, Seedlights II | Midden hatch (quiet), the two Warm cellars (D10-1 under the first cellar's crusts), Mycelium veils, Spore hall, the Cull pit (8 Culls, a crew on the ledge at the rim), Glowcap cathedral (boss) | The Cull pit |
| D11 The Byre (S, optional) | Brass Bulls | Yard gate, Stall rows (4 bulls in view behind their gates, dormant, on release levers; 3 wranglers), Feed store, the pen (boss) | Stall rows, by the party's hand |
| D12 The Threshing Hall (L) | Pruners II, Arborists II, Seedlights II | Intake throat, Belt hall, Threshing drum, Sieve decks, Tiller hangar (6 sleeping Tillers), Chaff pit (a wolf den), Driver's cab (boss). The Engine room is quiet | Intake throat, Sieve decks |
| D13 The Sun Rail (M) | Pruners II, Arborists II, Heliostats | Tower climb, Sky hatch, Rail gantries, Heliostat array (four Lamp Mirrors on lane W's mounts and their guard), Panel store, Lamp approach (boss) | The array, by the party's hand |
| D14 Midsummer (L) | Arborists II, Pruners II, Heliostats | Calendar hall (its guard and two flights of Pruners), the three season rings (each: specimens in cases and their keepers), the bridge (boss). The Lamp Room and the Lamp gallery are quiet | Winter and Spring rings, by a lever |

Three of these give the party a lever that starts the three-way (the Byre's stalls, the array's hand wheels,
Midsummer's cases). That is the mechanic at its most readable: the player chooses to turn the garden on itself.

## 7. For lane W: bodies and doors

[BODIES.md](BODIES.md) has every row: radius x height as placed, lane W's class for it, whether it is confined, and
the smallest opening it passes. Its second table takes every dungeon room, finds the largest body that roams there
and tests it against the widest opening lane W gives that room; a third table is lane W's own, harder test (each
dungeon's widest and tallest roamer against its narrowest opening). **Every room and every dungeon fits**, because lane W's
doors (384 x 384 at the least, 512 x 448 and 768 x 640 on the main lines, 1,024 x 768 for the Tillers' gates) are
already larger than Hesper's 256 x 256 to 320.

- **Confined bodies** never use a door: every boss (its arena), every rooted row (treants, snapdragons, Snap Pods,
  the Archivist, Old Mould, the Husbandman), every fixture, and koi serpents (leashed to their water).
- **The widest roamers indoors:** Deep Tiller 168 x 246 (D14's Harvest ring; needs 400 x 262), Great Cull
  168 x 360 (D10; 400 x 376), Pavonine Hydra 180 x 396 (D09's Drowned seedbank; 424 x 412: lane W widened that room's door to
  768 x 640). **The tallest:** Lamp Arborist 69 x 346 (needs 202 x 362: it
  passes a 384 x 384 door).
- **Lane W's class boxes** call a body "huge" as soon as it is over 300 tall, so the slim Arborists (64 x 320) read
  as huge. Size doors by the "Needs" column, not by the class.
- **Outdoor only:** furrowbacks (up to 228 x 456), Old Share (380 x 520), the Sire (330 x 600), the Islandback
  (480 x 700). Lane W assumed the Tiller and the Sire huge: the Tiller is 150 to 168 wide and under 250 tall; the
  Sire never enters a door.
- **Flyer rooms need air:** 1,280 over the Thaw bay and the Hollow's landings, 1,536 over the Sunbird's nest. Lane
  W's rooms have it.
