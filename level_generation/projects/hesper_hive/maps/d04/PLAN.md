# D04 Spawning Pits (`hh_d04.blv`, map 9214): plan

Lane K3, 2026-11-25. Build source for `maps/d04/gen.py`: the outlines and heights in `plan.py` (run it after any
change: it checks every opening the way the Studio builds one, redraws `plan.svg`/`plan.png` and rewrites the tables
below). Concept: "Stepped pits of glossy eggs in red-orange fluid under catwalks of bone. The eggs hatch when you come
near." Fight: the Brood Mother; her clutches hatch in waves, so burn the egg clusters first or fight everything at
once. Reward: Brood Pearl. Directive "Crack the Clutch".

![plan](plan.png)

## Purpose and size

- **Size class S** (slice-1 S dungeons have 9-16 rooms and 4,500 × 7,000 units). Target 15-25 minutes.
- <!-- stats -->
16 rooms (1 secret), 17 links; footprint 4,448 × 9,100 units; floor area 16.3 million square units; floor heights -768, -512, -480, -256, -224, -96, 0.
<!-- /stats -->
- Walking levels: the entry (0), the hall ring (-256) with the hall's rear gallery (-96), the pit ledges (-512), the
  Lesser Pit's floor (-768) under its bone catwalk (-96), and the Brood Nest (-96).
- **Matched to lane K2's paintings** (`concept/kreegfall_art/d04/`): d04_a is the Descent (2), d04_b the Spawning
  Hall (3: four octagonal egg pits, cross walkways, rear gallery with a stair and the horned iris), d04_c the Brood
  Nest (15: ribbed dome, raised-rim pool, tusk ring, hanging egg sacs, rear dais).
- **The loop:** Spawning Hall → Hatching Cells → Slime Stair → Brood Ledge → Lesser Pit → Crawler Den → Crawler Ramp
  → Feeding Run → Spawning Hall. The critical path goes straight over the pit on the catwalk; the loop and the pit
  floor hold the loot.
- **Vertical moments:** the long descent; the catwalk over the Lesser Pit with the eggs 672 below and the terraces
  either side. Dropping off the catwalk is a one-way shortcut to the pit floor's chest; the terraces' flights and the
  side ledges lead back up.
- **Secret:** the Egg Vault behind the Hatching Cells' west wall (a cask and the best chest before the boss).

## Themes

Every theme follows CALIBRATION round 4: no texture on more than about 45 % of a room's wall area; chitin as the
structure, flesh between, basalt at the base, bone ribs on the larger ceilings. `hh_fleshcm` is lane K5's calm flesh
(art `hh_flesh_calm`, installed 2026-11-25).

| Theme | Wall | Bands and ends | Floor | Ceiling | Door/reveal |
| --- | --- | --- | --- | --- | --- |
| `chitin` | `hh_chitpan` | band 64 `hh_basblk` | `hh_chitfl` | `hh_skin` | `hh_iris` / `hh_chitgir` |
| `membrane` | `hh_skin` | band 96 `hh_basraw`; ends 64 `hh_chitgir` | `hh_chitfl` | `hh_fleshcm` | `hh_iris` / `hh_chitgir` |
| `brood` | `hh_fleshcm` | band 96 `hh_basraw`; ends 64 `hh_chitpan` | `hh_chitfl` | `hh_skin`, bone rib beams every 384 over rooms wider than 768 | `hh_iris` / `hh_chitgir` |
| `nest` | `hh_skin` | band 160 `hh_fleshwl` (the busy flesh as an accent) | `hh_lavacrt` | `hh_fleshcm` | `hh_iris` / `hh_chitgir` |
| `pit` | `hh_basraw`, `rough: {step: 128, depth: 32}` | band 384 `hh_basraw`, above it `hh_fleshcm`; ends 64 `hh_chitpan` | ichor (`hh_ichor`, K10's liquid; until it exists `lavatyl` with `liquid: liquid`) | `hh_basraw` | `hh_iris` / `hh_chitgir` |

K2's paintings set the mix: polished triangle-tiled chitin floors (`hh_chitfl`) almost everywhere, chitin pilasters
framing flesh panels on the walls, bone ribs across every vault, glow only from ichor, eggs and fire bowls.

Catwalks and bridges: floating platforms (`base`, `rise: 32`, `bottom_surface`) in `hh_bone`, top `hh_chitfl`, as
D02's overseers' crossing. Green accent veins (concept): the egg clusters' own glow and the green lights beside them;
no green elsewhere.

## Rooms

Heights are absolute z; a slope gives the floor at its far side (`→`). Contents name monsters by family
(`world/source/monsters.yml` or the planned families), chests by model and treasure level, lights with their source.

<!-- rooms -->
| # | Id | Name | Outline (units) | Floor | Ceiling | Theme | In it |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `room:canal` | Birth Canal | 768 × 640 | 0 | 384 | chitin | Arrival; exit door in the south wall to Kreegfall. 2 fire bowls flank the exit (light 600, orange). 1 Brood pack (slot 1, 3). |
| 2 | `room:stair` | The Descent | 448 × 1024 | 0 → -256 (n) | 384 | membrane | Painting d04_a. Ramp down to the north (no steps). Egg niches in both walls: four wall panels 192 × 256 of the busy flesh, each with an egg-sac decoration glowing red (light 300, [255, 90, 50]) at y 250, 650 on each side. The iris to the Spawning Hall at its foot. |
| 3 | `room:gallery` | Spawning Hall | 1792 × 1536 | -256 | 448 | brood | Painting d04_b. Rib vault (bone beams E-W every 384). Four octagonal egg pits (8-gon r 240, levels at -352, ichor floor) at (±448, 1440) and (±448, 2112), one egg cluster in each (hatch on entry, 2 Brood each); the floor between them is the cross walkway. Rear gallery: level rect(-896, 2368, 896, 2624) at -96, parapet 48 of bone along its south edge, a flight up at its west end from (-760, 2180) to (-760, 2368). The horned iris to the Lesser Pit is in the north wall at the gallery level (sill 160). Chitin pilasters (ends 64) frame flesh panels. 2 Brood packs (slot 1). Lights: the four pits glow (height -330, 600, [255, 90, 40], pulse), a fire bowl each side of the iris (450). |
| 4 | `room:cells` | Hatching Cells | 896 × 768 | -256 | 128 | nest | Low nest room. 1 Brood pack (slot 1) and 1 crawler pack (slot 2). Green nest glow in both niche mouths (450). The Egg Vault's secret door is its west wall. |
| 5 | `room:niche_w` | Nest niche | 288 × 224 | -224 | 32 | nest | Hoard Gizzard chest (treasure 5, 2 items). |
| 6 | `room:niche_e` | Nest niche | 288 × 224 | -224 | 32 | nest | Egg litter; empty. |
| 7 | `room:vault` | Egg Vault *(secret)* | 704 × 512 | -256 | 160 | nest | Ichor cask (Personality, sulphur yellow). Hoard Gizzard (treasure 6, 3 items, 2,000 gold). 1 fire bowl (500). |
| 8 | `room:slime_stair` | Slime Stair | 384 × 1287 | -512 → -256 (s) | 128 | membrane | 8 steps of 32 rising south to the Hatching Cells (floor -512 at its north end). |
| 9 | `room:ledge_w` | Brood Ledge | 929 × 496 | -512 | -64 | brood | West ledge of the Lesser Pit. Ichor cask (Endurance, sickly green). 1 crawler pack (slot 2). |
| 10 | `room:run` | Feeding Run | 896 × 768 | -256 | 128 | brood | Gnawed carcass on a trough (platform rect(1344, 1344, 1696, 1472), rise 48). 2 crawler packs (slot 2). 1 fire bowl (600). |
| 11 | `room:ramp` | Crawler Ramp | 384 × 1287 | -512 → -256 (s) | 128 | membrane | Ramp (no steps) rising south (floor -512 at its north end). |
| 12 | `room:den` | Crawler Den | 929 × 496 | -512 | -64 | nest | East ledge of the Lesser Pit. Hoard Gizzard (treasure 5, 2 items). 3 acid crawlers placed (HH Crawler B). Green vein glow (500). |
| 13 | `room:lesser_pit` | The Lesser Pit | 1854 × 1854 | -768 | 448 | pit | The vertical moment. Bone catwalk N-S at -96 (floating platform x -128..128, base -128, rise 32, bone underside) from the south iris to the north doorway, 672 above the floor. Terraces at -512: the 12-gon west of x -480 and east of x 480 (levels), each with a flight from the pit floor (-768). Pit floor: 3 egg clusters at (-280, 3272), (300, 3292), (-300, 3912) in shallow ichor beds (levels at -800). Hoard Gizzard on the floor at (300, 3912) (treasure 5). Lights: 3 bed glows (height -760, 800, pulse); the catwalk is dark. |
| 14 | `room:bridge` | Bone Bridge | 896 × 768 | -480 | 384 | pit | Ichor channel (liquid, acid: 10 Body damage every 2 s in it). Bone bridge x -128..128, base -128, rise 32 (top -96), from wall to wall. 2 channel glows (height -460, 700, pulse). |
| 15 | `room:mother_pit` | The Brood Nest **(boss)** | 2510 × 2510 | -96 | 896 | pit | Painting d04_c. Ribbed dome (ceiling level 1280, top_scale 0.35; bone beams from the walls to the crown). The raised-rim pool: 12-gon r 640 at the centre, level at -160 (ichor), its rim a parapet 64 high and 48 thick with two gaps (west and east, 192 wide). A ring of twelve bone tusks (decorations, K6) at radius 760. Six egg clusters (groups 41-46) at radius 960 between the tusks. Hanging egg sacs from the ribs (K6 dressing). The Brood Mother (boss, group 40) in the pool. Rear dais before the Hoard: platforms rect(-384, 7480, 384, 7820) rise 48 and rect(-320, 7560, 320, 7820) base 48 rise 48 (two steps, top 0). Lights: the pool (height -120, 1400, [255, 80, 40], pulse 0.25), each cluster (450, green, off when it dies), 2 fire bowls on the dais (600). |
| 16 | `room:hoard` | Brood Hoard | 576 × 576 | 0 | 384 | chitin | Sealed by living chitin until the Brood Mother dies. War Coffer (treasure 6, 4 items, 6,000 gold). 1 fire bowl (500). |
<!-- /rooms -->

### Outlines

`rect(x0, y0, x1, y1)` and `ngon(centre, corner radius, sides)` are `maps/common.py`'s; the 12- and 16-sided rooms use
`ngon` with its default `flat=90` (flat sides face north, south, east and west, so their openings are square to the
compass).

<!-- outlines -->
| # | Outline points (x, y), counter-clockwise, or the build call |
| ---: | --- |
| 1 | `[[-384, -640], [384, -640], [384, 0], [-384, 0]]` |
| 2 | `[[-224, 32], [224, 32], [224, 1056], [-224, 1056]]` |
| 3 | `[[-896, 1088], [896, 1088], [896, 2624], [-896, 2624]]` |
| 4 | `[[-1824, 1216], [-928, 1216], [-928, 1984], [-1824, 1984]]` |
| 5 | `[[-1760, 960], [-1472, 960], [-1472, 1184], [-1760, 1184]]` |
| 6 | `[[-1280, 960], [-992, 960], [-992, 1184], [-1280, 1184]]` |
| 7 | `[[-2560, 1344], [-1856, 1344], [-1856, 1856], [-2560, 1856]]` |
| 8 | `[[-1888, 2016], [-1504, 2016], [-1504, 3303], [-1888, 3303]]` |
| 9 | `[[-1888, 3335], [-959, 3335], [-959, 3831], [-1888, 3831]]` |
| 10 | `[[928, 1216], [1824, 1216], [1824, 1984], [928, 1984]]` |
| 11 | `[[1504, 2016], [1888, 2016], [1888, 3303], [1504, 3303]]` |
| 12 | `[[959, 3335], [1888, 3335], [1888, 3831], [959, 3831]]` |
| 13 | `ngon((0, 3583), 960, 12)` |
| 14 | `[[-448, 4542], [448, 4542], [448, 5310], [-448, 5310]]` |
| 15 | `ngon((0, 6597), 1280, 16)` |
| 16 | `[[-288, 7884], [288, 7884], [288, 8460], [-288, 8460]]` |
<!-- /outlines -->

## Connections

Every wall link below passes the plan check (parallel facing walls 32 apart, shared stretch longer than the opening).

<!-- links -->
| From | To | Kind | Width | Where (x, y) | Note |
| --- | --- | --- | ---: | --- | --- |
| 1 Birth Canal | 2 The Descent | opening **critical** | 256 | 0, 16 |  |
| 2 The Descent | 3 Spawning Hall | iris door **critical** | 256 | 0, 1072 | Painting d04_a's iris at the foot of the descent. |
| 3 Spawning Hall | 4 Hatching Cells | opening | 224 | -912, 1600 |  |
| 3 Spawning Hall | 10 Feeding Run | opening | 224 | 912, 1600 |  |
| 4 Hatching Cells | 5 Nest niche | opening | 224 | -1616, 1200 |  |
| 4 Hatching Cells | 6 Nest niche | opening | 224 | -1136, 1200 |  |
| 4 Hatching Cells | 7 Egg Vault | secret door | 192 | -1840, 1600 | Membrane leaf in the wall texture; perception 15. |
| 4 Hatching Cells | 8 Slime Stair | opening | 224 | -1664, 2000 |  |
| 8 Slime Stair | 9 Brood Ledge | opening | 224 | -1696, 3319 |  |
| 9 Brood Ledge | 13 The Lesser Pit | opening | 256 | -943, 3583 | Onto the west terrace (-512). |
| 10 Feeding Run | 11 Crawler Ramp | opening | 224 | 1664, 2000 |  |
| 11 Crawler Ramp | 12 Crawler Den | opening | 224 | 1696, 3319 |  |
| 12 Crawler Den | 13 The Lesser Pit | opening | 256 | 943, 3583 | Onto the east terrace (-512). |
| 3 Spawning Hall | 13 The Lesser Pit | iris door **critical** | 224 | 0, 2640 | Horned iris from the rear gallery onto the catwalk: sill 160 (at -96). Opens both ways. |
| 13 The Lesser Pit | 14 Bone Bridge | opening **critical** | 224 | 0, 4526 | Catwalk to bridge, at -96. |
| 14 Bone Bridge | 15 The Brood Nest | opening **critical** | 256 | 0, 5326 | Onto the nest floor (-96). |
| 15 The Brood Nest | 16 Brood Hoard | sealed until the boss dies **critical** | 224 | 0, 7868 | From the dais top (0); opens when group 40 dies. |
<!-- /links -->

Graph (critical path in bold):

```
**1 Canal → 2 Descent → (iris) 3 Spawning Hall → rear gallery → (iris) 13 Lesser Pit catwalk → 14 Bone Bridge → 15 Brood Nest → (sealed) 16 Hoard**
3 ↔ 4 Hatching Cells ↔ 5, 6 niches;  4 ↔ (secret) 7 Egg Vault;  4 ↔ 8 Slime Stair ↔ 9 Brood Ledge ↔ 13 (west terrace)
3 ↔ 10 Feeding Run ↔ 11 Crawler Ramp ↔ 12 Crawler Den ↔ 13 (east terrace)
```

## Monsters

Map slots (lane W, `world/source/maps.yml`): slot 1 `HH Brood` tier 3, groups of 3-5, weight 60; slot 2 `HH Crawler`
tier 3, groups of 2-4, weight 40. Placed: the egg clusters, three crawlers in the den, the Brood Mother.

Planned rows (requests to W and K7; levels on the Creepmire's Threat II band 55-85):

| Row | What | Level | Notes |
| --- | --- | --- | --- |
| `HH Brood` A/B/C | Brood Spawn, Brood Warrior, Brood Stalker | 55 / 65 / 75 | the hatchlings; fast, weak alone |
| `HH Crawler` A/B/C | Acid Crawler, Bile Crawler, Corroder | 50 / 60 / 70 | acid spit (Water/Body), slow |
| `HH Egg Cluster` | stationary actor, no attack | 55, hp ×3 | **not** fire-immune (fire ×1.5): "burn the clusters" must work. Like the spawn pods (H-5, H-11) |
| `HH Brood Mother` (boss row) | The Brood Mother | 100, hp ×5, xp ×5 | slow, big melee, acid spit; never leaves the pit (leash 900) |

Counts when the map fills: about 45 at the start (eight spawn markers, 13 clusters, 3 placed crawlers, the boss), up to
17 more hatchlings if no cluster is burnt first, and the Nest's waves.

## The boss: the Brood Mother, step by step

1. **Entry.** The party crosses the Bone Bridge into the Brood Nest (-96). Step event on the nest's floor (once):
   "The Brood Mother lifts her head from the pool. Six clutches stir round her." Sets map variable `in_pit`.
2. **The read.** From the doorway the six clusters glow green in a ring outside the tusks, each with its own small
   green light; the Mother sits in the raised-rim pool at the centre; the Hoard's seal is behind the rear dais.
3. **Waves.** Every 12 s while `in_pit` is set and the Mother lives, each living cluster hatches two Brood next to
   itself (six events `evt:clutch_<k>`, condition `{all: [{map_var: in_pit}, {not: {kills: {group: 40 + k}}},
   {not: {kills: {group: 40}}}]}`, effect `summon {slot: 1, count: 2, group: 47}` at the cluster).
4. **Burn the clutch.** A cluster (group 41-46) dies to about 3 Fire Bolts; its light goes off (`evt:cluster_<k>_dead`,
   timer 2 s, once) and the room darkens one step, as D01's vents do. Killing all six first leaves the Mother alone.
5. **The Mother.** Slow, heavy melee and an acid spit; she stays within 900 of the pool (inside the tusk ring and
   a little beyond). The tusks are cover against her spit; the rim's two gaps are where she comes out.
6. **Death.** `evt:mother_dead` (timer 2 s, once, `kills: {group: 40}`): the pool light drops to half, the hatching
   stops, the chitin seal of the Brood Hoard opens, text "The Brood Mother is dead. The seal over her hoard sags open."
   Lane W's kill hook completes Crack the Clutch, sets `d04_cleared` (120034) and pays the Brood Pearl.

The earlier hatchings use the same rule once: the four Spawning Hall clusters hatch two Brood each when the party
first steps into the hall (`evt:gallery_hatch`), and the three Lesser Pit clusters hatch three each when the party
first steps on the catwalk (`evt:pit_hatch_<k>`, condition: that cluster alive). A party that burns them from the
doorway first meets no hatchlings: the lesson for the boss. The hall's clusters sit in the octagonal pits of
painting d04_b, so they read as targets from the iris.

## Wiring list

`evt:arrive` (load, once: "The Spawning Pits. Something below breathes in time with the eggs."), `evt:exit`,
`evt:gallery_hatch`, `evt:pit_hatch_1..3`, `evt:nest_enter`, `evt:clutch_1..6`, `evt:cluster_1..6_dead`,
`evt:mother_dead`, `evt:hoard_door` (locked text "Living chitin. It will not open while the Brood Mother lives."),
`evt:acid_on` / `evt:acid_off` / `evt:acid` (the Bone Bridge channel: a 2 s timer does 10 Body damage while
the party's feet are on its floor, `maps/pools.py`; stepping into it says the line), the chest events, and the two casks
(`Hesper.drinkCask('personality')`, `Hesper.drinkCask('endurance')`: lane W/K10's cask hook; once each).

Doors: `door:hall_iris` (descent to hall) and `door:pit_iris` (rear gallery to pit), irises that open both ways
(`auto_close_seconds: 6`), `door:hoard` (sealed),
`door:vault` (`secret: true`, the room's wall surface). Floors: `floor:bridge_channel` and the pool levels `liquid`
(ichor does not burn).

## Directive hooks

- **Crack the Clutch** (W, new): `when: {killed: [brood_mother]}`, items Brood Pearl, sets `d04_cleared` 120034.
  No map wiring.
- Autonote on first entry (optional): "The Spawning Pits under the Clutch Fields."

## Paint targets (lane K2)

K2 has painted the Descent, the Spawning Hall and the Brood Nest (d04_a-c); the builder blocks them out from those
cameras: d04_a from (0, 100, eye) looking north; d04_b from the hall's south iris (0, 1150, -256 + eye) looking north
at the rear gallery; d04_c from the bridge doorway (0, 5400, -96 + eye) looking north at the pool and dais. One more
target is worth a painting:

1. **The Lesser Pit** from the catwalk's south end at (0, 2750, -96 + eye) looking north and down: the bone catwalk
   over the pit, the two terraces, the three egg beds glowing 672 below.

## Requests and open questions

- **W:** map row 9214 (slots above), the four new monster rows, Crack the Clutch, the cask hook.
- **K6/K7:** the egg cluster actor (glowing green, a burst state on death), the Brood and crawler families, the Brood
  Mother. **K10:** the ichor liquid.
- **Taken without asking:** egg clusters are stationary actors, not destructible decorations, so the existing
  `kills: {group}` test drives the waves and a cluster can be burnt by spells (the concept's "burn the clusters");
  the pod rows (H-5) are the precedent. The ichor is not damaging in the pits (you wade it); only the Bone Bridge
  channel is acid, so falling off the bridge costs something.
