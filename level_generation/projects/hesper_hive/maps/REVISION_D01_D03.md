# D01-D03: layout revision notes

Lane K3, 2026-11-25. What should change in the **room layout** of slice 1's three small dungeons so they match the
concept, CALIBRATION round 4 and map 1's rules (casks, secrets). Notes for whoever revises `maps/d01-d03/gen.py`;
the generators are not edited here.

**Who does what.** Lane K5 runs CALIBRATION rounds 3-4 on these maps inside their existing layouts (no new rooms,
critical path unchanged). As of the generators of 2026-11-25 11:08 K5 has already: the calm flesh `hh_fleshcm`;
cone and arch rib beams in D01 (mouth, warren, crucible, span, cooling pits) and re-banded themes; hull frames, the
blue rail and a built drive core with conduits and pillars in D03's Engine Bay; Hesper chest models everywhere (no
`kind: ch1` left; D02 already uses Spoils Cages). The items below are what remains, and most of them **add or reshape
rooms**, so they are outside K5's round: do them after K5's gate, then rerun K5's tours and `tests/slice_route.yml`.

Map-1 rules that apply to all three (design.py `CASK_PLACES`, DECISIONS H-36, H-42, H-45):

- **Two ichor casks each** (small dungeons D01-D04, 2 each). Colours, split so the 24 dungeon casks cover the seven
  stats evenly (D04-D07 and the Hall take the rest; see their plans): D01 Might and Speed, D02 Endurance and Accuracy,
  D03 Intellect and Luck. Event: lane W/K10's `Hesper.drinkCask('<stat>')`, once each.
- **One secret each** (none today): a `secret: true` door in the room's own wall surface, perception 15.
- **Chests by kind** (K6's brief): D01's common chests become Hoard Gizzards and its Brood Hoard a War Coffer (the
  Crucible's reliquary); D02 keeps Spoils Cages (the kennel cache by design); D03 keeps Breach Caches.
- **Entrances move to Kreegfall** (H-32): D01 and D02 inside Ashgate (cells 70, 90 and 83, 98), D03 on the Rift's lip
  (123, 92). `project.yml` `neighbours` and arrivals change with lane K9's map; `hh_cinder.odm` stays frozen until then
  (H-45).

## D01 Imp Crucible (11 rooms → 13)

Concept: "the forge-warren where imps are poured from molten pools. Low, round chambers with nest niches in the walls
and a narrow bridge over lava."

| Room | Today | Change | Why |
| --- | --- | --- | --- |
| Chimney Mouth | octagon r 480, cone roof to 640 | Raise the cone into a **flue**: a second ceiling level to 1152 over the centre (top_scale 0.2) with an ember glow at its top (a light at height 1100, 400, [255, 110, 40], pulse) | the chimney above the party, a vertical moment at the door |
| Nest Warren | 12-gon r 800, three floor niches (30°, 150°, 330°) | **Four more niches**: two at floor level at 0° and 210° (depth 224, as today), two **raised egg shelves** at 60° and 120° (sill 96 in the warren's wall, depth 160, floor at F1 + 96, a Cinderling spawn in each) | "nest niches in the walls": seven of twelve sides hollowed; Cinderlings drop out of the shelves |
| Cinder Pens | chamfered pentagon | Make it **round**: 12-gon r 512 at the same centre as today's polygon's middle (about (-CRU_A - 32 - 416, CRU_C.y)), its east side facing the crucible's west side; four shallow niches (depth 128) on its W, N, S sides | the concept's round chambers; today it is the only angular room |
| Brood Hoard | 640 × 576 box, 160 high | 8-gon r 352 behind the crucible's east side, ceiling 224 with a ceiling level to 320; War Coffer on a dais (platform 8-gon r 160, rise 32) | a reliquary, not a cupboard |
| Cooling Pits | crust walkway and one island | Add a **second island** (platform rect 256 × 256, rise 192) 192 north of the walkway's west end, reached by a stepping stone (128 × 128, rise 192, 64 gap of lava): **ichor cask (Might)** on it | a cask with a small lava risk |
| new: Slag Cache | - | **Secret**: rect 448 × 384 behind the Cinder Pens' west niche, floor F1, ceiling F1 + 224; secret door in the pens' wall surface; **ichor cask (Speed)** and a Hoard Gizzard (treasure 6) | D01's secret |
| The Span, The Crucible | fine | No layout change (K5's ribs and lava are the work) | |

## D02 The Kennels (16 rooms → 17)

Concept: "Rows of bone cages along a long hall, a raised overseer walkway, gnawed bones of big alien beasts. The
alpha's pen waits behind a jaw-shaped gate."

| Room | Today | Change | Why |
| --- | --- | --- | --- |
| Cage Hall | 768 × 3168, flat ceiling 704, walkways at 288 joined only over the jaw gate | **A rib vault**: ceiling level to 960 over x -256..256 (top_scale 0.6), bone arch beams every 384 springing from the walkway parapets (if K5's round 4 has not added them). **A second overseers' crossing** at mid-hall: floating platform rect(-384, 1248, 384, 1376), base 256, rise 32, like the north one | the hall's height reads; a loop on the walkways and a firing position over the middle cages |
| Bone cages (8) | 448 × 448 boxes, 256 high, flat | Chamfer each cage's back corners by 96 (six-point outline); a 48-high bed of bone and straw (platform 320 × 192, rise 48) at the back; the second cage on each side (w2, e2) **twice as deep** (448 × 640, the cage hall's wall pushed out) for the Hellmaws | the rows stop reading as boxes; the rhythm breaks once per side |
| Alpha's Pen | 12-gon r 640, smooth walls | `rough: {step: 128, depth: 32}` walls (a den, not a room); the **alpha's rock**: platform 8-gon r 224, rise 96, at the pen's north side, where Three-Jaws lies; gnawed bones of big beasts (K6 dressing) round it | the pen as a lair |
| Feed Store | 1440 × 928, skull, trough | **Ichor cask (Endurance)** beside the trough | cask 1 |
| Kennelmaster's Den | 512 × 512 off the east walkway | Unchanged in shape; its north wall gets the secret door | |
| new: Vharg's Stash | - | **Secret**: rect(768, 672, 1152, 1024) at the walkway floor (288), ceiling 576, behind the den's north wall; **ichor cask (Accuracy)** and a Spoils Cage (treasure 6, 3 items) | D02's secret, a reason to climb to the walkway |
| Kennel Gate, Overseer Stair, Walkways | fine | No layout change | |

## D03 The Derelict (9 rooms → 10)

Concept: "An Ancient starship hull broken across a ridge, being digested by the hive. Cold blue emergency light on one
side of each room, warm red rot on the other." CALIBRATION round 4: "the riveted brown cube is a placeholder; make it
read as a ship's engine (Ancient alloy machinery, conduits, a cracked core with flesh through it)."

| Room | Today | Change | Why |
| --- | --- | --- | --- |
| Engine Bay | 1120 × 1024, ceiling 512; K5 is building the drive core, conduits and pillars | Finish what the cube was standing for: a **ceiling level to 768** over the core (top_scale 0.6) so the core stands as a tall machine; split the core into an alloy ring and a **flesh-filled crack** (a second platform inside the ring on the east side, its faces `hh_graft` and `hh_fleshwl`, rise 40 above the ring, as if the flesh were swelling out of it); the east third of the floor a flesh level (rise 16, `hh_fleshfl`) climbing to the crack | the cracked core with flesh through it; the room's two halves (alloy west, rot east) read from the floor up |
| Spine Corridor | 384 × 2176 box, 288 high | The ship's **corridor section**: a path room [[0, -128], [0, 2048]] with `section: {outline: [[-160, 0], [160, 0], [192, 64], [192, 224], [128, 288], [-128, 288], [-192, 224], [-192, 64]]}` (chamfered tube), square ends to the Breach and the Junction, side doorways to the Hold (west) and the Engine Bay (east) | the long room stops being a box; the chamfers carry K5's blue rail on the west and the rot on the east |
| Command Deck | 8-gon r 768, dome | The hull **slid when it broke**: tilt its floor 64 across the room (`floor_plane` through three points: west edge at 0, east edge at -64); a crack across the deck (a 48 step, flesh in the gap) on a line from the Junction door to the north-east | the ridge break shows inside |
| Med Bay | 608 × 288 | Floor broken by the same crack (a 32 step down to the east, flesh in the gap) | the crack runs through two rooms |
| Cryo Bay | 384 × 480 | **Ichor cask (Intellect)** among the burst pods | cask 1 |
| new: Captain's Locker | - | **Secret**: rect 384 × 320 off the Command Deck's north-west side (an `alcove()` of that side, depth 320), secret door in an alloy wall panel; **ichor cask (Luck)** and a Breach Cache (treasure 6) | D03's secret |
| Crew Hold, Junction, Armoury, Hull Breach | fine | No layout change (two bunks overturned in the Hold as platforms at an angle, if cheap) | |

## Order of work

1. Wait for K5's round 4 gate on D01-D03.
2. Per dungeon: the new and reshaped rooms above, the casks, the secret; `oymap validate`; K5's tour again (same
   cameras, plus one per new room); `tests/slice_route.yml` and the map's `playtest.yml` (add the secret and the
   casks to the walk).
3. Entrances and arrivals when K9's Kreegfall exists.
