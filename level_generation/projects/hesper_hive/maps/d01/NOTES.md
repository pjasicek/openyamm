# D01 Imp Crucible (`hh_d01.blv`)

Concept: "the forge-warren where imps are poured from molten pools. Low, round chambers with nest niches in the walls
and a narrow bridge over lava." Boss: the Crucible Mother, who keeps spawning Cinderlings from three vents until the
vents are smashed; each broken vent kills a pulsing light. Reward: Crucible Ember. Directive "Douse the Crucible".

## Source

`gen.py` writes `rooms.yml`, `objects.yml`, `wiring.yml` (never edit those by hand); `project.yml` and
`playtest.yml` are hand-written. Shared helpers: `../common.py`. Surfaces sit in `SURF` at the top of `gen.py`.

## Layout (11 rooms, about 15 minutes)

| Room | Shape, floor | Job |
| --- | --- | --- |
| Chimney Mouth | octagon 960, floor 0, cone roof | arrival, exit door south to Cinder Reach |
| Slag Ramp | 320 × 1000, 12 steps of 16 down | the way down |
| Nest Warren | 12-sided, 1600 across, floor -192, 416 high | Cinderling packs; three nest niches |
| Nest niches ×3 | alcoves behind the warren's NE, NW, SE sides | nests; a chest in the NW one |
| Cooling Pits | chamfered, lava floor at -384 | crust walkway out to an island chest |
| The Span | 768 × 1536, lava at -576 | the narrow bridge (192 wide) to the crucible |
| The Crucible | 16-sided, 2112 across, dome to 832 | boss hall: molten pool (lava top), four posts, three vents |
| Brood Hoard | 640 × 576 behind a chitin seal | the boss chest; the seal opens when the Mother dies |
| Cinder Pens | chamfered side room off the crucible | drudge keepers and a chest |

## Boss mechanics (wiring)

- `evt:enter_crucible` (step) sets `in_crucible`.
- `evt:vent_<n|sw|se>_spawn` (timer 14 s): while the party has entered, the vent stands and the Mother (group 20)
  lives, it summons one slot-1 monster (Cinderling) in front of the vent (group 21).
- Each vent is a destructible (hp 400, stone); `evt:vent_*_broken` turns its pulsing light off.
- `evt:mother_dead` (timer 2 s, once): group 20 dead → crucible light off, hoard seal opens. Douse the Crucible and the
  Embers come from lane W's kill hook on the Mother (no wiring needed).
- `evt:hoard_door`: the seal says why it does not open while she lives.

## Installed map

Map 9211 uses the Hesper hive and lava-crust faces, native animated lava, three live vent decorations with hidden smashed twins, and four horn braziers. Destroying a vent exchanges its model and stops its light and next summon. The vents only summon while the party is in the Crucible. The return door leads outside the Cinder Reach grate at (-10752, 5083, 1184), facing south. Track 93002 plays over the forge ambience.

The private-root Studio audit reaches ten rooms initially and all eleven after the hoard opens. The walking scenario follows the arrival path, crosses the bridge, tests the locked hoard with the Mother alive, waits through a vent spawn cycle, confirms three Cinderlings, breaks the three vents, kills the Mother, checks both Directive bits and four awarded Embers, loots the hoard and walks back to the entry. See `playtest.yml` and the camera positions in `tour.yml`.

## Revision (lane KD2, 2026-11-25; maps/REVISION_D01_D03.md)

20 rooms. The mouth's cone rises into a flue to 1152 (a level on the cone's flat top, crust-lined, an ember glow at
1100, four bone ribs). The warren has five floor niches (0°, 30°, 150°, 210°, 330°) and two raised egg shelves
(floor F1 + 96, a Cinderling spawn each) at 240° and 300°, either side of the ramp's mouth: the revision's 60° and
120° would cut into the Span, which stands 32 off the warren's north side. The Cinder Pens are a round 12-gon
(r 544, so its side fits the 224 doorway) with shallow niches at 90°, 180°, 210° and 270°; behind the west niche's
barred wall (a bone grille) is the secret Slag Cache (`door:slag`, Speed cask, Hoard Gizzard). The Brood Hoard is an 8-gon
reliquary (ceiling 224, cone to 320, stepped chitin piers and bone ribs by maps/kit.py) with the War Coffer on a dais.
The cooling pits' north wall moved 128 north for a stepping stone (64 of lava either side) and a second island with
the Might cask. Chests: Hoard Gizzards and the War Coffer (K6). Cask cogs come from `cog()` (decorations are
numbered by id; new ids start `deco:x_` so the vents keep 4-9). `playtest.yml` also opens the secret, loots the
cache and drinks both casks.

## The Mother's leash (lane CM, 2026-11-28)

The user's IC_1 save: "crucible mother is stuck there basically, doesnt move". Her leash was 800 round her start
(0, 6249), 560 north of the pool, so a party anywhere in the hall's south half, at the bridge mouth or in the pens'
doorway stood out of her reach: she walked to the leash's edge (about 804 from her start in the save) and stood facing
it (`tacticMoveLeavesLeash`). The leash is 1600 now, the whole hall (the bridge's mouth 1,596 from her start, the pens'
and hoard's doors 1,192); she still stays out of the Span and cannot fit the pens (192 high). Test:
`tests/cm_mother_reaches.yml` (from her start she comes to within a few hundred of a party at the bridge mouth and attacks it: she shoots fire and casts Fireball). Imps fly
since H-107 (`tests/cm_imps_fly_d01.yml`).
