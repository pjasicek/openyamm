# D05 Hall of Sins (`hh_d05.blv`)

The Hall is map 1's large dungeon (lane K3's plan, `PLAN.md` and `plan.py`; decisions H-46, H-55 to H-58): 69 rooms
on three levels round slice 1's core.

## The core (slice 1, rooms 1-28)

The Hall rises from the Ziggurat Gate and narthex to an altar 192 units above the party's arrival. Eight basalt and
chitin ribs span the nave. Braziers mark the procession between the side chapels. Stairs at opposite ends of each
side reach the two gallery floors at 384 and 768. The western circuit crosses the Lower Choir, Fire Gallery and Choir
Passage before it reaches the second flight. The eastern circuit mirrors it. Both upper choirs have firing positions
over the nave.

The High Pyre holds the altar below the First Ward's beam. Its heart hangs inside a separate collision-free rib cage,
with a destructible glass target of 800 HP. Breaking it calls `Hesper.wardBroken(1)`, plays the three-shot camera
sequence, extinguishes the beam and red pulsing light, silences the local hum and drops the High Pyre's
invulnerability. The spent Ward stays broken on re-entry. Killing the High Pyre releases the apse door into the
reliquary and awards the Pyre Crown.

## The L (lane KD, rooms 29-69)

`gen.py` keeps the core in `architecture()` (which `plan.py` also reads) and `build()` adds the wings of `wings.py`.

- **The Pyre Gate** (`mover:pyre_gate`) stands in the nave before the Twelve Steps. It sinks once all four pyres
  burn. Each pyre stands cold in its chapel: Wrath (south-west), Pride (south-east, at 384), Hunger (the catacombs at
  -768) and Greed (the Brood Cloister). Its keeper and his guards must die before a click on the pyre lights it. A
  lit pyre is a hidden fire bowl shown on the cold pyre's top, with its light switched on.
- **The Pyre Bridge** crosses the altar at the gallery level (384) between the two choir landings. Its underside is
  168 over the altar floor, so the party (160 tall) still walks under it to the apse; the scenario route planner
  (192) does not, so the playtest walks that stretch straight. Parapets on both edges are 224 high (`PARAPET` in
  `wings.py`): at 160 the H-55 jump test (`jump_test.yml`) got the party onto a parapet's top from a doorway corner.
  Keep solid props off the bridge: from a fire bowl on it the party jumped onto the Ward cage.
- **The Gallery Ring**: the South Loft at 768 with a balcony into the nave, the two Outer Galleries at 384, and the
  core's choir passages, landings and bridge.
- **The wings**: the Penitents' Ward (Hall of Penitents, cells, the secret Flagellants' Store, the Chapel of Wrath,
  the Scorched Stair), the Trophy wing (Bell Stair, Trophy Hall, secret Trophy Vault, Chapel of Pride, Gallery of
  Pride), the Catacombs of the Eaten (the Charnel Stair, four niche galleries round the Chapel of Hunger, the Pool
  Crossing with the Black Ichor Pool, the Bone Pit's tar and its three rising Gloamers, two crypts), the Brood
  Cloister (four arcaded walks round the Brood Court, open to the red sky, the Nursery, the Chapel of Greed).
- **The Sanctum and the Archive** (after Ward I): the reliquary's north door leads down the Way of the Eaten to the
  Harvest Antechamber and the Sanctum's rib dome. The Sin-Harvester (group 80) stands on the harvest dais. Four Ancient
  cradles round him glow cold blue and break (600 HP, metal). His death opens the Archive's iris and unbolts the two
  side doors (shortcuts to the catacombs and the cloister). The Archive's lectern calls `Hesper.archiveTerminal()`.

Stand-ins and hooks (TODO): the cold pyres are built blocks (no `hh_pyre_cold` prop yet). The cradles and the lectern
are `hh_ancient_console` (K6's cradle prop). His grafts are lane K10's (`world/behaviors/sin_harvester.lua`, events
64121/64122, `Hesper.harvesterGraft`); the map defines `Hesper.onHarvesterGraft(stage)` on load, so each unbroken
cradle releases a captive Kreegan at each graft. `Hesper.archiveTerminal()` (Implants, K4/K10) is called only when it
exists. His kill sets d05_cleared (120035, H-57, `world/source/directives.yml`).

The BLV holds at most 7000 map outlines: the L as first planned had 8635, so the corridors carry straight bone ribs
under flat ceilings and plain flesh bays (6131 outlines now); keep that budget in mind before adding detail.

Map 9215 returns to (1984, 15408, 1504) at the Cinder Reach ziggurat, facing south. Track 93002 plays beneath the
altar's local Ward ambience. `atmosphere.yml` opens the map to the sky, for the Brood Court only (its ceiling is the
`sky` surface).

## Tests

- `playtest.yml`: lights the four pyres, checks that the gate sinks, walks slice 1's route through the Ward fight to
  the reliquary chest, then breaks a cradle, kills the Sin-Harvester (d05_cleared, the iris and both side doors open)
  and walks into the Archive.
- `jump_test.yml` (H-55): jumps from the bridge and both landings toward the altar all end at 384.
- `tests/slice_route.yml` lights the pyres on its way through the Hall.

## Lane KD2 (2026-11-25)

- Texture share 30/69 -> 3/69 rooms over 45 % (basalt pier bases, taller dressed bands, calm vault edges, split
  panels); the Black Ichor Pool rim (`deco:x_pool_black`, Pool Crossing, drinkFont slot 3 / group 58); the Brood
  Court fount is an Ember Font with its own day (`Hesper.FONTS.hall_fount`, `evt:x_fount`, no hint of its own).
- The Pyre Bridge: horn parapets, ichor runnels along their feet (not solid: walking and the H-55 jumps unchanged,
  jump_test passes) with two low lights, and ichor seeps on both landings' far walls. Chapels' ambient 20 (higher
  is darker), the apse 10, the cloister walks 13, the Pool Crossing 20.
- Tour: the two Ward cameras stand back on the Twelve Steps (-300, 3700) so the cage no longer fills the frame.

## Lane FN (2026-11-28)

- The user's HS_2: Brood Spawn chasing the party across the Pool Crossing stepped over the Black Ichor Pool's kerb
  (40) and fell into the pool (64 below the floor); 104 back up is a riser no monster climbs (the path planner's step
  is 40, the indoor movement's rise 50), so they stood in it. The pool is 16 deep inside a 24 kerb now, the Archive's
  ichor channels 32 deep (were 64). The party still drinks at the rim prop (`deco:x_pool_black`).
- The user at the Chapel of Greed: "the two mobs on the pedestals aren't doing anything, they can't move down". The
  chapels' guards stood `immobile` on the guardian pedestals (96). Wrath's Pyre-Magogs throw fire and stay up there
  as sentries; Pride's Drudges and Greed's Brood Stalkers fight hand to hand, so they stand on the floor before
  their pedestals and move.
- `trap_test.yml`: monsters summoned in and beyond the pool and in the channels are lured across them and away, none
  stays in them; Greed's and Pride's guards attack in melee, Wrath's shoot. `tests/floor_traps.py` checks every floor.
