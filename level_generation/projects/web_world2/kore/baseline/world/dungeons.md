# Kore's arrival map and dungeons: room sizes and floor plans

Lane W of the Kore baseline, 2026-12-04; revision 2 adds the arrival map (K-11) and points to `breakables.md` for
what breaks, where the party swims and where ambushes wait (K-12 to K-14). The arrival map and fourteen dungeons as rooms with sizes, with Hesper measured first so that
Kore's rooms are larger by a stated margin (ruling K-9). The numbers are in `dungeons.yml`; everything below the
heading "The arrival map and the fourteen dungeons at a glance" is written from that file by `tools/build_docs.py`, which also checks
every room against the minimums. Edit the YAML or `tools/heads/dungeons_head.md`, never this file.

All sizes are map units. The party's body is 74 across and 192 tall (`game/outdoor/OutdoorMovementController.cpp:22`),
its eye at 176. It runs 768 units a second.

## The arrival map (K-11)

The Rind is no longer an outdoor map. It is `kr_rind.blv` (R00 below), an indoor map open to the sky, built in Map
Studio like the dungeons, and it is a map of its own, not part of the Lock.

- **Why its own map.** A map has one sky. The Rind's is black with stars and held at night; the Lock's glass wall
  looks onto Firstleaf's morning. One map cannot show both. Kept apart, the Lock stays the first of fourteen
  dungeons and nothing in the other lanes' D01 changes.
- **What it holds.** The Dock with the gate ring (the Web beacon and the death point), the heated track,
  the Skylight court with the glass, the Antenna Field with the Lock's hatch under the great dish, the Drift with
  the Cold Stacks' hatch, the Rimeworks' foot with that dungeon's door, the Spill's canyon and the Thawed's pocket,
  and an overlook where the hull ends. The Cold Stacks, the Rimeworks and the Lock hang off it as three doors.
- **Sizes.** 33,536 by 26,880 over all; the courts are 8,960 by 8,192 and the Skylight court 13,312 across. From
  the gate to the glass is 11 s at a run, to any of the three doors under 35 s. No travel aid is needed.
- **The look down is easier here than outdoors.** Indoors a translucent platform is solid, walkable and drawn after
  the models behind it (`devdocs/INDOOR_TRANSLUCENT_FACES.md`), a model can light itself, and there is no far clip
  or haze to fight. The glass is eight wedge platforms over a sunk level that holds the miniature. The first pass's
  outdoor version needed a translucent structure nobody had used and a view distance of 1.6.
- **It is proven in size.** Studio's open-air maps for Xeen are larger: D7 is one room 65,280 by 45,056; XD-17's
  valley is 20,448 by 17,848 with hills from floor points.
- **A moon first, then a ship (K-16).** The Limb is on the main way. The Dock's east side and the whole east side
  of the heated track are open over a low parapet: the party arrives facing east and sees the ice run on, flush
  with the parapet's top, to a near horizon just under the eye and curve away to stars (a preset with
  `below_horizon: sky`, as Xeen's Skyroads), then walks 4,096 along that edge to the glass. The first 2,048 of the
  Limb lie level with the parapet's top on purpose: an eye 176 over the floor sees nothing of a slope that falls
  from behind a parapet 96 high once it stands more than about 200 back. A second, closer look is the optional Limb
  overlook behind an ice sheet in the Drift.
- **What was given up.** The hull curving away on every side: the other three sides are ice ridges with sky above.
- **Rules that change.** The map is listed in Kore's `openAirMaps`, so spells follow the outdoor rules there. The
  ice shelves over the leaks and the icicles over the Thawed are ordinary indoor destructibles now, not monster
  rows. Weather is the open sky's snow.

## Hesper measured

Every room of `level_generation/projects/hesper_hive/maps/d01` to `d14` was read from its `rooms.yml` (the file each
`gen.py` writes): 440 rooms and 493 openings. Niches, shelves and pens under 250,000 square units of floor are left
out. A corridor is a `path` room, or a room at most 640 wide that is at least 2.4 times as long as wide. Everything
else is a fight room. "Short side" is the room's narrowest width; "floor" is in millions of square units (1 M is a
room 1,000 by 1,000).

| Hesper | Small (D01 to D04) | Medium (D05 to D12) | Big (D13, D14) | All |
| --- | --- | --- | --- | --- |
| Fight rooms | 31 | 162 | 89 | 282 |
| Short side: quarter, median, three quarters | 512, 768, 1,037 | 576, 896, 1,240 | 704, 960, 1,248 | 616, 896, 1,248 |
| Floor: quarter, median, three quarters | 0.46, 0.69, 1.32 M | 0.39, 0.92, 2.02 M | 0.59, 1.31, 2.29 M | 0.46, 1.07, 2.00 M |
| Ceiling: quarter, median, three quarters | 384, 416, 640 | 448, 576, 768 | 512, 640, 768 | 448, 640, 768 |
| Corridors | 6 | 73 | 31 | 110 |
| Corridor width: low tenth, median, high tenth | 256, 352, 384 | 320, 400, 512 | 320, 384, 640 | 320, 400, 512 |
| Corridor ceiling, median | 416 | 384 | 448 | 432 |
| Longest corridor | 2,432 | 4,576 | 2,912 | 4,576 |
| Door width: low tenth, median, high tenth | 160, 224, 288 | 224, 256, 448 | 256, 256, 512 | 192, 256, 448 |
| Door height, median | 224 | 288 | 320 | 288 |
| Largest room per dungeon | 1,420 to 2,510 across, ceiling 448 to 992 | 2,048 to 3,840 across, ceiling 1,024 to 1,920 | 2,432 and 3,456 across, ceiling 2,816 and 2,080 | |
| Floor per dungeon | 6 to 16 M | 30 to 42 M (D05: 70 M) | 88 M | |
| Rooms per dungeon over 0.25 M | 6 to 14 | 21 to 28 (D05: 64) | 55 and 65 | |

Hesper's largest rooms, for scale: the Roost (D09) 3,072 by 4,608 with a ceiling at 1,920; the Gate Yard (D11)
3,584 by 3,072; the Brood Throne (D14) 3,456 across; the Coil Well (D10) 1,536 square and 3,584 high. Its small
dungeons end in rooms 1,236 to 2,072 across (the Alpha's Pen, the Crucible).

What reads as cramped in those numbers:

- **Corridors.** 110 of them, three in four narrower than 512, two in three longer than 1,536. A typical one is 400
  wide, 430 high and thousands of units long. The party is 74 wide, but a Thunder Lizard or a Griffin is 200 to 216
  across: one of them fills more than half of a 400 corridor.
- **Small fight rooms.** Three in ten fight rooms are at most 640 wide. Half have ceilings under 640.
- **Doors.** The median door is 256 wide and 288 high. Hesper's own notes record Hellwyrms wider than the Roost's
  doorways (`hesper_hive/lanes/PF.md`).
- **Many rooms.** A medium dungeon has 21 to 28 rooms; the floor is spread thin.

## Kore's minimums

Kore has fewer rooms, each larger. The rule used: Kore's smallest allowed is at or above the size that only the
largest quarter of Hesper's rooms reach.

| | Kore minimum | Kore's own range (from the YAML) | Hesper median | Against Hesper |
| --- | --- | --- | --- | --- |
| Corridor width | 512 | one corridor on Kore, 768 wide | 400 | 3 in 4 of Hesper's are narrower |
| Corridor ceiling | 448 | 640 | 432 | |
| Corridor length without a room | 1,536 | 1,280 | up to 4,576 | 2 in 3 of Hesper's are longer |
| Door, width by height | 384 by 384 | 384 to 768 wide | 256 by 288 | 77 in 100 of Hesper's are narrower |
| Door on the main way | 512 by 448 | 512 to 768 wide | 256 by 288 | twice the width |
| Boss door | 768 by 640 | 768 to 1,024 wide | 384 by 384 at most | |
| Side room (optional, no fight planned) | 768 short side, ceiling 448 | 1,280 to 1,792 | cages 448 by 448 by 256 | |
| Fight room, short side | 1,280 | 1,280 to 5,120, median 2,560 | 896 | 78 in 100 of Hesper's are narrower |
| Fight room, floor | 2.0 M | 3.2 to 21 M, median 8.4 M | 1.07 M | 3 in 4 of Hesper's are smaller |
| Fight room, ceiling | 640 | 768 to 4,096, median 1,280 | 640 | half of Hesper's are lower |
| Big room (two or more in every dungeon, the boss room counted) | 2,048 by 2,560, ceiling 1,280 | see the table below | one per dungeon | |
| Boss room, small dungeon | 3,072 short side, ceiling 1,536 | 3,072 to 3,584 | 1,236 to 2,510, ceiling 448 to 992 | |
| Boss room, medium dungeon | 3,584 short side, ceiling 1,792 | 3,584 to 4,096 | 2,048 to 3,840, ceiling 1,024 to 1,920 | |
| Boss room, big dungeon | 4,096 short side, ceiling 2,048 | 4,096 to 4,608 | 2,432 and 3,456 | |

Where the numbers come from:

- **Bodies.** A class is by radius, from `assets_dev/engine/data_tables/monster_descriptors.txt`: man-sized up to
  60 (Unicorn, Couatl, Wasp Warrior), large up to 120 (Thunder Lizard, Dire Wolf, Griffin), huge up to 300 (the
  dragons). Lane C has since given every Kore row its body as placed (`combat/BODIES.md`). The widest that roams
  indoors is the Pavonine Hydra, 180 by 396 (D09); then the Great Cull and the Deep Tiller, 168 across; the
  tallest is the Lamp Arborist, 69 by 346. A body needs an opening twice its radius plus 64 wide and its height
  plus 16 high.
- **Corridor 512**: two large bodies pass each other (2 times 240 is 480).
- **Door 384 by 384**: the tallest roamer needs 362 of height, so no door on Kore is lower than its tallest
  monster; 384 passes every body up to 160 in radius. **Main door 512, boss door 768 by 640**: two large bodies
  abreast; the widest roamer with 170 to spare on each side. D09 to D12 and D14 hold bodies over 120 in radius, so
  every opening on their main way is at least 768 by 640.
- **Checked per dungeon.** `dungeons.yml` carries each dungeon's largest roamer (`roamer`), and the build refuses an
  opening that it cannot pass. All twenty bosses are confined to their rooms (lane C), so no door is sized for a
  boss.
- **Fight room 1,280**: seventeen party widths. A large monster can circle the party, and the party can back away
  for 1.7 seconds at a run before it meets a wall. Hesper's median room gives 1.2 seconds.
- **Ceiling 640 and up**: a flyer 220 tall has room over a man's head; the big rooms' 1,280 lets the engine's
  missiles arc and lets a Pruner flight hang above reach.
- **Boss rooms**: 3,072 gives four seconds of running wall to wall. Each has cover (pillars, tanks, banks) at
  least 1,024 from the middle.

The cost is honest floor area. A small Kore dungeon has 26 to 30 M of floor against Hesper's 6 to 16 M; a medium
one 45 to 63 M against 30 to 42 M; a big one 64 to 88 M against 88 M. Room counts fall from 21 to 28 per medium
dungeon to 6 to 8. Baked lighting and texture laying grow with wall and floor area, not with room count, so the
build cost per dungeon is about Hesper's.

## Rooms that read as corridors in the concept

The deciders flagged five room names. Each is now a hall, and one more was found.

| Concept name | Dungeon | Baseline room | Size |
| --- | --- | --- | --- |
| Honey galleries | D05 | Honey hall | 3,840 by 2,816: three honey channels across one floor |
| Chute maze | D08 | Chute hall | 3,072 square: nine columns, lanes 640 wide |
| Warm tunnels | D10 | First and Second warm cellar | 2,304 square each, joined by an arch 768 wide |
| Spore galleries | D10 | Spore hall | 3,072 square |
| Belt galleries | D12 | Belt hall | 5,120 by 3,072: three belts side by side |
| Fern tunnel | D04 | Fern house | 1,536 by 4,096 |
| Entrance slit | D05 | Entrance cleft | 1,024 wide and 1,280 tall |

Kore's fourteen dungeons hold one corridor between them (the Lamp gallery of D14). Rooms join through door necks
128 to 512 deep, never through passages.

## Light, view rooms and the lamp (revision 4)

Placing 63 cameras for the intended views (`kore/views/`) found what the room notes left open. What was settled:

- **One lamp, over the Season Lock wall.** It hangs in its dock (Midsummer's Lamp Room, D14) high over the Lock wall
  above the gate (cell 90 on both decks). Firstleaf, west of the wall, sees it due east at 40 degrees (morning);
  Lastleaf, east of the wall, due west at 30 degrees (late afternoon). The Sun Rail is its track: it runs south
  along the top of the Lock wall from the tower beside the gate (Lastleaf's cell 27.5, 68.5) to the dock, and both
  decks see it as the line painted low over the wall (lane T's `kr_ring_ribs`).
- **D13 is laid along the rail.** Its map's east is the ship's south: the Lock wall's miniature runs under the
  gantries' glass strip, Firstleaf below on the right, Lastleaf on the left, and the lamp is ahead (due east in the
  map), 15 degrees up, in a preset of its own held at noon (`kr_sun_rail`). Past the decks' south walls the Lamp
  approach runs on over open sky toward it.
- **D14 is the dock.** Its open rooms have no sun (`kr_midsummer`): the lamp is the sphere in the Lamp Room, its
  centre 960 over the floor. The bridge looks south along the Lock wall through panes that reach the floor.
- **Other skies.** D06's crown takes `kr_first_crown`, Firstleaf's morning with the lamp at 4 degrees, so the lamp
  is level with the eye as the set piece says. D12's cab takes `kr_last_cab`, Lastleaf's afternoon with the lamp
  turned to the map's east, where its windows are: the cab is at the Combine's front over the reel, which faces
  the road from the Lock and so the lamp.
- **View rooms.** A deck miniature lies with its deck's north at the map's north (Firstleaf west of the wall,
  Lastleaf east), except D13's. Every copy lights itself, with the land outside its walls flattened, and D06's copy
  has no First Tree (`ENGINE_WORK.md` W-3). A view room keeps true what lies left, right, ahead and below and where
  the lamp is; distances are scaled to fit the room.
- **Glass you look down through starts low.** D01's window has a sill of 64 and D14's panes reach the floor: from an
  eye at 176 a sill above the eye shows only sky, which only D12's cab wants.

Where a room's note names no light, it is lit as its tile set (lane T's glowing faces, lane P's lamps):

| Tile set | Light in a room without sky |
| --- | --- |
| Rime Alloy | cyan trim strips, the glow of grating, drawers and coolant; small cyan lamps at hatches |
| Glasshouse | daylight through the glass roofs; in D09, green-gold light through ceiling grates, rippling |
| Heartwood | amber sap windows and seams in the bark |
| Comb | capped cells lit from behind |
| Granary | a band of slatted vents high in the walls glowing with amber daylight, and small cyan signal lamps beside the doors |
| Rot | clusters of glowing caps on the walls and on the cap pillars |
| Sunworks | glowing gold seams in the floors and walls, small cyan signal lamps; light leaking at the seams of a sky panel's back |

## Can Map Studio build it?

`devdocs/map_studio/HANDOFF.md` is dated 2026-11-15 and behind the code, so this was checked against the schemas in
`openyamm-studio/schema/`, the engine and what Hesper's `gen.py` scripts already build.

| Kore needs | State | Where it is shown |
| --- | --- | --- |
| Rectangular, eight-, six- and twelve-sided rooms | exists | `outline`; `maps/common.py` `ngon`; Hesper D01, D05, D14 |
| Rooms up to 5,632 by 4,608 with ceilings to 4,096 | exists | no size limit is stated; Hesper built 3,072 by 4,608 by 1,920 and a well 3,584 high, and their playtests pass (`lanes/V-D1.md`, `lanes/VD3.md`) |
| Domes, ridged glass roofs | exists | `ceiling_levels` with `top_scale` or `top_outline` (convex) |
| Decks, bridges and ramps inside a tall room | exists | `platforms` with `base` (floating) and `thickness` (a hanging ramp); Hesper D10, D12 |
| Ramps up a round wall | exists | `path` rooms with heights; D10 builds its ramps as seven straight `path` rooms, because an opening needs a straight wall |
| Lifts | exists, longer than tried | `lifts`; D13's travels 1,536; Kore's travel 3,072 |
| Sliding walls and floors | exists | `movers` with `travel`; a mover stays inside one room; one that travels more than 1,024 is lit per vertex, not baked |
| Ladders | exists | `objects.yml` `ladders`; monsters never climb |
| Open sky | exists | a surface with `sky: true` and `open_sky` in `atmosphere.yml`; Hesper D05 and D10 to D14 |
| Glass walls and panes with rooms behind them | exists | `translucent` on a surface; the pane stays solid and the rooms behind are drawn (`devdocs/INDOOR_TRANSLUCENT_FACES.md`) |
| Glass floors over a view | to prove | a translucent platform is solid and walkable and the models under it show through (`devdocs/INDOOR_TRANSLUCENT_FACES.md`); nobody has built the pair |
| Open courts and view rooms 8,000 to 16,000 across | exists | Xeen's D7 is one Studio room 65,280 by 45,056; XD-17's valley is 20,448 by 17,848 |
| See-through water, slowing honey | exists | `liquids.yml` `opacity` and `wade_speed`, indoor faces only |
| Water to swim and dive in | exists | `objects.yml` `water` volumes (`breakables.md`, K-13) |
| A water level that falls or rises | Studio work | the engine moves a volume's surface with a door mover; Studio's `water` cannot say so (ENGINE_WORK.md W-7) |
| A slab that breaks under monsters, a wall that bursts, cells that open | exists, the first untried as a pair | `breakables.md`, K-14 |
| Mist, also on a timer | exists | `mist` in `atmosphere.yml`, `evt.SetMist`; it scales all of a map's mist together and is not saved |
| Things that break | exists | platforms, panels, doors and decorations; the party's blows, missiles and blasts break them, monsters do not |
| Wheels, drums and rings that keep turning | Studio work | the engine spins movers and lets them push; Studio writes only a turn by degrees and lets nothing ride (ENGINE_WORK.md W-6) |
| Hazards with damage | map Lua | movers and water deal no damage; Hesper's hazards are a timer that polls the party's place |
| Events on a deck's top | map Lua | step events do not fire on floating platforms (Hesper D09): poll the party's place |
| Falls from decks stopped | exists | parapets and unseen walls (`visible: false`), Hesper's H-113 |

Limits to keep: at most 20 corners on a drawn face, 7,000 outlines a map (Hesper's D13 first built with 7,365),
65,535 faces. Kore's dungeons have a tenth of D13's rooms and are far inside all three.

Ruling K-27 moves the proofs into a slice 0 of two throwaway maps (`SLICE_0.md`). Four things must be proven there before the real maps copy them: a lift that travels 3,072 (D01), a glass
wall onto a view room (D01), a walk across glass over a miniature (the Skylight on the arrival map, then D13), and
a ceiling slab that breaks under hidden monsters (D01's Decon vestibule). If the view fails, D01's glass wall
takes a painted panel and D06, D13 and D14 keep their rooms with sky only. If the slab fails, ceiling drops become
wall bursts.

## The arrival map and the fourteen dungeons at a glance

Generated from `dungeons.yml`. Floor is the walkable floor of the listed rooms (views left out), in millions of square units. Hesper's dungeons of the same class are in the table above. R00 is the arrival map, open to the sky (size A).

| Dungeon | Size | Rooms | Big rooms (floor, ceiling) | Boss room (floor, ceiling) | Floor | Smallest fight room | Narrowest door |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R00 The Rind | A | 10 | The Dock 6,144 x 4,096, 2,048; Skylight court 13,312 x 13,312, 2,560; Antenna Field 8,960 x 8,192, 2,560; The Drift 8,960 x 8,192, 2,560; Rimeworks foot 9,216 x 4,608, 2,560 | The Thawed's pocket 3,584 x 3,584, 2,560 | 383.2 M | The Thawed's pocket 3,584 x 3,584 | 768 x 640 |
| D01 The Lock | S | 6 | Window gallery 2,048 x 3,072, 1,280 | Pressure hall 3,328 x 3,328, 1,536 | 26.1 M | Decon vestibule 1,792 x 2,304 | 512 x 448 |
| D02 The Cold Stacks | M | 8 | Index hall 3,072 x 2,560, 1,280; Tube gallery 4,096 x 2,048, 1,536 | The Archivist's stack 3,840 x 3,584, 1,792 | 44.6 M | Manifest console 1,792 x 1,792 | 384 x 384 |
| D03 The Rimeworks | M | 6 | Coolant gallery 4,608 x 2,304, 1,280; Pump hall 3,072 x 3,072, 1,536 | Fin crown 4,096 x 3,584, 2,048 | 45.2 M | Pump hall 3,072 x 3,072 | 512 x 448 |
| D04 The Glasshouse | M | 6 | Palm house 5,120 x 2,560, 2,048; Orchid house 2,560 x 2,560, 1,280 | Stove house 3,840 x 3,840, 1,792 | 46.1 M | Lily tank 2,304 x 2,048 | 512 x 448 |
| D05 The Apiary | M | 6 | Honey hall 3,840 x 2,816, 1,280; The dance floor 3,584 x 3,584, 1,536 | Royal cell 4,096 x 4,736, 1,792 | 52.4 M | Brood comb 2,816 x 2,816 | 512 x 448 |
| D06 Heartwood | L | 9 | The Hollow 3,072 x 3,072, 4,096; Sap cistern 2,560 x 2,560, 1,280; Bough hall 4,096 x 2,560, 1,280 | The crown 4,608 x 4,608, 2,560 | 63.8 M | Sap cistern 2,560 x 2,560 | 512 x 448 |
| D07 The Aviary (optional) | S | 5 | Lower perches 5,120 x 5,120, 3,840 | The nest 3,072 x 3,072, 1,536 | 30.0 M | The nest 3,072 x 3,072 | 512 x 448 |
| D08 The Granary | M | 6 | Silo floor 3,072 x 3,072, 2,560; Chute hall 3,072 x 3,072, 1,280; Dust loft 2,560 x 3,584, 1,280 | Mill room 3,840 x 3,840, 1,792 | 47.4 M | Silo floor 3,072 x 3,072 | 512 x 448 |
| D09 The Sunken Terraces | M | 8 | First cistern 4,096 x 3,072, 1,280; Second cistern 3,072 x 3,072, 1,280 | The deep cistern 4,096 x 4,096, 1,792 | 63.4 M | Root siphon 3,072 x 1,792 | 768 x 640 |
| D10 The Rot | M | 7 | Mycelium veils 3,840 x 2,560, 1,280; Spore hall 3,072 x 3,072, 1,280; The Cull pit 3,584 x 3,584, 2,048 | Glowcap cathedral 5,120 x 3,584, 2,304 | 60.9 M | First warm cellar 2,304 x 2,304 | 512 x 448 |
| D11 The Byre (optional) | S | 4 | Stall rows 4,096 x 2,560, 1,280 | The pen 3,584 x 3,584, 1,536 | 26.4 M | The pen 3,584 x 3,584 | 512 x 448 |
| D12 The Threshing Hall | L | 8 | Intake throat 3,072 x 2,560, 1,536; Belt hall 5,120 x 3,072, 1,280; Threshing drum 3,072 x 3,584, 2,048; Sieve decks 4,096 x 3,072, 1,280; Tiller hangar 4,096 x 3,072, 1,536 | Driver's cab 4,096 x 4,608, 2,048 | 88.4 M | Chaff pit 2,560 x 2,560 | 512 x 448 |
| D13 The Sun Rail | M | 7 | Rail gantries 6,144 x 2,048, 2,560; Heliostat array 3,584 x 3,584, 2,560 | Lamp approach 4,608 x 3,840, 2,560 | 55.7 M | Sky hatch 2,048 x 2,048 | 512 x 448 |
| D14 Midsummer | L | 8 | The Lamp Room 3,584 x 3,584, 2,304; Calendar hall 4,608 x 4,608, 2,560 | The bridge 5,632 x 4,608, 2,560 | 80.7 M | Winter ring 2,560 x 3,072 | 768 x 640 |

Across the fourteen: 49 fight and big rooms, short side 1,280 to 5,120 (median 2,560), floor 3.2 M to 21.1 M (median 8.4 M), ceiling 768 to 4,096 (median 1,280). Boss rooms: short side 3,072 to 4,608. Corridors: 1.

## Dungeon by dungeon

In the plans one character is 256 units east to west and one line is 512 north to south; north is up. A number is a room of the table under the plan, a star marks the boss room, dotted outlines are decks inside a taller room, and a dotted box with a letter is a vault or cell of `breakables.md` (a for the map's first, b for its second). Views (the rooms behind glass) are left out of the plans.

### R00 The Rind (A, Rime Alloy)

`kr_rind.blv`. Door: the Web of Worlds: the gate ring in the Dock; leads on to kr_d01.blv (the Lock), kr_d02.blv (the Cold Stacks), kr_d03.blv (the Rimeworks). Sized for the large body class. Boss: The Thawed (marked hunt).

```text
                                            +-----------------------------------+
                                            |                                   |
           +-------------+                  |                                   |
           |             |                  |                                   |
           |             |+----------------+|                 8                 |
           |     10*     ||       9        ||                                   |
           |             |+----------------+|                                   |
           |             |                  |                                   |
           |             |                  |                                   |
           +-------------+                  +-----------------------------------+
                                    +---------------------------------------------------+
                                    |                                                   |
                                    |                                                   |
                                    |                                                   |
+----------------------------------+|       .....................................       |+----------------------------------+
|                                  ||       :                                   :       ||                                  |
|                                  ||       :                                   :       ||                                  |
|                                  ||       :                                   :       ||                                  |
|                                  ||       :                                   :       ||                                  |
|                                  ||       :                                   :       ||                                  |
|                                  ||       :                                   :       ||                                  |+-----+
|                                  ||       :                                   :       ||                                  ||     |
|                6                 ||       :                                   :       ||                7                 || 11  |
|                                  ||       :                 4                 :       ||                                  ||     |
|                                  ||       :                                   :       ||                                  |+-----+
|                                  ||       :                                   :       ||                                  |
|                                  ||       :                                   :       ||                                  |
|                                  ||       :                                   :       ||                                  |
|                                  ||       :                                   :       ||                                  |
|                                  ||       :                                   :       ||                                  |
+----------------------------------+|       :                                   :       |+----------------------------------+
                                    |       :                                   :       |
                                    |       .....................................       |
                                    |                                                   |
                                    |                                                   |
                                    | 3                                                 |
                                    +-----------------------------+-------+-------------+
                                                                  |       |
                                                                  |       |
                                                                  |       |
                                                                  |   2   |
                                                                  |       |
                                                                  |       |
                                                                  |       |
                                                  +---------------+-------+
                                                  |                       |
                                                  |                       |
                                                  |                       |
                                                  |           1           |
                                                  |                       |
                                                  |                       |
                                                  |                       |
                                                  +-----------------------+

```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | The Dock | open court | 6,144 x 4,096 | -384 | 2,048 | The gate ring on a pad in the middle; gantry walls on the south and west. The east side is open over a parapet 96 high (with an unseen wall above it): the Limb, whose ice runs on flush with the parapet's top. The party arrives facing east, so the first thing seen is ice running to a near horizon and curving away to stars. Quiet. The Web beacon and the death point are here. |
| 2 | Heated track | open way | 2,048 x 4,096 | -384 | 2,048 | 2,048 wide, rising 384 to the Skylight's rim, along the hull's edge: its east side is the same parapet over the Limb for all its 4,096. Free of ice. The first leak on its west side, with its ice shelf hanging over it from the ridge, in plain view. |
| 3 | Skylight court | open court | 13,312 x 13,312, round | 0 | 2,560 | 13,312 across. A rim walk 2,048 wide round the glass. Where the track meets the rim is the first sight of the glow, a quiet spot: from the rim walk the steepest line through the glass is about 9 degrees, so the miniature's light shows on the glass and the well's far wall, and the model itself only from the glass. |
| 4 | The Great Skylight | platform | 9,216 x 9,216, round | 0 | 2,560 | Clear glass 9,216 across (the Rime Alloy set's glass face), flush with the rim: eight translucent wedge platforms the party walks on. Nothing is placed on it. The look down is taken standing on it, and Look Down completes when the party steps onto it. |
| 5 | The well (view) | view | 9,216 x 9,216, round | -1,792 | 1,792 | A sunk level under the glass, 1,792 deep, holding the Firstleaf miniature at 0.135 (9,216 across: the 180 deck, K-33), its north to the map's north, lighting itself (W-3), with a thin mist layer as cloud. |
| 6 | Antenna Field | open court | 8,960 x 8,192 | 0 | 2,560 | Twenty-four masts 1,536 to 3,072 tall and the great dish, 4,096 across, at the west end. The Lock's hatch is under the dish. Six ice blisters off the cleared way: domes of clear ice on the floor, 768 across and 320 high, each with a Rime Walker inside. No pits: a freed walker walks out. |
| 7 | The Drift | open court | 8,960 x 8,192 | -256 | 2,560 | Blue ice 256 under the rim. Fourteen ejected canisters half sunk in it: eight hold loot, numbered 1 to 8 from the west, and six hold stock. Loot canisters 6 and 7 are cased in ice. The Cold Stacks' hatch at the east end. |
| 8 | Rimeworks foot | open court | 9,216 x 4,608 | 0 | 2,560 | Ice ridges 2,560 high, as the other courts'. Three radiator fins 5,120 tall, twice the ridges, glowing along their edges, stand across the court at x -3,072, 0 and 3,072, their feet on the line y 10,000; three more stand behind the north ridge and show over it. The Rimeworks' door is in the middle fin's foot, facing south. |
| 9 | Spill canyon | open way | 4,352 x 1,024 | -256 | 2,048 | An ice canyon 1,024 wide under the frozen river's arch. |
| 10 | The Thawed's pocket | boss room | 3,584 x 3,584, round | -256 | 2,560 | 3,584 across, roofed: a vault of clear river ice at 2,560 (the frozen river of the canyon runs on over it), laid translucent over sky faces, so starlight and the aurora show through. A meltwater pool 2,560 across and 768 deep with three ice floes 512 across, 48 above the water. Six icicles hang from the vault, their tips 640 over the water. A sunk canister on the pool's bed. The far wall holds the hollow the Thawed was frozen in; one cold glow in the vault. |
| 11 | The Limb overlook | side | 1,536 x 2,048 | -256 | 1,024 | Optional. A ledge through a gap in the ridge where the hull ends: stars below the parapet. A canister. |
| 12 | The Limb (view) | view | 6,144 x 8,192 | -2,432 | 4,480 | Nobody enters. The hull beyond the parapet: ice 6,144 wide and 8,192 long. Its first 2,048 east of the parapet lie flush with the parapet's top (-288 beside the Dock, rising with the track to 96 at its north end), so the parapet is the ice's own lip; then the ice curves down to its far edge at -2,432, and past it open sky with stars below the horizon. From anywhere in the Dock and along the track the ice runs to a near horizon just under the eye and curves away to stars (K-16). |

Openings (width x height): 1 to 2 open arch 2048 x 1024; 2 to 3 open arch 2048 x 1024; 3 to 4 bridge 9216 x 2560; 4 to 5 glass 9216 x 1792; 3 to 6 open arch 2048 x 1024; 3 to 7 open arch 2048 x 1024; 3 to 8 open arch 2048 x 1024; 8 to 9 open arch 1024 x 1024; 9 to 10 open arch 1024 x 1024; 7 to 11 open arch 768 x 640; 1 to 12 glass 4096 x 1952; 2 to 12 glass 4096 x 1952.

Set piece: A moon first, then a ship. The party arrives looking over the Limb, where the ice curves away into stars. Then the look down: the party walks out onto glass with a spring valley under its feet and a black sky over its head.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Open-sky courts this large | exists | Studio's open-air BLVs for Xeen: D7 Skyroads is one room 65,280 by 45,056; XD-17's valley is 20,448 by 17,848 (devdocs/xeen/briefs/xd17/L4) |
| Glass to walk on over the miniature | to prove in slice 1 | a translucent platform is solid and walkable, and decoration models in a pit below it show through (devdocs/INDOOR_TRANSLUCENT_FACES.md). Nobody has built this pair yet: ENGINE_WORK.md W-3 |
| A miniature that lights itself | exists | model materials have an emissive factor and texture (game/shaders/fs_model.sc) |
| Black sky, and stars under the Limb | exists | `open_sky` with a preset that has `below_horizon: sky` (Xeen's xeen_skyroads); the Limb is a room of sky surfaces beyond an open side, with a sloping floor (`floor_points`); the aurora is the theme's `rim_glow` |
| An open side nobody falls from | exists | a parapet and an unseen wall (`visible: false`), Hesper's H-113 |
| Held night | engine work | ENGINE_WORK.md W-1, on the indoor runtime |
| Falling air-snow | exists | `open_sky.weather: snow` (devdocs/INDOOR_OPEN_SKY.md, Weather) |
| Outdoor spell rules | exists | `openAirMaps: [kr_rind.blv]` in Kore's world.yml |
| A pool to dive in | exists | objects.yml `water` (a volume with `top` and `bottom`) |
| Leaks that throw the party | map Lua | `evt.Jump` and `evt.PushParty` work indoors (game/indoor/IndoorWorldRuntime.cpp:16699); MM9's knockbacks use them |

Boss room: The Thawed's pocket, clear floor 3,584 x 3,584, ceiling 2,560. A pool 2,560 across and 768 deep, three ice floes, a shore 512 wide all round, six icicles overhead.

### D01 The Lock (S, Rime Alloy)

`kr_d01.blv`. Door: kr_rind.blv, the hatch under the great dish in the Antenna Field; leads on to kr_firstleaf.odm Arrival Terrace cell (30, 78). Sized for the large body class. Boss: The Hatch Warden.

Largest roaming body (lane C, `combat/BODIES.md`): Glass Widow (80 x 126). With the tallest body of the dungeon it needs an opening 224 x 336; the narrowest opening a monster can use here is 512 wide and the lowest 448 high. The boss stays in its room.

```text
              +------------+       +-------+
      +------+|            |       |       |
+----+|      ||            |+-----+|       |
| 1  ||  2   ||    3*      ||  4  ||   5   |
+----+|      ||            ||     ||       |
      |      ||            |+-----+|       |
      +......++------------+       +-------+
       : a  :                        +---+
       ......                        | 7 |
                                     +---+
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Outer hatch | entry | 1,280 x 1,280 | 0 | 512 | Frosted airlock. No arrival text of its own: the Lantern's line has the first six seconds. The ship's voice first speaks in the next room. |
| 2 | Decon vestibule | fight | 1,792 x 2,304 | 0 | 768 | Three bars of scan light slide along the room (sliding movers with glow faces). They do no damage; the voice names the party a specimen. First Pruner flight. |
| 3 | Pressure hall | boss room | 3,328 x 3,328 | 0 | 1,536 | Boss room. A ceiling rail runs east-west at 1,280, its ends 2,560 apart; the floor under each end is clear for a turret's mast. Four pressure tanks 256 across, off the rail's line, give cover. Six icicles overhead (destructibles, 40). The east hatch opens when both turrets are down. |
| 4 | Lift shaft | shaft | 1,536 x 1,536, eight-sided | -3,072 (climbs 3,072) | 3,584 | Lift platform 1,024 across, travel 3,072 at speed 256 (12 s). Upper half frost and cyan light, lower half moss and warm light. |
| 5 | Window gallery | big | 2,048 x 3,072 | -3,072 | 1,280 | No fight. The east wall is one glass wall 2,560 wide of the Rime Alloy set's clear glass, from a sill 64 over the floor to 1,152: the eye (176) looks down through it, so the valley under glass is seen, not only sky. Warm light and moss, as the lift's lower half. |
| 6 | The valley (view) | view | 16,384 x 16,384 | -4,608 | 6,144 | Open sky (Firstleaf's preset) round the Firstleaf miniature at 1:4.5 (15,132 across; K-33), centred in the room, its north to the map's north, seen from the wall's height. The model's land beyond the walls is flattened to the walls' foot (W-3), so its west wall (top 570 under the gallery's eye, 1,430 out) is the nearest thing in view and the valley shows past it from about 20 cells in, as from the terrace. |
| 7 | Terrace door | entry | 1,024 x 1,024 | -3,072 | 512 | Exit to the Arrival Terrace. The real valley is outside this door. |

Openings (width x height): 1 to 2 door 512 x 448; 2 to 3 boss door 768 x 640; 3 to 4 boss door 768 x 640; 4 to 5 lift 512 x 448; 5 to 6 glass 2560 x 1088; 5 to 7 door 512 x 448.

Set piece: The lift ride: frost turns to moss on the way down, and the doors open on a glass wall over the valley.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Lift, travel 3,072 | exists | Studio `lifts`; Hesper D13 `lift:sinew` travels 1,536 at speed 256. Twice that travel is untested: check in slice 1 |
| Glass wall onto a vista room | to prove in slice 1 | translucent surface set in an opening: devdocs/INDOOR_TRANSLUCENT_FACES.md (rooms behind a pane are drawn). ENGINE_WORK.md W-3 |
| Sliding scan bars | exists | Studio `movers` with `travel` and `auto_return_seconds` |
| Open sky with a held hour | engine work | ENGINE_WORK.md W-1 |

Boss room: Pressure hall, clear floor 3,328 x 3,328, ceiling 1,536. Ceiling rail at 1,280 (a beam) with two clear floor spots under its ends, 2,560 apart; four tanks for cover; six icicles; gate east.

### D02 The Cold Stacks (M, Rime Alloy)

`kr_d02.blv`. Door: kr_rind.blv, the hatch at the east end of the Drift. Sized for the large body class. Boss: The Archivist.

Largest roaming body (lane C, `combat/BODIES.md`): Rime Colossus (91 x 286). With the tallest body of the dungeon it needs an opening 246 x 336; the narrowest opening a monster can use here is 384 wide and the lowest 384 high. The boss stays in its room.

```text
                                                .......
                                                :  a  :
      +-----------++---------------++---------+ .......
+----+|           ||               ||         |+------+
| 1  ||     2     ||       3       ||    4    ||  7   |
|    ||           ||               ||         ||      |
+----+|           |+---------------+|         |+------+
      +-----------+    +-----+      +---------+-----------+
                +-----+|  5  |             |              |
                |  6  ||     |             |              |
                +-----++-----+             |     8*       |
                                           |              |
                                           |              |
                                           |              |
                                           +--------------+

```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hatch | entry | 1,280 x 1,280 | 0 | 512 | Frosted hatch room. |
| 2 | Index hall | big | 3,072 x 2,560 | 0 | 1,280 | Six index towers 384 square in two rows, 1,024 apart. Drawer walls to the ceiling. |
| 3 | Tube gallery | big | 4,096 x 2,048 | 0 | 1,536 | Twelve specimen tubes on plinths along both walls, 640 apart; the clear floor between the rows is 1,280 wide. Tubes break (loot or the specimen). |
| 4 | Thaw bay | fight | 2,560 x 2,560, eight-sided | 0 | 1,280 | Set piece. The centre tube, 512 across, cracks during the fight and the first griffin comes out. Height for a flyer. |
| 5 | The tall drawers | side | 1,536 x 1,536 | 0 | 896 | Optional (K-6). Drawers 256 wide and 640 high. A click answers 'sealed' at once. One line from the Lantern. |
| 6 | Pest file | side | 1,536 x 1,280 | 0 | 640 | Optional. One bank of drawers in oxblood red, sealed. A chest. |
| 7 | Manifest console | fight | 1,792 x 1,792 | 0 | 768 | The console completes Read the Manifest. A light guard. |
| 8 | The Archivist's stack | boss room | 3,840 x 3,584 | 0 | 1,792 | Boss room. Four shelf walls 1,536 long, 256 thick and 768 high slide 1,024 between two places; with every wall in, the lanes are still 768 wide. Four drawer banks in the long walls, each with an index lamp (a destructible, 400). |

Openings (width x height): 1 to 2 door 512 x 448; 2 to 3 open arch 768 x 640; 3 to 4 open arch 768 x 640; 3 to 5 door 384 x 384; 5 to 6 door 384 x 384; 4 to 7 door 512 x 448; 7 to 8 boss door 768 x 640.

Set piece: A tube cracks in the middle of a fight and the first griffin comes out of it.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Breakable tubes | exists | decoration destructibles with `on_destroyed`: devdocs/INDOOR_DESTRUCTIBLES.md |
| Sliding shelf walls | exists | Studio `movers`; Hesper D05 `mover:pyre_gate` is 768 x 48 x 1,088 and travels 1,104. A mover stays inside one room |
| Glass tubes | exists | translucent surfaces: devdocs/INDOOR_TRANSLUCENT_FACES.md |

Boss room: The Archivist's stack, clear floor 3,840 x 3,584, ceiling 1,792. Four sliding shelf walls moved by the boss's script, a ceiling rail with the Archivist fixed under its east end, four drawer banks with an index lamp each (destructibles, 400).

### D03 The Rimeworks (M, Rime Alloy)

`kr_d03.blv`. Door: kr_rind.blv, the middle fin at the Rimeworks' foot. Sized for the large body class. Boss: The Winter Warden.

Largest roaming body (lane C, `combat/BODIES.md`): Rime Colossus (91 x 286). With the tallest body of the dungeon it needs an opening 246 x 336; the narrowest opening a monster can use here is 512 wide and the lowest 448 high. The boss stays in its room.

```text
                                      +---------------+
                           +---------+|               |
                           |         ||               |
                      .....|    5    ||      6*       |
                      : a :|         ||               |
                      .....|         ||               |
                           +---------+|               |
                          +-----------+---------------+
+-----++-----------------+|           |
|  1  ||                 ||           |
|     ||        2        ||     3     |
+-----+|                 ||           |
       +-----------------+|           |
                          +-+-------+-+
                            |       |
                            |   4   |
                            |       |
                            +-------+
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fin root | entry | 1,536 x 1,536 | 0 | 640 | Inside the foot of a radiator fin. |
| 2 | Coolant gallery | big | 4,608 x 2,304 | 0 | 1,280 | A grating floor 2,304 wide over cyan light. Two coolant channels 384 wide cross it from wall to wall, centred at x 3,328 and 4,864, under bridges 768 wide on the way. D03-1's two hatch plates lie between the channels, one each side of the way. Coolant pipes behind glass along both walls. The channels are the hazard, not the way. |
| 3 | Pump hall | big | 3,072 x 3,072, eight-sided | 0 | 1,536 | Four impellers turn in recesses in the four diagonal walls; the four straight walls hold the openings (west arch from the gallery, north arch to the Vane stair, south door to the Cold room; the east wall plain). A pump column 768 across stands in the middle in a moat of coolant. |
| 4 | Cold room | side | 1,792 x 1,792 | 0 | 768 | Optional. Cold damage while inside (environment.yml cold_room). A chest. |
| 5 | Vane stair | shaft | 2,560 x 2,560 | 0 (climbs 3,072) | 3,840 | Set piece. Three landings 1,280 by 1,024: at 0 on the floor by the south arch, at 1,536 on the west side and at 3,072 by the gate to the Fin crown, high in the east wall. Ramps 640 wide wind up round the walls between them, and one ladder up the north wall is the short cut. The east wall is ice with the aurora behind it, the shaft's light. On the west wall beside the second landing an ice panel 1,280 wide and 640 high holds a giant frozen with one fist raised: the face of D03-2's vault, its middle 768 the leaf that breaks. |
| 6 | Fin crown | boss room | 4,096 x 3,584 | 3,072 | 2,048 | Boss room, open to the black sky. Four coolant couplings near the corners. A parapet and unseen walls stop a fall. |

Openings (width x height): 1 to 2 door 512 x 448; 2 to 3 open arch 768 x 640; 3 to 4 door 512 x 448; 3 to 5 open arch 768 x 640; 5 to 6 boss door 768 x 640.

Set piece: The climb up the fin beside a wall of ice with the aurora moving behind it, and a boss fight under the open sky.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Indoor open sky, held at night | engine work | devdocs/INDOOR_OPEN_SKY.md; the held hour is ENGINE_WORK.md W-1 |
| Ice wall | exists | translucent surface over a sky face |
| Turning impellers | Studio work | the engine spins movers (devdocs/INDOOR_ROTATING_MOVERS_AND_LADDERS.md); Studio writes only turns by degrees. ENGINE_WORK.md W-6 |
| Coolant that hurts | map Lua | liquid faces and a 2 s position poll, as Hesper's D10 ichor |
| Breakable couplings | exists | destructible platforms or decorations |
| Ladder | exists | objects.yml `ladders`; Hesper D07 |

Boss room: Fin crown, clear floor 4,096 x 3,584, ceiling 2,048. Four couplings to break (destructibles, 600 each), open sky, parapet.

### D04 The Glasshouse (M, Glasshouse)

`kr_d04.blv`. Door: kr_firstleaf.odm cell (45, 40). Sized for the large body class. Boss: The Pale Lady.

Largest roaming body (lane C, `combat/BODIES.md`): Ghost Mantis (72 x 240). With the tallest body of the dungeon it needs an opening 208 x 256; the narrowest opening a monster can use here is 512 wide and the lowest 448 high. The boss stays in its room.

```text
                                               +--------------+
        +-------------------+       +---------+|              |
+------+|                   |+-----+|         ||              |
|      ||         2         ||     ||    4    ||              |
|  1   ||                   ||     ||         ||     6*       |
|      ||                   ||     ||         ||              |
+------++-------------------+|  3  |+---------+|              |
                   +--------+|     |.....      |              |
                   |        ||     |: a :      +--------------+
                   |   5    ||     |:   :
                   |        |+-----+.....
                   +--------+
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Potting hall | entry | 1,792 x 1,792 | 0 | 640 | Benches and stacked pots. A light first fight. |
| 2 | Palm house | big | 5,120 x 2,560 | 0 | 2,048 | Set piece. A glass nave with the sky above, ridge at 2,048. Raised beds 64 high as islands. Mist to the knee every minute. |
| 3 | Fern house | fight | 1,536 x 4,096 | 0 | 896 | The concept's Fern tunnel, widened to 1,536. Snapdragons root along both walls; the middle 768 stays clear. |
| 4 | Orchid house | big | 2,560 x 2,560 | 0 | 1,280 | Tiered benches round a sunk floor. |
| 5 | Lily tank | fight | 2,304 x 2,048 | 0 | 1,024 | Optional loop. A see-through pool 1,536 square and 512 deep; its rim is 48 over the water and a ramp leaves it. A chest on the bed: the first short dive. A koi serpent. |
| 6 | Stove house | boss room | 3,840 x 3,840, eight-sided | 0 | 1,792 | Boss room under a glass dome. Four banks of white orchids 768 across, 1,280 from the centre on the diagonals (north-east, south-east, south-west, north-west), so the gate's axis stays clear. |

Openings (width x height): 1 to 2 door 512 x 448; 2 to 3 open arch 768 x 640; 2 to 5 door 512 x 448; 5 to 3 door 512 x 448; 3 to 4 open arch 768 x 640; 4 to 6 boss door 768 x 640.

Set piece: Every minute the spray pipes fill the Palm house with mist to the knee, and the mantises move.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Glass roofs with the sky above | exists | sky faces behind translucent ribs: devdocs/INDOOR_OPEN_SKY.md |
| Mist on a timer | exists | atmosphere.yml `mist` and `evt.SetMist(amount, seconds)` from a timer event: devdocs/MIST.md. It scales all the map's mist at once, so mist is placed only in the Palm house |
| See-through pool | exists | liquids.yml `opacity` below 1, indoor faces |
| Held morning sky | engine work | ENGINE_WORK.md W-1 |

Boss room: Stove house, clear floor 3,840 x 3,840, ceiling 1,792. Four orchid banks to hide in (decoration destructibles, 400 each, with a sway clip), glass dome.

### D05 The Apiary (M, Comb)

`kr_d05.blv`. Door: kr_firstleaf.odm cell (128, 42.5). Sized for the large body class. Boss: The Comb Queen.

Largest roaming body (lane C, `combat/BODIES.md`): Sower (70 x 170). With the tallest body of the dungeon it needs an opening 204 x 336; the narrowest opening a monster can use here is 512 wide and the lowest 448 high. The boss stays in its room.

```text
                                                  +---------------+
                                   +-------------+|               |
       +--------------++----------+|             ||               |
       |              ||          ||             ||               |
+-----+|      2       ||    3     ||      4      ||      6*       |
|  1  ||              ||          ||             ||               |
+-----+|              ||          ||             ||               |
       +--------------++----------+|             ||               |
                  +-------------------+----------+|               |
                  |                   |           +---------------+
                  |         5         |
                  |                   |
                  +---......----------+
                      : a  :
                      :    :
                      ......
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Entrance cleft | entry | 1,536 x 1,024 | 0 | 1,280 | The concept's Entrance slit: a cleft 1,024 wide and 1,280 tall. It looks narrow because it is tall. |
| 2 | Honey hall | big | 3,840 x 2,816 | 0 | 1,280 | The concept's Honey galleries as one hall. Three honey channels 512 wide cross it from the north wall to the south wall, centred at x 2,432, 3,712 and 4,992, between wax terraces 768 wide (a half terrace of 384 at each end), so the way crosses all three. Capped cells in the side walls. |
| 3 | Brood comb | fight | 2,816 x 2,816, six-sided | 0 | 1,024 | Open cells in the walls; larvae come out of six of them. |
| 4 | The dance floor | big | 3,584 x 3,584, round | 0 | 1,536 | Set piece. Gardeners, bees and party in one room. Three smokers on the floor. |
| 5 | Wax works | fight | 5,120 x 1,792 | 0 | 768 | Optional loop from the Honey hall to the dance floor. Wax vats, a honey tap, a chest. |
| 6 | Royal cell | boss room | 4,096 x 4,736, six-sided | 0 | 1,792 | Boss room. A hexagon 4,096 across its flat sides, which face west (the gate is in the middle of that wall) and east; corner to corner it is 4,730, north to south. Six brood cells, one in each wall, open for the waves. |

Openings (width x height): 1 to 2 door 512 x 448; 2 to 3 open arch 768 x 640; 3 to 4 open arch 768 x 640; 2 to 5 door 512 x 448; 5 to 4 door 512 x 448; 4 to 6 boss door 768 x 640.

Set piece: The Gardeners are smoking the hive when the party arrives. Light a smoker and the swarm calms for half a minute.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Honey that slows | exists | a shallow liquid with `wade_speed` on indoor faces: game/tables/LiquidTable.cpp:190, game/indoor/IndoorPartyRuntime.cpp:537 |
| Wax walls lit from behind | exists | translucent surfaces with glow maps |
| Three sides in one room | exists | relations.yml: devdocs/ENERGY_SHIELDS_AND_RELATIONS.md (lane C) |
| Smokers | map Lua | a click event, a 15 game minute timer, `evt.SetMonsterRelation` or a group bit (lane C) |

Boss room: Royal cell, clear floor 4,096 x 4,730, ceiling 1,792. Flat sides west and east, the gate in the west one; six wall cells that open (destructibles, 500 each), honey ring 512 wide round the wall; no smoker here.

### D06 Heartwood (L, Heartwood)

`kr_d06.blv`. Door: kr_firstleaf.odm cell (90, 73.5), the foot of the First Tree. Sized for the large body class. Boss: The Spring Warden.

Largest roaming body (lane C, `combat/BODIES.md`): Royal Pheasant Griffin (90 x 213). With the tallest body of the dungeon it needs an opening 244 x 362; the narrowest opening a monster can use here is 512 wide and the lowest 448 high. The boss stays in its room.

Level "roots":

```text
      +-----------+
      |           |
      |           |
      |     3     |
      |           |
      |           |
      +-----------+
      |           |
......|           +-----+
: a  :|     1     |  2  |
......|           +-----+
      |           |
      +-----------+
```

Level "hollow":

```text
    .....
    : b :
+---.....---+
|           |
|           |
|     4     |
|           |
|           |
+---.....---+
    : c :
    .....
```

Level "burls":

```text
+---------+
|         |+------+
|    6    ||  5   |
|         ||      |
|         |+------+
+---------+
```

Level "bough":

```text
                        +-----------------+
                        |                 |
+---------------+       |                 |
|               |+-----+|                 |
|       7       ||  8  ||       9*        |
|               ||     ||                 |
|               |+-----+|                 |
+---------------+       |                 |
                        |                 |
                        +-----------------+
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Root cellar | fight | 3,072 x 2,560 | 0 | 896 | Root pillars 256 across on a 1,024 grid. |
| 2 | Root gallery | side | 1,536 x 1,536 | 0 | 640 | A sap tap. |
| 3 | Sapwood spiral | ramp | 3,072 x 3,072, round | 0 (climbs 1,536) | 640 | A ring ramp 896 wide round a core 1,280 across, one and a half turns. Two landings 1,280 by 1,024. |
| 4 | The Hollow | big | 3,072 x 3,072, round | 1,536 (climbs 4,096) | 4,096 | Set piece. A well 3,072 across and 4,096 high. A ledge ramp 640 wide runs two turns up the wall past four shelf-fungus landings 1,024 by 1,280: at 2,560 on the north wall (D06-1's knot beside it), 3,328 on the west, 4,096 on the south (D06-2's) and 4,864 on the east. Three ladders as short cuts, one up the north wall. The burl door at 3,584 in the west wall, the arch to the Bough hall at the top of the east wall. Amber sap windows in the bark all the way up. |
| 5 | Burl chamber | side | 1,792 x 1,792 | 3,584 | 768 | Optional. A treant asleep in the wall. |
| 6 | Sap cistern | big | 2,560 x 2,560, round | 3,328 | 1,280 | Optional. An amber pool 1,792 across (glowing sap, not water: it is not swum) fills the middle, a rim 384 wide round it; an island 384 across in its middle holds the chest. The sap tap on the west wall by the pool's edge. |
| 7 | Bough hall | big | 4,096 x 2,560 | 5,632 | 1,280 | A hollow bough. Windows of amber sap along both walls. |
| 8 | The Knot | side | 1,536 x 1,536 | 5,888 | 768 | The last quiet room before the crown. |
| 9 | The crown | boss room | 4,608 x 4,608, round | 6,144 | 2,560 | Boss room. A bough platform 4,608 across under the open sky, a living-wood parapet with unseen walls above it. Four cable anchors where Arborists come down. Its sky is the crown's own preset (kr_first_crown): Firstleaf's morning with the lamp due east at 4 degrees, so the lamp hangs ahead at the party's eye. |
| 10 | The deck (view) | view | 16,384 x 16,384 | 4,608 | 6,144 | Open sky (kr_first_crown) round the Firstleaf miniature at 1:4.5 (15,132 across; K-33), centred in this room (x 16,000), its north to the map's north, its base 144 below the crown's floor (production wave 2: raised from 1,536 below, so that d06_v5_crown's camera sees the valley over the parapet). The crown hangs over the deck's west third; the valley spreads east to the Season Lock wall under the lamp, about 15,000 from the crown's gate. This copy leaves out the First Tree, which the party stands in, and lights itself (W-3). The trunk hides the west. |

Openings (width x height): 1 to 2 door 512 x 448; 1 to 3 open arch 768 x 640; 3 to 4 ramp 896 x 640; 4 to 5 door 512 x 448; 5 to 6 door 512 x 448; 4 to 7 open arch 768 x 640; 7 to 8 door 512 x 448; 8 to 9 boss door 768 x 640.

Set piece: The Hollow, and then the crown: a platform in the open with the whole deck below and the lamp level with the party's eyes.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| A well 4,096 high with a ramp up its wall | exists | Hesper D10's Coil Well is 1,536 square and 3,584 high, climbed by seven `path` rooms |
| Ladders | exists | objects.yml `ladders` (the party climbs at 192 per second; monsters never climb) |
| The deck seen from the crown | to prove in slice 1 | the deck miniature in a vista room: ENGINE_WORK.md W-3 |
| The lamp level with the eye | exists | a preset of the crown's own, kr_first_crown (a pinned `sun_direction` at 4 degrees, as Hesper's presets pin theirs); the miniature lights itself, so the low lamp does not relight it |
| Petal storm | exists | mist volumes on the platform and `evt.SetMist`; falling petals are shells with a scrolling texture, since an indoor open sky's weather is rain or snow only (game/maps/IndoorSceneYml.cpp:2019) |
| Sap windows | exists | translucent surfaces with glow |

Boss room: The crown, clear floor 4,608 x 4,608, ceiling 2,560. Four cable anchors (destructibles, 500 each), parapet, the view.

### D07 The Aviary (S, Glasshouse, optional, built last)

`kr_d07.blv`. Door: kr_firstleaf.odm cell (145, 123.5). Sized for the large body class. Boss: The Sunbird.

Largest roaming body (lane C, `combat/BODIES.md`): Hunting Griffin (80 x 190). With the tallest body of the dungeon it needs an opening 224 x 206; the narrowest opening a monster can use here is 640 wide and the lowest 448 high. The boss stays in its room.

```text
     .....................
     :       : 4 :       :
     :   +---.....---+   :
     :   |           |   :
+---+:   |           |   :
| 1 |:   |    5*     |   :
+---+:   |           |   :
     :   |           |   :
     :   +-----------+   :
     : 2  3              :
     .....................
            :  a  :
            .......

```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Wire gate | entry | 1,024 x 1,280 | 0 | 640 | A cage door. |
| 2 | Lower perches | big | 5,120 x 5,120, round | 0 | 3,840 | The floor of the dome: 5,120 across, 3,840 to the glass. Everything else in the Aviary stands inside it. |
| 3 | Hanging gardens | platform | 5,120 x 5,120, round | 1,024 | 2,816 | A ring gantry 768 wide along the wall with four garden decks 1,280 square at the north-west, north-east, south-east and south-west; the north-west one is the first (D07-1's baskets over it). Two ramps 640 wide from the floor. |
| 4 | Sprinkler valve | platform | 1,024 x 1,024 | 1,792 | 2,048 | Set piece. A deck 1,024 square on the north wall with the valve wheel, reached by a ladder from the gardens. |
| 5 | The nest | boss room | 3,072 x 3,072, round | 2,304 | 1,536 | Boss room. A platform 3,072 across on a column 1,024 across. Two bridges 640 wide from the gardens' ramps. |

Openings (width x height): 1 to 2 boss door 768 x 640; 2 to 3 ramp 640 x 448; 3 to 4 ladder 512 x 448; 3 to 5 bridge 640 x 448.

Set piece: The Sunbird burns to ash and rises again until the party turns the valve that starts the sprinklers on its nest.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Decks and bridges inside one tall room | exists | floating platforms (`base`) and ramps (`thickness`); Hesper D12's Bridge of Fangs, D10's well |
| Sprinklers | exists | a click event: `evt.SetMist` for the spray and a map variable the boss script reads (lane C) |
| Falls from the decks | exists | parapets and unseen walls (`visible: false`), as Hesper's H-113 |
| Events on deck tops | map Lua | step events do not fire on floating platforms (Hesper D09): poll the party's position |

Boss room: The nest, clear floor 3,072 x 3,072, ceiling 1,536. The nest in the middle, 1,024 across; the dome's air for the Sunbird; two bridges.

### D08 The Granary (M, Granary)

`kr_d08.blv`. Door: kr_lastleaf.odm cell (128, 42.5). Sized for the large body class. Boss: The Miller.

Largest roaming body (lane C, `combat/BODIES.md`): Sporemother (88 x 238). With the tallest body of the dungeon it needs an opening 240 x 362; the narrowest opening a monster can use here is 512 wide and the lowest 448 high. The boss stays in its room.

```text
 ......                           +--------------+
 : a  : +-----------++-----------+|              |
+......+|           ||           ||              |
|      ||           ||           ||              |
|  1   ||     2     ||     3     ||     6*       |
|      ||           ||           ||              |
+------+|           ||           ||              |
        +-----------++-----------+|              |
                      +---------+ +--------------+
                      |         |
                      |         |+------+
                      |    4    ||  5   |
                      |         ||      |
                      |         |+------+
                      |         |
                      +---------+
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Weighhouse | entry | 1,792 x 1,792 | 0 | 768 | Scales and sacks. |
| 2 | Silo floor | big | 3,072 x 3,072, round | 0 | 2,560 | The inside of a silo, 3,072 across and 2,560 high, lit by a band of slatted vents high in its wall. A seed drift heaped 640 high against the east wall (a lift floor) buries the arch to the Chute hall to its top until the gate lever, by the west door, sinks it 640 to the floor. |
| 3 | Chute hall | big | 3,072 x 3,072 | 0 | 1,280 | The concept's Chute maze as a pillar hall: nine chute columns 384 square on a 1,024 grid, lanes 640 wide, chutes overhead. |
| 4 | Dust loft | big | 2,560 x 3,584 | 512 | 1,280 | Set piece. Flour hangs in the air. Six spark lamps hang from the roof (environment.yml flour_dust). |
| 5 | Seed vault | side | 1,792 x 1,792 | 512 | 768 | Optional. Seeds and a chest. |
| 6 | Mill room | boss room | 3,840 x 3,840 | 0 | 1,792 | Boss room. A four-arm sweep 3,072 across turns round the middle, its arms 96 to 352 above the floor. A brake lever in the north-east and in the south-west corner bay. |

Openings (width x height): 1 to 2 door 512 x 448; 2 to 3 open arch 768 x 640; 3 to 4 ramp 768 x 640; 4 to 5 door 512 x 448; 3 to 6 boss door 768 x 640.

Set piece: The dust loft. Break a spark lamp and all the flour in the air burns at once: it hurts everyone in the room.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Seed drifts that drain | exists | Studio `lifts` (a floor that sinks 640, the arch's height) driven by a lever event |
| Spark lamps | exists | decoration destructibles with `on_destroyed` |
| Flour haze | exists | a mist volume lifted for good by `evt.SetMist(0)` once it has burnt |
| The blast on monsters | map Lua | `evt.DamagePlayer` for the party; monsters through an event missile or `evt.KillMapActor`-style damage (lane C names the call) |
| The turning sweep | Studio work | spin and `bodies: push` exist in the engine, not in Studio: ENGINE_WORK.md W-6. Its damage is a Lua zone poll (movers deal none) |

Boss room: Mill room, clear floor 3,840 x 3,840, ceiling 1,792. The four-arm sweep, four corner bays 768 deep out of its reach, two brake levers in opposite bays (a click stalls the sweep for 20 s; 45 s to reset).

### D09 The Sunken Terraces (M, Glasshouse)

`kr_d09.blv`. Door: kr_lastleaf.odm cell (49.5, 47). Sized for the huge body class. Boss: The Seven-Crowned.

Largest roaming body (lane C, `combat/BODIES.md`): Pavonine Hydra (180 x 396). With the tallest body of the dungeon it needs an opening 424 x 412; the narrowest opening a monster can use here is 768 wide and the lowest 640 high. The boss stays in its room.

```text
         +----------------------------+
         |             3              |
         +----------------------------+                        +---------------+
         +---------------++-----------+                        |               |
+-------+|               ||           |+---------++-----------+|               |
|       ||               ||           ||         ||           ||               |
|   1   ||       2       ||     4     ||    5    ||     7     ||      8*       |
|       ||               ||           ||         ||           ||               |
+-------+|               ||           |+---------++-----------+|               |
         +---..........--++-----------+                        |               |
             :   a    :     +-------+                          +---------------+
             ..........     |   6   |
                            |       |
                            +-------+
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sluice stair | entry | 2,048 x 1,536 | -768 | 896 | A stair hall 1,536 wide going down 768 from the door (floor 0) to the arch, in two flights with two landings; its ceiling of grates follows the stair, 896 over every step. A sluice channel 512 wide and 96 deep runs down the north side of the stair, with a pool 768 across at each of its two landings (lane C's koi; leash radius 384). The First cistern's water (surface -320) reaches through the open arch into the last flight: the lowest steps, 448 of the fall, are under water, so the stair walks into the first swim. |
| 2 | First cistern | big | 4,096 x 3,072 | -768 | 1,280 | Columns 256 across on a 1,024 grid. Clear water 448 deep until the first valve is turned: the party swims across to the gallery's stair, which rises out of the water. A chest on the bed. |
| 3 | Valve gallery | fight | 7,424 x 1,280 | -128 | 768 | Set piece. A gallery 1,280 wide and 640 above the cistern floors, open to them through arches. The three valves stand here. |
| 4 | Second cistern | big | 3,072 x 3,072 | -768 | 1,280 | Clear water 640 deep, to the gallery's level, until the second valve is turned. The party may swim and dive it at once: from the gallery it sees what waits below. Under water in the south wall is the culvert to the Drowned seedbank. |
| 5 | Third cistern | fight | 2,560 x 2,560 | -768 | 1,024 | Clear water 640 deep. The third valve is a wheel on its bed: a dive of 640 to turn it. The door on is under the waterline and opens as the water falls. |
| 6 | Drowned seedbank | side | 1,792 x 1,792 | -896 | 768 | Optional. Reached by diving: a culvert 768 wide, 640 high and 1,024 long, all under water, about 5 s from air to air. Water to 640 with 128 of air under the ceiling. A chest on the bed. It drains with the second cistern. |
| 7 | Root siphon | fight | 3,072 x 1,792 | -1,280 | 1,024 | The floor slopes down 512 eastward, under a flat ceiling at -256 hung with lotus roots. Dry until the party is at its low point: then water rises 448 in 12 s (breakables.yml), to -832, and the boss gate at the low end stands half under it. The siphon's water and the deep cistern's are two volumes (prisms) that meet at the gate's plane: the gate opens at any level, and a party in the flood swims out through its upper half and drops onto the cistern's shelf. The drain wheel is at the high end. |
| 8 | The deep cistern | boss room | 4,096 x 4,096, round | -1,280 | 1,792 | Boss room. A shelf 1,024 wide round the wall under 64 of water, with six broken columns and four braziers (a click flings coals at the hydra; 30 s to burn up again). In the middle a well 2,048 across and 768 deep: the hydra's water. A chest on its bed. |

Openings (width x height): 1 to 2 open arch 768 x 640; 2 to 3 ramp 768 x 640; 2 to 4 door 768 x 640; 3 to 4 ramp 768 x 640; 4 to 5 door 768 x 640; 4 to 6 door 768 x 640; 5 to 7 door 768 x 640; 7 to 8 boss door 768 x 640.

Set piece: Three valves drain three cisterns in turn. Each one drained shows what was waiting under the water.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| See-through water | exists | liquids.yml `opacity`, indoor faces |
| Water to swim and dive in | exists | objects.yml `water` volumes: swimming, diving, 15 s of breath (devdocs/INDOOR_OPEN_SKY.md, Swimming) |
| A water level that falls and rises | Studio work | the engine moves a volume's surface with a door mover (`mover_door_id`, game/maps/IndoorSceneYml.cpp:1428; MM9's Verhoffin Ruins); Studio's `water` has no key for it: ENGINE_WORK.md W-7. Without it the valves open sluice doors under water and the cisterns stay full |
| Doors under the waterline | exists | Studio `doors` opened by the valve events (wiring.yml) |
| Light through grates | exists | baked indoor lighting and pulsing lights |

Boss room: The deep cistern, clear floor 4,096 x 4,096, ceiling 1,792. A shelf 1,024 wide under ankle-deep water, a middle well 2,048 across and 768 deep, six columns for cover, four braziers as click events.

### D10 The Rot (M, Rot)

`kr_d10.blv`. Door: kr_lastleaf.odm cell (142.5, 75.5). Sized for the huge body class. Boss: Old Mould.

Largest roaming body (lane C, `combat/BODIES.md`): Great Cull (168 x 360). With the tallest body of the dungeon it needs an opening 400 x 376; the narrowest opening a monster can use here is 512 wide and the lowest 448 high. The boss stays in its room.

```text
                                ......
                                : a  :
       +--------++--------++----......----++-----------+
+-----+|        ||        ||              ||           | +-------------------+
|  1  ||   2    ||   3    ||      4       ||           | |                   |
|     ||        ||        ||              ||     5     | |                   |
+-----+|        ||        ||              ||           | |        7*         |
       +--------++--------++--------------+|           | |                   |
                                          ++-----------++|                   |
                                          |             ||                   |
                                          |             |+-------------------+
                                          |      6      |
                                          |             |
                                          |             |
                                          |             |
                                          +-------------+

```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Midden hatch | entry | 1,536 x 1,536 | 0 | 640 | A ramp down from the hatch. Steam. |
| 2 | First warm cellar | fight | 2,304 x 2,304 | 0 | 768 | The concept's Warm tunnels as two vaulted cellars joined by an arch 768 wide. |
| 3 | Second warm cellar | fight | 2,304 x 2,304 | 0 | 768 | Glowing caps for light. |
| 4 | Mycelium veils | big | 3,840 x 2,560 | 0 | 1,280 | Five rows of three veils cross the hall 640 apart (x 7,552 to 10,112), each veil 640 wide and 640 tall, leaving 320 clear at each wall. Each hangs to the floor from a rail 640 up, and the rails hang from the ceiling on chains. Cut through them or go round by the walls. |
| 5 | Spore hall | big | 3,072 x 3,072 | 0 | 1,280 | The concept's Spore galleries as one hall. Two great caps stand in it on stems 384 across, at (12,160, -640) and (13,056, 640): the caps (1,024 across) close D10-2's recesses in the ceiling and are the hall's only pillars. Twelve spore sacs on the walls and the two stems. |
| 6 | The Cull pit | big | 3,584 x 3,584, round | -1,024 | 2,048 | Set piece. A pit 3,584 across and 1,024 deep. A ledge 640 wide goes down round its wall from the ramp at the rim (0) to the floor; halfway down, at -512, it passes the east wall, where the door to the cathedral opens level with that room's floor. The Culls rise when the party reaches the floor. |
| 7 | Glowcap cathedral | boss room | 5,120 x 3,584 | -512 | 2,304 | Boss room. The boss gate from the Spore hall (floor 0) opens on a stair 768 wide that falls 512 through the gate's neck and the room's first 512. Six cap pillars 512 across in two rows of three (x 16,384, 17,664 and 18,944 on the lines y -2,304 and 256), their glowing caps under the roof the room's light. Eight marked spots on the floor, 1,024 apart, where lane C's Mould Carpets grow. A mound 1,280 across and 128 high at the east end for Old Mould. |

Openings (width x height): 1 to 2 door 768 x 640; 2 to 3 open arch 768 x 640; 3 to 4 open arch 768 x 640; 4 to 5 open arch 768 x 640; 5 to 6 ramp 768 x 640; 5 to 7 boss door 768 x 640; 6 to 7 door 512 x 448.

Set piece: The Cull pit. Everything the ship rejected was composted here, and not all of it stayed down.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Veils to cut | exists | destructible panels, translucent |
| Spore sacs | exists | decoration destructibles; the burst is Lua (`evt.DamagePlayer`, a world effect) |
| Steam and spore haze | exists | mist volumes |
| Carpets that grow back and burn | exists | lane C's Mould Carpet monster rows on eight marked spots (combat/bosses.md). Not destructibles: a broken destructible is not known to come back, and it takes every kind of damage alike |

Boss room: Glowcap cathedral, clear floor 5,120 x 3,584, ceiling 2,304. Six cap pillars, eight marked carpet spots (lane C's rows), Old Mould's mound at the east end.

### D11 The Byre (S, Granary, optional, built last)

`kr_d11.blv`. Door: kr_lastleaf.odm cell (54.5, 121). Sized for the huge body class. Boss: The First Bull.

Largest roaming body (lane C, `combat/BODIES.md`): Iron Bull (134 x 291). With the tallest body of the dungeon it needs an opening 332 x 336; the narrowest opening a monster can use here is 512 wide and the lowest 448 high. The boss stays in its room.

```text
                        +-------------+
       +---------------+|             |
+-----+|               ||             |
|  1  ||       2       ||     4*      |
|     ||               ||             |
+-----+|               ||             |
       +------+--------+|             |
       |      |         +-------------+
       |  3   |
       |      |
       +------+
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Yard gate | entry | 1,536 x 1,536 | 0 | 768 | A brass gate bent outward. |
| 2 | Stall rows | big | 4,096 x 2,560 | 0 | 1,280 | An aisle 1,280 wide down the middle with four open stalls 896 wide and 640 deep along each long wall, 256 of wall at each end. The second and third stalls on each side have gates (D11-1). The Feed store's door is in the back wall of the first stall on the south side. |
| 3 | Feed store | side | 1,792 x 1,792 | 0 | 768 | Optional. Deep straw, a chest. Reached through the back of the first south stall. |
| 4 | The pen | boss room | 3,584 x 3,584, round | 0 | 1,536 | Boss room. Four ceramic pillars 384 across, 1,024 from the centre: destructibles that only the Bull's script breaks (`trigger_only`), so the party cannot waste them. |

Openings (width x height): 1 to 2 boss door 768 x 640; 2 to 3 door 512 x 448; 2 to 4 boss door 768 x 640.

Set piece: A charge that misses the party and hits a pillar stuns the bull and drops part of the roof.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Pillars that break | exists | destructible platforms; the charge that breaks one is the boss's script (`evt.DestroyDestructible`, lane C), since monsters do not damage destructibles |
| Falling roof | map Lua | a world effect, camera shake and `evt.DamagePlayer` in a circle |

Boss room: The pen, clear floor 3,584 x 3,584, ceiling 1,536. Four pillars the bull can be led into.

### D12 The Threshing Hall (L, Granary)

`kr_d12.blv`. Door: kr_lastleaf.odm cell (92.5, 85), the Combine's reel. Sized for the huge body class. Boss: The Harvest Warden.

Largest roaming body (lane C, `combat/BODIES.md`): Tiller (150 x 220). With the tallest body of the dungeon it needs an opening 364 x 362; the narrowest opening a monster can use here is 512 wide and the lowest 448 high. The boss stays in its room.

```text
                                    +-------.....
                                    |       : a :
                                    |   7   :   :
                                    |       .....
             +-------------------++-+-------+-++---------------+
+-----------+|                   ||           || +---------+   |+---------------+
|           ||                   ||           || |         |   ||               |
|     1     ||         2         ||     3     || |    5    |   ||               |
|           ||                   ||           || |         |   ||               |
|           ||                   ||           || |         |   ||      8*       |
+-----------++-------------------+|           |+-+---------+---+|               |
                                  +-----------++---------------+|               |
                                               |               ||               |
                                               |               ||               |
                                               |       6       |+---------------+
                                               |               |
                                               |               |
                                               +---------------+
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Intake throat | big | 3,072 x 2,560 | 0 | 1,536 | The floor climbs 512. The stalled reel's blades cross overhead as beams. |
| 2 | Belt hall | big | 5,120 x 3,072 | 512 | 1,280 | The concept's Belt galleries as one hall. Three belts 768 wide run its length, 192 above the floor: the outer two against the long walls, and between them two floor lanes 384 wide. |
| 3 | Threshing drum | big | 3,072 x 3,584 | 512 | 2,048 | Set piece. A drum 1,536 across and 2,816 long hangs across the room on a north-south axle borne in the north and south walls, its underside 448 above the floor. Railed catwalks 640 wide at floor level pass it on its west and east sides. |
| 4 | Sieve decks | big | 4,096 x 3,072 | 0 | 1,280 | Three decks, each about 1,365 long, step down eastward: at 512 (level with the drum room's arch), 256 and 0, with rails at each step. Grate floors over the chaff pit. The arch to the hangar and the gate to the cab open off the last deck (0). |
| 5 | Chaff pit | fight | 2,560 x 2,560 | -1,024 | 768 | Optional, under the sieve decks. Dust haze; the chaff heaped on its floor glows dim gold and lights the grates from below. A chest. |
| 6 | Tiller hangar | big | 4,096 x 3,072 | 0 | 1,536 | Six Tillers asleep in bays 1,024 wide. A starter coil on each bay's wall (a destructible, 300): a Tiller whose coil is broken cannot start. |
| 7 | Engine room | side | 1,792 x 1,792 | 512 | 1,024 | The start lever and the governor. |
| 8 | Driver's cab | boss room | 4,096 x 4,608 | 0 | 2,048 | Boss room, its floor level with the last sieve deck and the hangar. Gates from both in the west wall. A row of tall windows in the east wall, sills 512 over the floor and heads at 1,792, shows only sky: the cab sits at the Combine's front over its reel and looks toward the lamp, so the map's sky is kr_last_cab, Lastleaf's afternoon with the lamp turned to the map's east at 30 degrees. The disc shows only from within about 3,200 of the windows; the low gold light falls through them across the middle of the floor. |

Openings (width x height): 1 to 2 open arch 768 x 640; 2 to 3 open arch 768 x 640; 3 to 4 open arch 768 x 640; 3 to 7 door 512 x 448; 4 to 5 ramp 768 x 640; 5 to 6 ramp 768 x 640; 4 to 6 open arch 768 x 640; 4 to 8 boss door 1024 x 768; 6 to 8 boss door 1024 x 768.

Set piece: The Harvest Warden starts the engine. The drum turns, the belts run, the floor shakes, and the fight moves through a machine that is working again.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| The turning drum | Studio work | spin: ENGINE_WORK.md W-6. Its damage is a Lua zone poll |
| Running belts | exists | scrolling textures for the look; `evt.PushParty` from a 1 s poll for the pull |
| Shaking floor | exists | `evt.CameraShake`: devdocs/mm9_rework/MM9_CUTSCENES.md |
| Grate floors | exists | alpha-cut textures on platforms |
| Sky in the windows | exists | sky faces behind translucent panes |

Boss room: Driver's cab, clear floor 4,096 x 4,608, ceiling 2,048. Two gates 1,024 by 768 so the Tillers (at most 336 across) can enter, the scythe reel's sweep across the middle; no hazard of lane W's in the cab.

### D13 The Sun Rail (M, Sunworks)

`kr_d13.blv`. Door: kr_lastleaf.odm cell (27.5, 68.5), the tower on the Season Lock wall (Lastleaf's west wall) beside the gate; leads on to kr_d14.blv. Sized for the large body class. Boss: The Lamplighter.

Largest roaming body (lane C, `combat/BODIES.md`): Solar Array (115 x 345). With the tallest body of the dungeon it needs an opening 294 x 362; the narrowest opening a monster can use here is 512 wide and the lowest 448 high. The boss stays in its room.

```text
          ......
          : a  :
         +......+
         |      |
         |  5   |                                        +-----------------+
         |      |                         +-------------+|                 |
+------+++------++-----------------------+|             ||                 |
|      ||       ||                       ||             ||                 |+-----+
|  1   ||   2   ||           3           ||      4      ||       6*        ||  7  |
|      ||       ||                       ||             ||                 ||     |
+------++-------++-----------------------+|             ||                 |+-----+
                                          |             ||                 |
                                          +-------------++-----------------+
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tower climb | shaft | 1,792 x 1,792 | 0 (climbs 3,072) | 3,584 | A lift 1,024 square, travel 3,072 (12 s). A ramp 640 wide round the wall for those who walk. |
| 2 | Sky hatch | fight | 2,048 x 2,048 | 3,072 | 1,024 | Set piece. The dark honeycomb back of a sky panel, lit only by light leaking at its seams. A ramp 768 wide rises 512 from the floor's middle to the east wall; over its head, in the ceiling's east edge, is the round hatch, 1,024 across, opened by a hand wheel on the east wall. Open, the ramp goes up through it into the open, onto the gantries' west end. |
| 3 | Rail gantries | big | 6,144 x 2,048 | 3,584 | 2,560 | A deck 2,048 wide and 6,144 long with glass panes 1,024 square down its middle. The rail runs south along the top of the Season Lock wall, so this map's east is the ship's south: the glass strip lies over the Lock wall's miniature, Firstleaf below on the right (south), Lastleaf on the left. Five shutters 768 wide on the deck's north half, 1,152 apart (x 5,120 to 9,728). The lamp is ahead, low. |
| 4 | Heliostat array | big | 3,584 x 3,584 | 3,584 | 2,560 | A deck 3,584 square above the Season Lock wall, at the decks' south end. Four mirror mounts, fixed plinths 768 across, each with a hand wheel (a click event). The mirrors on them are lane C's Lamp Mirrors, which face the lamp ahead. |
| 5 | Panel store | side | 1,792 x 1,792 | 3,072 | 896 | Optional. Spare sky panels, a chest. |
| 6 | Lamp approach | boss room | 4,608 x 3,840 | 3,584 | 2,560 | Boss room, open. The rail runs down the middle on a beam 256 high with three marked stops (west, middle, east), the floor clear for 512 beside each. Two shutters, at (16,000, 1,280) and (17,280, -1,280). It lies past the decks' south walls: open sky under it, both decks behind and below, the lamp ahead. |
| 7 | To Midsummer | entry | 1,536 x 1,280 | 3,584 | 768 | The door to D14. |
| 8 | Both decks (view) | view | 15,104 x 14,336 | 2,304 | 6,144 | Open sky, kr_sun_rail: black with stars above and below the horizon, the lamp ahead (due east in this map) 15 degrees up, held 12:00. Both deck miniatures at 1:10 (6,810 each; K-33) lie either side of the line y 0, which is the Season Lock wall's, under the rail: Firstleaf to the south, Lastleaf to the north, their north walls at x 4,224 (the map's west is the ship's north) and their south walls under the Heliostat array's west edge, their ground 1,280 under the decks. Past them, under the Lamp approach, open sky to the lamp. They light themselves (W-3). |

Openings (width x height): 1 to 2 lift 512 x 448; 2 to 3 ramp 768 x 640; 2 to 5 door 512 x 448; 3 to 4 bridge 2048 x 640; 4 to 6 boss door 768 x 640; 6 to 7 boss door 768 x 640.

Set piece: The lamp flares on a cycle. Between flares the party runs from shutter to shutter with both decks under its feet.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Decks in the open with both decks below | to prove in slice 1 | floating platforms in a vista room over two miniatures: ENGINE_WORK.md W-3 |
| The lamp ahead, low, at a held noon | engine work | a preset of the map's own, kr_sun_rail (stars, `below_horizon: sky`, `sun_direction` pinned east at 15 degrees), held 12:00 by ENGINE_WORK.md W-1 |
| Glass floor panes | to prove in slice 1 | translucent platforms (openyamm-studio/tests/CoreTests.cpp tests one); nobody has walked on one over a view yet |
| The flare | map Lua | `evt.SetLight` pulses, a 1 s position poll against the shutters' shadows, `evt.DamagePlayer` |
| Mirror mounts and hand wheels | exists | fixed plinths and click events; turning a mirror is lane C's rule on its Lamp Mirror row (the mirror changes side) |
| Lift | exists | as D01 |

Boss room: Lamp approach, clear floor 4,608 x 3,840, ceiling 2,560. The rail beam down the middle with three marked stops, two shutters for the flare, open sky. The flare is lane W's loop and stops when the Lamplighter dies (QBit 121061).

### D14 Midsummer (L, Sunworks)

`kr_d14.blv`. Door: kr_d13.blv. Sized for the huge body class. Boss: The Husbandman.

Largest roaming body (lane C, `combat/BODIES.md`): Deep Tiller (168 x 246). With the tallest body of the dungeon it needs an opening 400 x 362; the narrowest opening a monster can use here is 768 wide and the lowest 640 high. The boss stays in its room.

```text
                   +---------++---------+
                   |         ||         |
              .....|         ||         |
              : a :|    4    ||    5    |
              .....|         ||         |
                   |         ||         |
                   +---------++---------+
                     |                 |
+-------------+      |                 |+---------------------+
|             |      |                 ||                     |
|             |+----+|                 ||                     |+------+
|      1      || 2  ||        3        ||                     ||  8   |
|             |+----+|                 ||         7*          |+------+
|             |      |                 ||                     |
+-------------+      |                 ||                     |
                     |                 ||                     |
                     +---+---------+---++---------------------+
                  .......|         |
                  :     :|         |
                  :  b  :|    6    |
                  :     :|         |
                  .......|         |
                         +---------+
```

| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | The Lamp Room | big | 3,584 x 3,584, round | 0 | 2,304 | The lamp in its dock: a sphere 1,280 across hung in the middle of the room, its centre 960 over the floor, in a cage of heat-blued grilles. It is the room's light (and, through the ship, the lamp both decks see over the Season Lock wall); the arch to the gallery is under it in the east wall. No fight. |
| 2 | Lamp gallery | corridor | 1,280 x 768 | 0 | 640 | The only corridor on Kore's main line: 768 wide, 1,280 long. |
| 3 | Calendar hall | big | 4,608 x 4,608, round | 0 | 2,560 | Set piece. The orrery: four brass rings, 1,280, 2,048, 2,816 and 3,584 across, hang level and concentric about the hall's middle, 1,280 above the floor, and turn overhead. Four pedestals 1,100 north, east, south and west of the middle. Lit by glowing gold seams in the floor and walls. |
| 4 | Winter ring | fight | 2,560 x 3,072 | 0 | 1,280 | The hall of the first ring's lock. Cold, as the Rimeworks: frost on every surface. Its west wall is ice lit from within (the room's light, with small cyan lamps), D14-1's cell behind it. Two glass-fronted exhibit cases, each 1,024 wide and 640 deep, stand against the south wall west of the arch, with the ring's case lever between them (lane C's dormant exhibits). |
| 5 | Spring ring | fight | 2,560 x 3,072 | 0 | 1,280 | The hall of the second ring's lock. Mist and blossom; gold seams. Two exhibit cases against the south wall east of the arch, with the ring's case lever between them, as the Winter ring's. |
| 6 | Harvest ring | fight | 2,560 x 3,072 | 0 | 1,280 | The hall of the third ring's lock. Chaff and a turning reel. |
| 7 | The bridge | boss room | 5,632 x 4,608 | 0 | 2,560 | Boss room. A tree grown through the deck, trunk 1,024 across at (13,824, -768), off centre, its roots over the floor and its crown pressed to the ceiling; the gate to the helm is in the east wall behind it. Three glass panes 1,280 wide in the south wall, from the floor to 1,024 (a look down needs glass to the floor), centred at x 11,648, 13,056 and 14,464, look down on both decks. Six bloom nodes on the walls, two each on the north, east and south walls (the south wall's two beyond the panes). Lit by gold seams and the blossoms; starlight in the panes. |
| 8 | The helm | entry | 1,792 x 1,536 | 0 | 1,024 | The Lantern takes the helm here. The ending: it cannot move the lamp, so it turns it down in its dock. |
| 9 | Both decks (view) | view | 8,704 x 8,192 | -1,536 | 6,144 | Open sky with no sun, kr_midsummer (black with stars above and below the horizon: the lamp is in this map's Lamp Room), round both deck miniatures at 1:16 (4,256 each), seen through the bridge's panes. They lie north to north, side by side: Firstleaf west and Lastleaf east of the Season Lock wall's line at x 13,568, nearly straight ahead of the middle pane, so the bridge looks south along the wall; their north walls about 2,600 from the panes. They light themselves (W-3). |

Openings (width x height): 1 to 2 open arch 768 x 640; 2 to 3 open arch 768 x 640; 3 to 4 open arch 768 x 640; 3 to 5 open arch 768 x 640; 3 to 6 open arch 768 x 640; 3 to 7 boss door 1024 x 768; 7 to 8 boss door 768 x 640; 7 to 9 glass 1280 x 1024.

Set piece: The calendar is a brass orrery of four rings. Each Almanac frees one ring; the fourth is held by the Husbandman.

| The set piece needs | State | Where it comes from |
| --- | --- | --- |
| Orrery rings that turn without end | Studio work | spin: ENGINE_WORK.md W-6. With today's Studio each ring turns a fixed angle when its Almanac is set |
| The decks through the bridge's panes | to prove in slice 1 | ENGINE_WORK.md W-3 |
| Bloom nodes to cut | exists | decoration destructibles (lane C's boss rule) |
| The year turning | engine work | the held hour is released by the ending's QBit: ENGINE_WORK.md W-1; the cinematic is devdocs/mm9_rework/MM9_CUTSCENES.md |

Boss room: The bridge, clear floor 5,632 x 4,608, ceiling 2,560. The tree off centre, six bloom nodes on the walls (destructibles, 900 each), three panes, room for seed pods to land.

