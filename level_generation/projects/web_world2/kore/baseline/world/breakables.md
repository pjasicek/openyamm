# Breaking, swimming and ambushes

Lane W of the Kore baseline, revision 2 (2026-12-04): rulings K-12 (destructible geometry), K-13 (swimmable water)
and K-14 (surprise encounters). What breaks on every map and what breaking it does; where the party swims and dives
and what is down there; and the spaces ambushes need, with the trigger and the tell of each. Lane C decides who
waits in them. The numbers are in `breakables.yml`; the tables below "Totals" are written from it by
`tools/build_docs.py`, which places every vault against `dungeons.yml` and refuses an overlap. Edit the YAML or
`tools/heads/breakables_head.md`, never this file.

## The short answers

- **Indoors, breaking things is fully supported and every map uses it.** Each dungeon and the arrival map have
  things the party breaks for a short cut, a secret or an edge in a fight, and at least one ambush.
- **Outdoors the engine work is ruled in (K-15).** The engine has outdoor destructibles, but today they load only
  on a scene profile no map uses, run no event, and neither Map Studio nor the outdoor bake knows them. That is
  fixed before slice 2 as a lane of its own (ENGINE_WORK.md W-9). The decks' 61 structures are then outdoor
  destructibles; hung hives, seed pods, sensor posts and decanting banks stay monster rows.
- **Everything that breaks carries one mark, the ship's fault tag, and nothing without it breaks (K-25).**
- **The party swims and dives in three places, all indoors:** the pool under the Spill on the arrival map, the
  Lily tank in the Glasshouse, and the Sunken Terraces, which is now Kore's diving dungeon. An outdoor map's water
  cannot be dived in, so the Sluice and the Lilymere stay shallow. "Nobody swims" is withdrawn.
- **Every ambush kind of MM9's Verhoffin Ruins can be built in a Map Studio map**, the ceiling drop by a different
  construction with a ruled fallback (K-19), the rising water with one small Studio addition (W-7, ruled in).

## K-12: what the engine and Map Studio do

**Indoors** (`devdocs/INDOOR_DESTRUCTIBLES.md`, `openyamm-studio/README.md` "Destructibles"). A destructible is
declared in `objects.yml` `of` a platform, a level, a wall panel, a plate, a floor or ceiling region, a door or a
decoration, with `hp`, `material`, `on_destroyed`, `on_damaged`, `trigger_only`, `title`. Hesper uses all of it:
`{id: destructible:b2, of: platform:b2, hp: 400, material: stone, on_destroyed: evt:b2_fell}` (D09's crumbling
ledges), vents of 400 in D01, the Ward Hearts of 1,000. The party's blows, missiles and blasts break them; monsters
never do. Whatever stands on a broken face falls. A broken wall is a way and a view only where an opening lies
behind it, so every breach on Kore is a door leaf set in an opening, with a destructible `of` the door. Broken
state is saved with the map.

**Outdoors, corrected.** `OutdoorDestructible` exists (`game/outdoor/OutdoorMapData.h:188`): whole BModels with hit
points that the party's blows, missiles and blasts break, with `evt.DestroyDestructible` and
`evt.IsDestructibleDestroyed` working on them. But:

| Fact | Where it is shown |
| --- | --- |
| They load only on `scene_profile: bmodel_world`; an ordinary outdoor map with a `destructibles` block is refused | `game/maps/OutdoorSceneYml.cpp:3445` |
| No outdoor map uses them: 89 outdoor scenes of MM6 to MM8, Xeen and Hesper have none. Every Hesper destructible is in a dungeon; Kreegfall's pods are actors | Hesper's `objects.yml` files; `DECISIONS.md` H-5 |
| Breaking one runs no event and no hook. Its only consequence is a counter that sets a QBit | `game/outdoor/OutdoorWorldRuntime.cpp:15867` |
| Only a whole BModel breaks: no single face, no decoration, no terrain | `OutdoorSceneYml.cpp:983` |
| Map Studio's sketch has no key for one, and outdoor scene overlays are refused | `openyamm-studio/schema/sketch.schema.json`; `SceneOverlay.cpp:1385` |
| The outdoor light bake refuses that scene profile, and a broken BModel would keep its shadow | `tools/lighting/bake_outdoor.py:177` |
| Broken state does not outlast a map refill | `game/app/GameApplication.cpp:12173` |

So the first pass was right that an outdoor destructible cannot be authored for a Kore deck today. Ruling K-15
puts the engine work (W-9) before slice 2 and splits the decks' breakables in two: structures, which become
outdoor destructibles to the indoor contract, and four kinds that stay monster rows (hung hives, seed pods, sensor
posts, decanting banks). Until W-9 lands, a structure can be stood in for during development by either of two
things that work today, never in a released deck:

- **A fixture row** (`row` in the tables): a stationary, harmless monster row standing in or on the thing, as
  Hesper's pods and lane C's sensor posts. Its kill hook runs a map event that hides the structure's faces
  (`evt.SetFacetBit`, which the bake handles as a land-shade state) or the decoration (`evt.SetSprite`, which also
  removes its collision), shows what replaces it, spawns an effect and sets a QBit. To the player it is a thing
  with hit points that breaks.
- **A missile face** (`missile`): a face that runs its event when any missile hits it
  (`OutdoorWorldRuntime.cpp:16768`). One arrow breaks it: right for glass.

With W-9 done each structure is a line in the sketch and lane C's stand-in rows for them retire.

## K-25: the fault tag

Kore's one sign for "this breaks". The Gardeners list what needs repair and hang a tag on it; the party reads the
ship's own paperwork.

| | |
| --- | --- |
| What it is | An enamel plate 96 wide and 128 tall, bone white with a verdigris rim, stamped with a broken ring, with one cyan lamp 16 across that blinks once every 2 s. One model, `kr_fault_tag` |
| On a wall, a panel, a gate, a drawer | On the panel at 160 above the floor, the party's eye height, in the middle of what will break; on both faces where both can be reached |
| On glass | On the pane at 160 |
| On a ceiling slab | The hung tag: the plate at its own size (96 by 128) on its short chain, 64 under the slab's near edge, as under an icicle, so it reads from the floor 768 to 1,280 below without giving the drop away |
| On a floor plate or a crust | On a stake 128 tall at the plate's corner |
| On a hedge panel | On a stake 160 tall before the panel |
| On a prop (tube, urn, sack, coil, coupling, canister, post, bank) | Tied to it at one and a half times its size where the thing is over 512 tall |
| On a hung thing (icicle, hive, pod, lamp) | Hanging 64 under it |
| Who places it | The map's generator, from `breakables.yml`'s `tag`. The build refuses a breakable without one |
| What it is not | An outline or a glow drawn by the interface. It is a thing in the world |

Two rules follow. **Nothing without a tag breaks** under the party's blows: bars, gates and lids that only open
carry none, and no look-alike panel is breakable. **Nothing with a tag is unbreakable**: the first pass's two
script-only breakables now have hit points (the Rind's ice blisters, 100; the Byre's pillars, 600, which the
Bull's charge still breaks at once). The ambushes' own slabs, plates and vault walls are tagged too, so the tag
is also the party's licence to spring an ambush early from range. Each ambush kind keeps its own tell beside the
tag: the tag says "this breaks", the tell says "something waits".

## K-14: Verhoffin's ambushes and how a Studio map does them

Verhoffin Ruins is an MM9 conversion (`assets_dev/worlds/mm9/events/maps/verhoffinruins.lua`). Kore's maps are Map
Studio maps, so each mechanism is restated in Studio's own terms.

| Mechanism | Verhoffin Ruins | A Kore map in Studio | State |
| --- | --- | --- | --- |
| Monsters fall through the ceiling | Busts wait unseen in a pocket room over the corridor. A box trigger calls `evt.DestroyDestructible` on the slab they stand on (768 by 410, 164 thick; the pocket is 328 high; the drop is 492); its broken event shows them and makes them hostile | Studio cannot put a breakable slab in a hole between two rooms (a floor hole may not lie under a platform, and nothing stands on a trapdoor). So the pocket is in the same room: a recess in the ceiling (`ceiling_levels`), a hanging platform (`base`) closing it as the slab, a destructible `of` the platform, and monsters on it with `hidden: true` and a `group`. A `step` event with `once: true` does `destroy` and `show_actors` | Each piece is in Hesper (D09's breakable platforms; D05's hidden group shown from a plate). The pair is untried: slice 0 proves it, in real time and in turn-based mode. If it fails, the slab still breaks and the room's own hidden group is moved under it (W-12); if that fails too, the room takes its last resort (K-19) |
| A wall bursts | (the user's words; Verhoffin has a bolt of 50 hit points on a prison door) | A door leaf with no event in an opening between the room and a sealed vault, a destructible `of` the door; the event does `destroy` and `show_actors`. Where the leaf has hit points the party can break it first | exists |
| Cells open | Bars turn 90 degrees on a click and close again after 10 s | Doors (`swing`) or bars as sliding movers, opened by an event's `opens` | exists |
| Something rises from the floor | - | A destructible platform over a sunk level; flyers rise, and a pit with sloped sides lets walkers out | exists |
| Water rises | A slide mover with a water volume tied to it rises 415 in 16 s when a nozzle is clicked; a button drains it | The same engine feature (`mover_door_id`), which Studio's `water` cannot write yet | ENGINE_WORK.md W-7 |
| A door falls flat, a saw, a paddle | Rotating and spinning movers | A mover with `turn`; spin and push need W-6 | partly |

What the mechanisms rest on, checked in the code:

- **Monsters notice by sight.** A line is traced through openings, and any standing face blocks it
  (`game/indoor/IndoorWorldRuntime.cpp:2766`). A whole wall, a slab or a set of bars hides the party, so nothing
  wakes early.
- **Hidden monsters do nothing and cannot be hit**: the Invisible bit stops their thinking and takes them out of
  targeting (`GameplayActorAiSystem.cpp:9449`). Studio writes it with `hidden: true`; `show_actors` clears it.
- **Triggers.** `step` on a room's floor or on a plate, `click`, `timer`, `call` (from a breakable's
  `on_destroyed`), each with `once: true`. There is no box or distance trigger: "within 640" is a ring of plates
  indoors. On the decks it is a one-second timer (a trigger volume's event once W-9 is in) that asks lane C's
  `Kore.partyNear(point, radius)`, the one place that knows where each player's party is (K-30).
- **Monsters take no fall damage**, so a drop of any height is safe for them.

Kore's ambush spaces are larger than Verhoffin's, as K-9 asks: a slab is at least 768 by 768 (Verhoffin's is 768
by 410), the recess over it 448 or 640 high (328), a vault at least 1,280 by 1,024, and the drop is the room's own
ceiling, 768 to 1,280 (492). No room was made smaller to fit one.

**Fair, by rule** (`breakables.yml` `ambush_fair`; the build checks the first):

1. Never within six cells of a halt, a Cradle, a type bed or a beacon lamp, and never in a map's first room.
2. Never sealing the way back: no door shuts behind the party, and the one flood leaves air and both doors open.
3. One tell for each kind, the same on every map, in view for two seconds or from the door.
4. Every slab, plate and vault wall has hit points and a fault tag, so the party may break it first and fight on
   its own terms. Several breakables also cancel an ambush outright (D01's scan emitters, D04's spray valve).

## K-13: swimming and diving

The rules are the engine's (`game/indoor/IndoorWater.h`; `devdocs/INDOOR_OPEN_SKY.md`, "Swimming"):

| Rule | Number |
| --- | --- |
| Swimming speed | 384 a second, the speed of a walk; running adds nothing; a still party sinks at 102 |
| Breath | 15 s with the eye under water; whole again at once in air |
| Out of breath | every member loses a sixth of its maximum hit points every 2 s |
| Fighting under water | blows and spells; bows, crossbows and thrown weapons do not fire |
| Using things | chests, wheels and levers on the bed work |
| Falling in | no harm |
| Getting out | over a rim at most 48 above the water (the jump clears about 55), or by a ramp, stair or ladder |
| Monsters | swimmers are bound to their water; walkers cross the bed at half speed; flyers ignore it; missiles pass the surface |
| Water Walk, a Wetsuit | no effect on these pools |

Weighed and left out: the Sap cistern (sap is not water, and its tap is the room's point), the Lilymere and the
Sluice (outdoor water cannot be dived in, and ruling K-18 keeps it so), the coolant (it hurts) and the honey (it
is waded).

Every pool on Kore keeps to three rules: the longest stretch under water between two breaths is 5 s of the 15; a
way out is never more than 9 s of swimming from any point of the surface, where no breath is spent; and nothing
the main way needs lies under water except the third valve of the Sunken Terraces, a dive of four seconds.

## Totals

Every breakable placed carries the fault tag. Slabs, plates and vault walls of the ambushes are counted under "Ambush spaces", not under "Breakables placed", and are tagged too.

| Map | Kinds of breakable | Breakables placed | Of them monster rows that stay rows | Ambush spaces | Pools to swim or dive |
| --- | --- | --- | --- | --- | --- |
| R00 The Rind | 5 | 23 | 0 | 2 | 1 |
| D01 The Lock | 3 | 10 | 0 | 1 | 0 |
| D02 The Cold Stacks | 4 | 26 | 0 | 3 | 0 |
| D03 The Rimeworks | 4 | 13 | 0 | 2 | 0 |
| D04 The Glasshouse | 4 | 12 | 0 | 2 | 1 |
| D05 The Apiary | 4 | 23 | 0 | 2 | 0 |
| D06 Heartwood | 3 | 11 | 0 | 3 | 0 |
| D07 The Aviary | 2 | 5 | 0 | 1 | 0 |
| D08 The Granary | 4 | 16 | 0 | 2 | 0 |
| D09 The Sunken Terraces | 3 | 13 | 0 | 3 | 6 |
| D10 The Rot | 4 | 38 | 0 | 3 | 0 |
| D11 The Byre | 3 | 14 | 0 | 1 | 0 |
| D12 The Threshing Hall | 4 | 18 | 0 | 3 | 0 |
| D13 The Sun Rail | 2 | 5 | 0 | 2 | 0 |
| D14 Midsummer | 2 | 7 | 0 | 3 | 0 |
| Firstleaf | 7 | 56 | 18 | 4 | 0 |
| Lastleaf | 9 | 49 | 26 | 4 | 0 |
| **All** | | **339** | **44** | **41** | **8** |

## Map by map

### R00 The Rind

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Ice shelf over a leak | Heated track, Skylight court, Antenna Field, The Drift, Rimeworks foot, Spill canyon | 8 | 150 | tied to it | Plugs its leak for good (QBits 121401 to 121408) | a Studio destructible |
| Icicle | The Thawed's pocket | 6 | 40 | hanging under it | Falls: 40 to 80 Physical within 192; lane C's rule on the Thawed | a Studio destructible |
| Ice sheet across the ridge gap | The Drift | 1 | 250 | on the panel, 160 up | Opens the way to the Limb overlook | a Studio destructible |
| Ice-cased canister | The Drift | 2 | 150 | tied to it | Frees loot canisters 6 and 7 of the eight (numbered from the west). Canister 6 holds the Clover seed, 7 loot only (lanes C and S); seeds stay in 2, 4, 6 and 8 | a Studio destructible |
| Ice blister | Antenna Field | 6 | 100 | on a stake at its corner | A dome of clear ice on the floor, 768 across and 320 high, with a Rime Walker crouched inside (ambush R-2). Broken, it is gone to the floor and the walker walks out. Break one from range and they come one at a time | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R-1 | thaw | The Drift | 6 tubes or canisters | the party steps within 640 of the canister (a ring of floor plates), once each | A lit seam and meltwater or mist. | one to four bodies a canister, man or large | open ice on every side |
| R-2 | ice dome | Antenna Field | 6 domes of clear ice on the floor, each 768 across and 320 high, tagged, 100 hit points. No pit: the walker stands on the court's own floor and walks out when its dome breaks | a step on the ice beside a blister, off the cleared way between the track and the hatch | a dark shape inside clear ice | one large body a blister, up to 300 tall | the cleared way is never trapped |

| Water | Room | Across | Depth | The way out | What is down there |
| --- | --- | --- | --- | --- | --- |
| The Thawed's pool | The Thawed's pocket | 2,560 | 768 | three ice floes and a shore, all 48 over the water | A sunk canister on the bed (loot). The Thawed dives here; lane C's rules for a swimming party apply. |

### D01 The Lock

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Scan-bar emitter | Decon vestibule | 3 | 60 | tied to it | Stops its bar. With all three out the drawers of D01-1 never open | a Studio destructible |
| Frosted panel | Decon vestibule | 1 | 200 | on the panel, 160 up | Opens the Quarantine locker (a secret) | a Studio destructible |
| Icicle | Pressure hall | 6 | 40 | hanging under it | Falls: 40 to 80 Physical within 192; empties a turret's shield (lane C) | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D01-1 | ceiling drop | Decon vestibule | 2 slabs 1,024 x 768 in the ceiling, each under a recess 448 high, tagged, 150 hit points. Last resort: burst: two wall drawers 1,024 wide in the south wall, each a locker 1,280 by 1,024 | a scan bar passes over the party (a floor plate under each bar's path), once | A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks). | four man-sized or two large bodies a slab | the west door stays open |
| D01-S | wall burst (a secret, no ambush planned) | Decon vestibule | vault 1,280 x 1,024, 448 high, outside the south wall (box 1792, -2304 to 3072, -1280; plan letter a); opening 512 x 448, tagged, 200 hit points | the party breaks the panel | A panel that differs from its neighbours (bulged, cracked, frost-free or fogged) and a sound behind it. Where the wall is ice, glass or wax the shape inside shows through. | a chest; lane C may leave one sleeper | - |

### D02 The Cold Stacks

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Specimen tube | Tube gallery, Thaw bay | 13 | 40 | on the glass, 160 up | Loot in six, the specimen in five, nothing in one; the Thaw bay's cracks by itself | a Studio destructible |
| Marked drawer front | Index hall | 8 | 60 | on the panel, 160 up | Loot in five, frost in three | a Studio destructible |
| Index lamp | The Archivist's stack | 4 | 400 | tied to it | Its drawer bank thaws nothing more (lane C) | a Studio destructible |
| Scratched wall panel | Manifest console | 1 | 300 | on the panel, 160 up | Opens the guard bay of D02-3 early | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D02-1 | ceiling drop | Index hall | 3 slabs 768 x 1,024 in the ceiling, each under a recess 448 high, tagged, 150 hit points. Last resort: burst: three drawer bays in the north wall, each 1,280 by 1,024 | a click on the index console at the hall's east end | A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks). | three man-sized or two large bodies a slab | they land in the hall's middle; both doors stay open |
| D02-2 | thaw | Tube gallery | 5 tubes or canisters | breaking any tube, or a step past the gallery's middle: the five crack one after another, 2 s apart | A lit seam and meltwater or mist. | one body a tube, up to 91 x 286 | open |
| D02-3 | wall burst | Manifest console | vault 1,536 x 1,280, 640 high, outside the north wall (box 12160, 1024 to 13696, 2304; plan letter a); opening 768 x 640, tagged, 300 hit points | the party reads the manifest (a click) | A panel that differs from its neighbours (bulged, cracked, frost-free or fogged) and a sound behind it. Where the wall is ice, glass or wax the shape inside shows through. | six man-sized or three large bodies | the door to the Thaw bay stays open |

### D03 The Rimeworks

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Coolant coupling | Fin crown | 4 | 600 | tied to it | The Winter Warden cannot dock there (lane C) | a Studio destructible |
| Icicle | Vane stair | 6 | 40 | hanging under it | Falls: 40 to 80 Physical within 192 | a Studio destructible |
| Coolant valve cover | Coolant gallery | 2 | 80 | tied to it | Shuts one channel: it stops hurting | a Studio destructible |
| Ice panel | Vane stair | 1 | 200 | on the panel, 160 up | Opens the ice pocket of D03-2 early: the panel of clear ice in the west wall by the second landing (not the east wall's ice, which is the aurora's) | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D03-1 | floor hatch | Coolant gallery | 2 plates 1,024 x 1,024 over pits 512 deep, tagged, 100 hit points | a step onto the first bridge | A plate that differs from the floor round it, with a lamp, steam or a rattle. | flyers only: six man-sized a plate | the bridges stay |
| D03-2 | wall burst | Vane stair | vault 1,280 x 1,024, 640 high, outside the west wall (box 5760, 2304 to 6784, 3584; plan letter a); opening 768 x 640, tagged, 200 hit points | a step onto the second landing | a giant's shape frozen in the ice panel of the west wall | four man-sized or two large bodies | the ramp down stays open |

### D04 The Glasshouse

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Orchid bank | Stove house | 4 | 400 | tied to it | The Pale Lady cannot hide there (lane C) | a Studio destructible |
| Spray pipe valve | Palm house | 1 | 80 | tied to it | The mist never rises again: no camouflage, and D04-1 never falls | a Studio destructible |
| Planter urn | Potting hall, Orchid house | 6 | 40 | tied to it | Reagents or loot | a Studio destructible |
| Fogged pane | Fern house | 1 | 30 | on the glass, 160 up | Opens the cold frame of D04-2 early | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D04-1 | ceiling drop | Palm house | 3 slabs 768 x 768 in the ceiling, each under a recess 448 high, tagged, 150 hit points. Last resort: hatch: three planters sunk in the raised beds, covers 768 by 768 | the first mist after the party has passed the nave's middle | hanging baskets sway and shed petals for the 2 s the pipes hiss | two man-sized bodies a basket | open nave |
| D04-2 | wall burst | Fern house | vault 1,536 x 1,024, 448 high, outside the east wall (box 9088, -3072 to 10112, -1536; plan letter a); opening 768 x 640, tagged, 30 hit points | a step past the Fern house's middle | a fogged pane with shapes behind it | six man-sized bodies, or rooted pods | both ends of the Fern house stay open |

| Water | Room | Across | Depth | The way out | What is down there |
| --- | --- | --- | --- | --- | --- |
| The Lily tank | Lily tank | 1,536 | 512 | a rim 48 over the water and one ramp | A chest on the bed: a dive of about 3 s. One koi serpent, bound to the tank. |

### D05 The Apiary

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Capped cell | Honey hall | 12 | 60 | on the panel, 160 up | Loot in six, larvae in six: the party chooses which to open | a Studio destructible |
| Hung hive | The dance floor | 4 | 60 | hanging under it | Falls: 20 to 40 Physical within 256 and four pollinators | a Studio destructible |
| Royal wall cell | Royal cell | 6 | 500 | on the panel, 160 up | No wave comes from it (lane C) | a Studio destructible |
| Wax wall | Wax works | 1 | 150 | on the panel, 160 up | Opens the sealed brood chamber of D05-2 early | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D05-1 | ceiling drop | Brood comb | 2 slabs 1,024 x 1,024 in the ceiling, each under a recess 448 high, tagged, 150 hit points. Last resort: burst: two capped brood cells in the comb's walls, each 1,280 by 1,024 | a step past the Brood comb's middle | A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks). | four man-sized bodies a slab | both arches stay open |
| D05-2 | wall burst | Wax works | vault 1,280 x 1,280, 448 high, outside the south wall (box 5632, -5120 to 6912, -3840; plan letter a); opening 768 x 640, tagged, 150 hit points | a click on the honey tap or the chest | a wax wall that glows and buzzes | eight man-sized bodies | both doors of the Wax works stay open |

### D06 Heartwood

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Root lattice | Root cellar | 1 | 250 | on the panel, 160 up | Opens the root nest (a secret) | a Studio destructible |
| Sap window pane | Bough hall | 6 | 40 | on the glass, 160 up | A niche with loot behind two of them | a Studio destructible |
| Cable anchor | The crown | 4 | 500 | tied to it | No Arborist comes down that cable (lane C) | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D06-S | wall burst (a secret, no ambush planned) | Root cellar | vault 1,536 x 1,280, 640 high, outside the west wall (box -2944, -3840 to -1664, -2304; plan letter a); opening 768 x 640, tagged, 250 hit points | the party breaks the lattice | a root lattice that bulges and weeps sap | a chest and a sap tap; lane C may leave one sleeper. It is the first room, so nothing comes out by itself | - |
| D06-1 | cells | The Hollow | cell 1,024 x 768, 640 high, outside the north wall (box -512, 1664 to 512, 2432; plan letter b); opening 768 x 640, opened by the event only, no tag | a step onto the first landing | a knot in the bark with two amber eyes that light | one treant-sized body | the ledge ramp stays open both ways |
| D06-2 | cells | The Hollow | cell 1,024 x 768, 640 high, outside the south wall (box -512, -2432 to 512, -1664; plan letter c); opening 768 x 640, opened by the event only, no tag | a step onto the third landing | a knot in the bark with two amber eyes that light | one treant-sized body | the ledge ramp stays open both ways |
| D06-3 | ceiling drop | Bough hall | 2 slabs 1,024 x 1,024 in the ceiling, each under a recess 640 high, tagged, 150 hit points. Last resort: burst: two knots in the hall's north wall, each 1,280 by 1,024, 640 high | a step past the Bough hall's middle | A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks). | two Arborists a slab | both ends stay open |

### D07 The Aviary

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Feed bin | Lower perches | 4 | 60 | tied to it | Loot | a Studio destructible |
| Glass door | Lower perches | 1 | 30 | on the glass, 160 up | Opens the keeper's store (a secret) | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D07-1 | ceiling drop | Hanging gardens | 2 slabs 768 x 768 in the ceiling, each under a recess 448 high, tagged, 150 hit points. Last resort: hatch: two nest boxes sunk in the garden decks, covers 768 by 768 | a step onto the first garden deck | nest baskets rock and shed feathers | two man-sized bodies a basket | the ramp down stays open |
| D07-S | wall burst (a secret, no ambush planned) | Lower perches | vault 1,280 x 1,024, 448 high, outside the south wall (box -640, -3712 to 640, -2688; plan letter a); opening 512 x 448, tagged, 30 hit points | the party breaks the door | A panel that differs from its neighbours (bulged, cracked, frost-free or fogged) and a sound behind it. Where the wall is ice, glass or wax the shape inside shows through. | a chest | - |

### D08 The Granary

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Spark lamp | Dust loft | 6 | 20 | hanging under it | Lights the flour (environment.yml) | a Studio destructible |
| Cracked ceramic wall | Weighhouse | 1 | 300 | on the panel, 160 up | Opens the tally room (a secret) | a Studio destructible |
| Grain sack | Weighhouse, Chute hall | 8 | 30 | tied to it | Loot or a puff of chaff | a Studio destructible |
| Chute prop | Chute hall | 1 | 150 | tied to it | A chute falls and makes a ramp up to the Dust loft's door: a short cut | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D08-1 | reveal | Silo floor | the room itself | the party pulls the gate lever and the drift sinks | A mound that moves. | what lane C buries in the drift | the west door stays open |
| D08-2 | ceiling drop | Chute hall | 3 slabs 768 x 768 in the ceiling, each under a recess 640 high, tagged, 150 hit points. Last resort: hatch: three chute mouths in the floor between the columns, covers 768 by 768, flyers only | a step on a marked plate between the columns, one plate a chute | A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks). | three man-sized bodies a chute | the lanes stay open |
| D08-S | wall burst (a secret, no ambush planned) | Weighhouse | vault 1,280 x 1,024, 448 high, outside the north wall (box 256, 1024 to 1536, 2048; plan letter a); opening 512 x 448, tagged, 300 hit points | the party breaks the wall | A panel that differs from its neighbours (bulged, cracked, frost-free or fogged) and a sound behind it. Where the wall is ice, glass or wax the shape inside shows through. | a chest | - |

### D09 The Sunken Terraces

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Rusted grate | Second cistern | 1 | 100 | on the panel, 160 up | Opens the culvert to the Drowned seedbank. It is under water: blows and spells break it, arrows do not | a Studio destructible |
| Root curtain | Root siphon | 4 | 60 | on the panel, 160 up | Clears the swimmer's way through the siphon | a Studio destructible |
| Clay jar | First cistern, Second cistern, Third cistern, Drowned seedbank | 8 | 20 | tied to it | Loot on the beds | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D09-1 | cells | First cistern | 2 cells, each 1,024 x 768, 448 high, outside the south wall (box 3328, -2432 to 5504, -1664; plan letter a); opening 512 x 448, opened by the event only, no tag | the first valve is turned | bubbles from two sluice grates under the water | swimmers: two a culvert | the stair out of the water is 1,024 away |
| D09-2 | rising water | Root siphon | the room itself: water rises 448 in 12 s | a step at the siphon's low point, once | Dripping from above and a gurgle from the floor grate for 3 s. | what swims in with the water | both doors stay open and 576 of air stays under the ceiling; the boss gate, half under the flood, opens at any level (the siphon's water ends at its plane); a wheel at the high end drains it in 12 s |
| D09-3 | reveal | Second cistern | the room itself | the second valve is turned and the water falls | seen from the gallery through clear water | lane C's waiting group | the gallery's stair |

| Water | Room | Across | Depth | The way out | What is down there |
| --- | --- | --- | --- | --- | --- |
| First cistern | First cistern | 3,072 | 448 | the gallery's stair rises out of the water | A chest on the bed. The first swim on Kore's main way: 4,096 across on the surface, 11 s, no breath spent. |
| Second cistern | Second cistern | 3,072 | 640 | the gallery's stair | The culvert in the south wall, behind a rusted grate. |
| Drowned seedbank | Drowned seedbank | 1,792 | 640 | 128 of air under the ceiling; back through the culvert | A chest. From the cistern's surface to the seedbank's air is about 2,000 units: 5 s of 15. |
| Third cistern | Third cistern | 2,560 | 640 | a ramp at the east door | The third valve's wheel on the bed: a dive of 640, about 4 s there and back. |
| Root siphon (when flooded) | Root siphon | 1,792 | 448 | both doors | Nothing. The water is the ambush. |
| The hydra's well | The deep cistern | 2,048 | 768 | the shelf round it, under 64 of water | A chest on the bed. Lane C's rules for the fight. |

### D10 The Rot

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Mycelium veil | Mycelium veils | 15 | 40 | on the panel, 160 up | Clears the way and the view | a Studio destructible |
| Spore sac | Second warm cellar, Spore hall | 16 | 30 | tied to it | Bursts (environment.yml) | a Studio destructible |
| Veil wall | Mycelium veils | 1 | 80 | on the panel, 160 up | Opens the dry cellar (a secret) | a Studio destructible |
| Compost bin | First warm cellar, Second warm cellar | 6 | 40 | tied to it | Loot | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D10-1 | floor hatch | First warm cellar | 2 plates 1,024 x 1,024 over pits 384 deep, tagged, 100 hit points | a step past the cellar's middle | a crust that breathes and steams | one huge or two large bodies a pit; the pits' sides slope so walkers climb out | both arches stay open |
| D10-2 | ceiling drop | Spore hall | 2 slabs 1,024 x 1,024 in the ceiling, each under a recess 448 high, tagged, 150 hit points. Last resort: hatch: two more crust pits, as D10-1 | the first spore sac to burst in the hall, or a step past its middle | A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks). | four man-sized bodies a cap | three ways out stay open |
| D10-3 | reveal | The Cull pit | the room itself | the party reaches the pit's floor | A mound that moves. | the Culls (lane C) | the ledge up, and the door to the cathedral |
| D10-S | wall burst (a secret, no ambush planned) | Mycelium veils | vault 1,280 x 1,024, 448 high, outside the north wall (box 8192, 1408 to 9472, 2432; plan letter a); opening 512 x 448, tagged, 80 hit points | the party cuts the veil wall | A panel that differs from its neighbours (bulged, cracked, frost-free or fogged) and a sound behind it. Where the wall is ice, glass or wax the shape inside shows through. | a chest | - |

### D11 The Byre

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Stall gate | Stall rows | 4 | 200 | on the panel, 160 up | Lets one occupant out: the party can take them one at a time | a Studio destructible |
| Ceramic pillar | The pen | 4 | 600 | on the panel, 160 up | The Bull's charge breaks one and stuns it (lane C). The party can break one too, and then has one fewer | a Studio destructible |
| Straw bale | Stall rows, Feed store | 6 | 30 | tied to it | Loot | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D11-1 | cells | Stall rows | 4 stalls 896 x 640 inside the room, gates 768 x 640, tagged, 200 hit points | a click on the release lever at the east end, or a step past the aisle's middle | The occupants are seen behind the bars. | one body up to 134 x 291 a stall | the yard gate stays open |

### D12 The Threshing Hall

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Bale crate | Belt hall | 10 | 80 | tied to it | Loot in six; lane C's in four | a Studio destructible |
| Starter coil | Tiller hangar | 6 | 300 | tied to it | Its Tiller cannot start (lane C) | a Studio destructible |
| Grain sight-glass | Sieve decks | 1 | 30 | on the glass, 160 up | Grain pours out and makes a ramp to a ledge with a chest | a Studio destructible |
| Dented panel | Engine room | 1 | 300 | on the panel, 160 up | Opens the governor bay of D12-3 early | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D12-1 | ceiling drop | Belt hall | 2 slabs 1,024 x 1,024 in the ceiling, each under a recess 640 high, tagged, 150 hit points. Last resort: burst: two hopper doors in the south wall, each bay 1,280 by 1,024, 640 high | a step past the Belt hall's middle | A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks). | four man-sized or two Arborists a hopper | both arches stay open |
| D12-2 | floor hatch | Sieve decks | 2 plates 1,024 x 1,024 over pits 512 deep, tagged, 100 hit points | a step onto the second deck | a grate that rattles | flyers only: six man-sized a grate | the decks stay |
| D12-3 | wall burst | Engine room | vault 1,280 x 1,024, 640 high, outside the east wall (box 11264, 2304 to 12288, 3584; plan letter a); opening 768 x 640, tagged, 300 hit points | the party pulls the start lever | A panel that differs from its neighbours (bulged, cracked, frost-free or fogged) and a sound behind it. Where the wall is ice, glass or wax the shape inside shows through. | four man-sized or two large bodies | the door to the drum stays open |

### D13 The Sun Rail

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Crate wall | Panel store | 1 | 150 | on the panel, 160 up | Opens the spares room (a secret) | a Studio destructible |
| Spare mirror plate | Panel store | 4 | 60 | tied to it | Loot | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D13-1 | ceiling drop | Sky hatch | 2 slabs 1,024 x 768 in the ceiling, each under a recess 640 high, tagged, 150 hit points. Last resort: burst: two cover plates in the east wall, each bay 1,280 by 1,024, 640 high | a click on the hatch's wheel | A frame of light or a trickle round the slab: cyan light (Rime Alloy), honey threads (Comb), chaff or seed sifting down (Granary), spores (Rot), petals (Glasshouse), a loose seam with cables (Heartwood, Sunworks). | two Arborists or one Heliostat a cover | the lift stays |
| D13-2 | floor hatch | Rail gantries | 2 plates 1,024 x 1,024 over pits 448 deep, tagged, 100 hit points | the second flare after the party steps onto the gantries | seen through the glass: the plate is a pane and the thing waits under it | one Heliostat a bay, lifted on a platform | the shutters stay |
| D13-S | wall burst (a secret, no ambush planned) | Panel store | vault 1,280 x 1,024, 448 high, outside the north wall (box 2560, 3200 to 3840, 4224; plan letter a); opening 512 x 448, tagged, 150 hit points | the party breaks the crates | A panel that differs from its neighbours (bulged, cracked, frost-free or fogged) and a sound behind it. Where the wall is ice, glass or wax the shape inside shows through. | a chest | - |

### D14 Midsummer

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Bloom node | The bridge | 6 | 900 | tied to it | The Husbandman's ward falls with the last (lane C) | a Studio destructible |
| Ice wall | Winter ring | 1 | 200 | on the panel, 160 up | Opens the cold cell of D14-1 early | a Studio destructible |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D14-1 | wall burst | Winter ring | vault 1,280 x 1,024, 640 high, outside the west wall (box 3712, 3584 to 4736, 4864; plan letter a); opening 768 x 640, tagged, 200 hit points | a step past the Winter ring's middle | the shape frozen in the ice wall | four man-sized or two large bodies | the arch to the Calendar hall stays open |
| D14-2 | ceiling drop | Spring ring | 3 slabs 768 x 768 in the ceiling, each under a recess 448 high, tagged, 150 hit points. Last resort: hatch: three planters sunk in the floor, covers 768 by 768 | a step past the Spring ring's middle | hanging baskets sway and shed petals | two man-sized bodies a basket | the arch stays open |
| D14-3 | cells | Harvest ring | cell 2,048 x 1,536, 640 high, outside the west wall (box 4736, -5120 to 6272, -3072; plan letter b); opening 1024 x 768, opened by the event only, no tag | a step past the Harvest ring's middle | The occupants are seen behind the bars. | one Deep Tiller (168 x 246) | the arch stays open |

### Firstleaf

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Thin hedge panel | The Parterre, round (73.5, 130.5) | 12 | 120 | on a stake before it | A gap 512 wide: a short cut through the maze. Brown leaves mark the thin ones | an outdoor destructible (W-9, before slice 2) |
| Glasshouse pane | Nursery Rows, two glasshouses, round (37.5, 35) | 18 | 30 | on the glass, 160 up | A way into a house: reagent planters in both; D-F1 waits in one | an outdoor destructible (W-9, before slice 2) |
| Cracked aqueduct pier | North meads and the aqueduct, round (72.5, 30) | 1 | 400 | on the panel, 160 up | An arch falls and makes a ramp onto the aqueduct's walk: a chest and the view along the north wall | an outdoor destructible (W-9, before slice 2) |
| Ice block | The Fall, round (42.5, 133) | 1 | 150 | tied to it | Frees the Fall's canister | an outdoor destructible (W-9, before slice 2) |
| Wax cap | Blossom Orchards, on the Apiary's spires, round (129, 40.5) | 6 | 80 | on the panel, 160 up | Loot in four, larvae in two | an outdoor destructible (W-9, before slice 2) |
| Hung hive | Blossom Orchards, round (118.5, 37.5) | 8 | 60 | hanging under it | Falls (environment.yml) | a monster row of lane C's that stays a row |
| Decanting bank | ten sites (outdoor.yml b1 to b10), round (95, 42.5) | 10 | 2,100 | tied to it | Shut for good (lane C) | a monster row of lane C's that stays a row |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F-1 | wall burst | Nursery Rows, the second glasshouse, (37.5, 35) | the house itself, 3,072 by 1,536 | the party walks between the two houses | fogged panes with shapes behind them | eight man-sized bodies | open ground |
| F-2 | wall burst | The Parterre, second ring, (77.5, 134.5) | a hedge room 1,536 square behind a thin panel | the party passes the panel | the snip of shears grows louder and the hedge shakes | a pruning crew of up to eight | the walk runs on both ways |
| F-3 | thaw | The Fall, (42.5, 133) | the frost circle | the ice block is broken, or the party stands by it for 10 s | A lit seam and meltwater or mist. | two large bodies | open ground |
| F-4 | reveal | The Lilymere's west reeds, (118.5, 118.5) | a reed bed 4 cells across | the party wades in | rings on the water | what lives in the lake | the shore is two cells behind |

### Lastleaf

| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |
| --- | --- | --- | --- | --- | --- | --- |
| Cracked silo wall | The Granary, two silos that are not the dungeon, round (134, 38.5) | 2 | 400 | on the panel, 160 up | Seed pours out and makes a ramp to the silo's roof walk and a chest; L-3 comes out of one | an outdoor destructible (W-9, before slice 2) |
| Brass fence panel | The Byre's yard, round (54.5, 119) | 8 | 200 | on the panel, 160 up | A way into the yard and its orchard | an outdoor destructible (W-9, before slice 2) |
| Crust plate | The Midden, round (145, 85) | 6 | 100 | on a stake at its corner | A pit under it: loot in three, L-2 in three | an outdoor destructible (W-9, before slice 2) |
| Hollow log | The Russetwood's rides, round (118.5, 128) | 2 | 300 | tied to it | Opens a ride: to the wood pond, and to the back of the Sire's hollow | an outdoor destructible (W-9, before slice 2) |
| Fuel cell | Tiller Yard, round Old Share's floor, round (142.5, 124) | 4 | 150 | tied to it | Blasts: 150 to 300 Fire within 512, to machines too (lane C) | an outdoor destructible (W-9, before slice 2) |
| Side hatch | The Combine's flank, round (96.5, 87) | 1 | 300 | on the panel, 160 up | The tool bay: a chest | an outdoor destructible (W-9, before slice 2) |
| Sensor post | Gold Fields (p1 to p6), round (71, 78) | 6 | 200 | tied to it | Its lane's Tillers park for good | a monster row of lane C's that stays a row |
| Hung seed pod | The Russetwood's rides, round (73.5, 128) | 8 | 60 | hanging under it | Falls (environment.yml) | a monster row of lane C's that stays a row |
| Decanting bank | twelve sites (outdoor.yml b1 to b12), round (104.5, 71) | 12 | 4,600 | tied to it | Shut for good (lane C) | a monster row of lane C's that stays a row |

| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L-1 | floor hatch | Gold Fields, south of the swath, (66, 90) | two field hatches 1,536 by 2,048 over bays 512 deep with a ramp | the party crosses the bare rectangle | a bare rectangle in the stubble with four warning posts | one Tiller a bay | open field |
| L-2 | floor hatch | The Midden, (145, 85) | three pits 1,024 across and 384 deep under crust plates | the party steps on a crust, or breaks it | a crust that breathes and steams | one huge or two large bodies a pit | open ground |
| L-3 | wall burst | The Granary, the cracked silo, (134, 38.5) | the silo's inside, 1,536 across | the wall is broken, or the party stands under the crack for 10 s | seed trickling from a crack | a flock of flyers | open plinth |
| L-4 | reveal | The Russetwood, three leaf drifts, (95, 130.5) | clearings 4 cells across | the party comes within 768 of a drift | a drift whose leaves turn in a slow swirl | a pack of up to six | the rides run on both ways |

