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
