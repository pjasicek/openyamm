# D03 The Derelict (`hh_d03.blv`)

Concept: "an Ancient starship hull broken across a ridge, being digested by the hive. Cold blue emergency light on
one side of each room, warm red rot on the other." Boss: the Grafted Custodian (Light shield; corrupted drones repair
it until killed: lane W's shields.yml link). Directive "Strip the Derelict": reach the armoury (`Hesper.armouryReached()`
gives the party's first Ancient blaster, 866).

## Source

`gen.py` writes `rooms.yml`, `objects.yml`, `wiring.yml`; `project.yml` is hand-written. Helpers `../common.py`.

`hull.py` lays the plating and growth along the perimeter of seven occupied ship rooms. `hh_graft` is one 512 × 256 logical cycle, with alloy at U 0/512 and flesh at U 256. The native panels share phase through fourteen corners and through the jambs above and beside a passage. The Command Deck’s 32-unit cornice takes both halves of the blue light from the rail texture. A 192 × 256 coamed pressure hatch fills the playable entrance. The torn flesh on either side meets its central threshold at the same phase.

## Layout (9 rooms)

Hull Breach (entry, rough flesh cave, exit south) → Spine Corridor (alloy west wall, rot east wall) → Crew Hold
(bunks) and Cryo Bay (chest) to the west, Engine Bay (dead drive core, half eaten) to the east → Junction (chamfered)
→ Burst Armoury (west: weapon racks, the blown-in hatch on the deck), Med Bay (east, chest) → Command Deck (octagon,
dome, the Custodian and two drones on its dais, the boss chest).

Every room has two lights: blue (110, 170, 255) on its alloy side, red (255, 70, 40, pulsing) on its rot side
(`two_lights` in gen.py).

## Installed map

The four machine encounter markers each roll one Drone, Sentinel or Warden. Sentinels and Wardens
fire from fixed mounts. On its first visit to an earlier save, Hesper compares the guns' saved
collision cylinders. It leaves separated guns and corpses where they are and seats overlapping
live guns on nearby clear deck, leaving room for the party between mounts. The Med Bay shares
the Junction's north shoulders. The Crew Hold can use the adjoining Cryo Bay or Spine.
The saved actor keeps its identity, health, equipment and encounter group.
The Hesper world load hook records completion in the Derelict's named map variable
`DerelictTurretMounts1`. Migrated saves retain the Derelict's original layout identity.

Map 9213 uses Hesper's scratched Ancient alloy, blue light strips, red hive flesh and chitin seams. The armoury holds three-dimensional lockers and an Ancient console sits at the command end. The return is (-16463, 16787, 1856), facing southeast along the outside hull normal. Track 93003 plays with the damaged-ship ambience.

The Armoury’s open three-weapon rack stands at (−1080, 2288), facing south in native decoration coordinates. Its contents face the approaching party. The lights at (−784, 2144) and (−784, 2432) share their neighbouring alloy plate’s U 64–160 and V 48–240. Each uses the complete lamp, both vents and the surrounding plate at one native texel per unit. Three 128 × 128 grilles sit flush along the south wall of the Engine Bay. [Armoury and lamp](../../../../../output/hesper_hive/D/joins/d03/after-armoury/01-open-locker-and-fittings.png) · [Hull and rail](../../../../../output/hesper_hive/D/joins/d03/ship-hull-joins.jpg)

The private-root Studio audit reaches all nine rooms. The scenario checks the Custodian's raised shield, the party's walk into the armoury and the blaster award. It takes the two drone supports down before using the blaster on the Custodian and opening the command chest. The party walks back to the ship's hatch, activates it at eye height, confirms the exit and arrives beside the hull on Cinder Reach. A straight threshold between two torn plates keeps the return panel in front of the rough flesh wall. The room and encounter views are in `tour.yml`.

## Revision (lane KD2, 2026-11-25; maps/REVISION_D01_D03.md)

- **Spine Corridor** is a tunnel: a path room with a chamfered `section` (grille banks leaning 28 over 112, alloy
  sides, the blue rail on the chamfers), square ends (all doorway, `width/height: full`) to the Breach and the
  Junction, side doorways to the Hold and the Engine Bay in its middle stretch. A tunnel takes no wall panels, so its
  two sides come from things on its floor: two lamp columns (`hh_alloylt`) on the west bank, four heaps of the hive's
  flesh with bone shards on the east bank (`steep_floor`: their tops are not for walking), red rot lights over them.
  hull.py takes the old rectangle as a stand-in outline for the plating cuts of the Hold and Engine openings.
- **Engine Bay**: a ceiling level to 768 over the core; the core grows to a tall machine (drum, second light ring,
  crown) with the hive's flesh welling out of a split on its east face 40 over the crown; the east third of the floor
  is a flesh level 16 up with a tongue to the core. The core's red light sits over the crown.
- **Command Deck**: the floor tilts 64 west to east (`floor_plane`, level at the middle so the Junction door and the
  dais stay at 0). The Studio refuses a level lower than an uneven floor, so the crack is a deck plate north-east of
  it heaved up 16 (24 to 48 over the tilted floor) with a flesh seam (24) along it, glowing.
- **Med Bay**: the same crack as a slab sunk 32 to the east (a level must keep clear of the walls: a 16 rim stays).
- **Captain's Locker** (secret): a door needs a rectangular opening and an opening on the tilted deck follows the
  floor, so a short level alcove (`locker_vest`, floor 24, flesh walls) stands in the deck's north-west side; its back
  is the secret alloy panel (`door:locker`, event 11) into the locker: Breach Cache (treasure 6), Luck cask, a blue
  lamp and a red vent.
- **Casks**: `hh_ichor_cask_intellect` in the Cryo Bay (event 8), `hh_ichor_cask_luck` in the locker (event 9);
  `Hesper.drinkCask`, no event title (the decoration rows' hovers name them). Each has its red light.
- **Crew Hold**: two of the four bunks torn off and lying askew (tilted blocks, `steep_floor`).
- **Hull Breach** texture share (K5: 64 % busy flesh): torn hull plates (alloy) on the long east and west walls, calm
  flesh on the two raking walls, machine plating round the Spine door, three bone ribs over the roof, two torn plates
  and a rib leaning on the walls.
- New tour cameras: engine_core, command_crack, medbay_crack, cryo_cask, locker. Paint-overs in
  output/hesper_hive/KD/paint/d03/. Decoration numbers: the casks sort before the chests, so the chests' BLV
  decoration numbers moved up by two (no test uses them; events and containers kept their numbers).
