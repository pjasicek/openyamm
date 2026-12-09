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
