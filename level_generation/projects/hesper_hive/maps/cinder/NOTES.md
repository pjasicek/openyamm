# Cinder Reach (`hh_cinder.odm`, map row 9201): notes

Lane O of the Hesper hive slice 1 (`../../lanes/O.md`). Design: the concept page, Region I (`../../concept/site/index.html`),
paintings `o00_arrival`, `o01_cinder_reach`, `o06_cleansed`, `s02_kit`.

## Building and reviewing Cinder Reach

`python3 level_generation/projects/hesper_hive/build.py --maps cinder` rebuilds the Studio map from `gen.py`, installs
it in the isolated Hesper root, reads back the finished terrain heightfield, and writes the encounter scenarios and
terrain weights. The current Studio executable is `openyamm-studio/build-hesper/oymap`.

`python3 level_generation/projects/hesper_hive/maps/bake.py cinder` installs the matching lighting sidecar and bake
recipe after the outdoor decoration models have been installed. `python3 level_generation/projects/hesper_hive/maps/cinder/tools/minimap.py`
makes the 1024 × 1024 native journal and HUD map using the same registered orthographic render as MM6–MM8.

The arrival is (11776, −512, 2016), facing west. The native outdoor return points face away from their doors.
The Crucible opens at (−10752, 5083, 1184), the Kennels at (−14144, 3376, 1184), the Derelict at
(−16464, 16787, 1856), and the Hall of Sins at (1984, 15408, 1504).

From beside the ring, (13950, 260, 2048), yaw 3.01, the north notch opens the view of the molten forks. The lower western lip at (8064, −768, 2048) looks southwest across the basin. The lava surface shines on its own. Hot scoria along the banks casts warm local light onto neighbouring rocks and emits rising embers. The ring casts cool light across its pad, and the breached Fallen Pod lights the inside of its crater. Surface recipes and the cooked materials are recorded in the [terrain index](../../art/terrain/INDEX.md).

`tour.yml` photographs the eleven landmarks. `pod_tour.yml` uses the live gameplay clock to capture the
ruptured shell during the death animation, before the normal corpse fade. Run it from the same isolated desktop game at
`--position -3968 2112 1200 --yaw-radians 2.8501 --pitch-degrees 2.4` with
`--set debug.menu_input_tour_path="$PWD/level_generation/projects/hesper_hive/maps/cinder/pod_tour.yml"`.

## Layout (cells, x east, y south; playable 19..109)

| Place | Where | Form |
| --- | --- | --- |
| Gate Mesa (arrival) | 79..94, 58..74, top 2016 | basalt table with a stepped overlook to the north and a western ramp to (75, 66), with the gate ring at (89, 65) facing west |
| The Fallen Pod | crater (58, 63), r 6 | closed rim ridge 1440, floor 640; the crashed pod in the middle |
| Kennel compound | 31..49, 51..64 | horn palisade on the west, south and east, the crucible crack on the north; rib gate at (45, 64); crucible chimney (D01) by the crack's end, kennel hall (D02) |
| Derelict Ridge | ridge (20,41)-(48,27), crest 2300 | the hull in two pieces across the crest; breach door (D03) on its south flank |
| Hall of Sins | (64.5, 26.5), 7 x 7 cells | stepped basalt ziggurat on a basalt rise (1504); south door (D05); red beam from its top (hidden once Ward I breaks, QBit 120005) |
| Glassfall | 21..54, 73..107 | a dark glass forest crossed by a molten fissure and a dry causeway |
| Strike Field | 76..108, 78..108 | old drop-pod craters on the ash |
| Lava | a forked network from the Brimstone Gap to the Crucible, southern shelves and Glassfall, with a separate outlet beneath the gate overlook | the native lava (lavtyl) rests at 416 within fissures floored at 320 |
| Crossings | natural rock arch (75..69, 68) on the west road; Kreegan rib bridge (80, 49..40) on the north road | bridge structures |
| Creepmire pass (closed) | canyon at x 52..64 on the north edge | a wall of living creep across it at y 22 |
| Brimstone Gap (closed) | east edge, y 32..46 | the lava lake fills the gap; the east road ends at its shore |

## Measurements

The final November 24 native combat run reported 194 living actors on arrival. The map rolls its encounter groups when it populates. The 52-step check covers Beachhead, a live pod
hatching, its permanent stop on death, a vent swarm, a meteor squad and Ashjaw's night disappearance and return.
Its latest log is `output/hesper_hive/O/grounding/final-encounter.log`. The ten separate pod rows preserve their kills across
map changes. Splitting the compound into separate perimeter walls let Studio place the previously missing
guards in the kennel yard.

The southern perimeter leaves a 1,024-unit opening beneath the rib arch. The return walk approaches the Derelict’s weathered Ancient hatch at normal eye height. The Brimstone Gap fire bowl stands on dry ground at (100.875, 46.125), at the end of the road
where the party can read its warning from the west.

### Exterior surfaces and crossings

The final Studio export has 13 BModels, 722 faces, 303 decorations, 46 spawn markers, 33 placed actors, eight chests and zero coplanar overlaps. The Crucible uses one complete 128 × 128 grate in a riveted iron throat. The Kennels and Hall jaw doors each use the full 256 × 256 painting. The Derelict’s 192 × 256 physical leaf fits the complete 256 × 256 stored hatch painting. The same hatch opens from the indoor side. Each entrance retains its native interaction event.

The repeating wall tiles maintain one horizontal and vertical phase across adjoining wall, jamb, sill and vault faces. All 138 same-material joins on the five entrance and hull BModels agree within one logical texel. The eight fixed Hall standards leave clear sight lines down the aisle and across the eastern stair. [Native wall coordinates](../../../../../output/hesper_hive/O/fit_review/panels-final.log) · [Hall sight lines](../../../../../output/hesper_hive/O/fit_review/clearances-after.txt) Lowering the rib bridge’s north landing to the next dry shelf and moving the natural arch’s east foot to the bank crest removed ash crossing the decks. Exposed basalt now covers 97% of the material weight at each foot of the natural arch and feathers back into the approach roads.

The [forty-camera native tour](fit_tour.yml) includes front and oblique door views, river crossings, the tilted Derelict hull, an east-bank cliff and a flat ash–rubble control. The three review sheets use native desktop frames. The [capture manifest](../../../../../output/hesper_hive/O/fit_review/capture_manifest.json) records the executable, map, lighting and weight-image hashes. [Four exterior doors](../../../../../output/hesper_hive/O/fit_review/exterior-doors.jpg) · [Structures and banks](../../../../../output/hesper_hive/O/fit_review/exterior-joins.jpg) · [Terrain transitions](../../../../../output/hesper_hive/O/fit_review/terrain-joins.jpg)

### Terrain contact and foundations

The first November 24 grounding pass inspected the actual opaque underside of each placed decoration, including generated Glassfall and skull fields. The four-native-unit sampling grid follows the game's per-instance scale and facing and both triangles of every crossed 512-unit terrain cell. Local sole faces and narrow tips carry the weight. The hollow of an arch, raised bevels and the translucent plume above a landed pod have their own geometry. For the ten stationary actors the check sweeps the live bulb and burst husk through every heading, out to 213 native units, including the largest scale keyed in the death sequence. Both shell meshes reach the ground in all four LODs. The eleven flying Ashkites remain aerial actors. [Measurement tool](tools/grounding.py) · [Placement contacts](ground_contacts.json)

| Native geometry | Sites | Largest original exposed bearing, units | Largest final exposed bearing, units |
|---|---:|---:|---:|
| Placed GLB decorations, four LODs | 302 | 735.47 | 0.38 |
| Alternate spent vent at its six live positions, four LODs | 6 | 212.69 | 0 |
| Stationary actor pads, both skins and all six clips | 10 | 66.55 | 0 |
| Structural foundations and bridge piers | 12 | 178.06 | 0 |

The northeast tower now seats at least 1.62 units beneath the terrain at its least embedded LOD0 bearing. The rotated legs and hulls use their native orientation. Studio applies the explicit `decoration_feet` points to both fixed placements and generated scatter. Gates remain walkable. The natural arch leaves 583 units above terrain at midspan, with each end embedded at least 64 units. The rib bridge leaves 488 at its middle bay with both ends embedded at least 96. The thirteenth BModel is Ward I’s beam, seated 32 units into the ziggurat roof.

Fifty-eight terrain nodes form the stationary pod and vent beds. The eastern watchtower moved 768 units along the same palisade. The fore and aft Derelict walls gained 224 and 144 units of buried footing, keeping the existing hatch at player height. The ridge cache and Brimstone warning bowl stand on dry shoulders. The lowest bearers on the LOD0 decoration set all penetrate the terrain; the 0.38-unit maximum across all four LODs belongs to a single palisade settlement sample. [Machine-readable results](../../../../../output/hesper_hive/O/grounding/audit.json) · [Before](../../../../../output/hesper_hive/O/grounding/before/support.log) · [After](../../../../../output/hesper_hive/O/grounding/after/support.log)

The [twenty-pose tour](grounding_tour.yml) includes matched downslope and close views of the tower, vent, palisade, skull, ridge pod, cache and rib opening. The GPU renders show how the live vent sits behind the bank from below and rests fully visible on it from above. The final ODM has 13 BModels and 719 faces. The 96 lighting dependencies match, and the 1,024-pixel minimap is registered to map identity `f97bacbc96df6256`. The final native scenarios covered 130 walking steps through the four external portals, 52 encounter steps and 52 cache/vent steps with departure, re-entry and save/load. [Twenty before/after views](../../../../../output/hesper_hive/O/grounding/twenty-views.jpg) · [Bake verification](../../../../../output/hesper_hive/O/grounding/after/bake-check.json) · [Native results](../../../../../output/hesper_hive/O/grounding/gameplay.log)

The later inspection uses the installed visible terrain mesh as well as its physical triangles. It covers all 351 decoration placements at four model detail levels and all eight terrain subdivisions, the alternate vent shells, ten full-turn pod footprints and twelve structural foundations. The Studio fitter samples both surfaces at each bearing point. Four higher banks around the nests are graded and the Derelict’s aft keel extends a further 16 units. The party can still pass under the basalt arch and along the revised Hall approach. [Current footing measurements](../../../../../output/hesper_hive/review/model-quality/grounding.txt) · [Installed photos and walking tests](../../../../../output/hesper_hive/viewer.html#models)

### Spoils Cage seating and access

Studio seats all eight cages from the fixed bowl’s four horn feet. The authored shoulder at Derelict Ridge and the landing at Fallen Pod adjust seven terrain samples. Hall and North Pass occupy level ground clear of their horn spires. Those spires intersected the old chest centres 54 and 70 units above their bases. The chest indices and events retain their original order. The new outdoor positions change the map layout identity and reset Cinder’s local state on first entry with an older save.

The installed fixed bowl clears the terrain by at least 6.16 world units at every chest, across four model LODs and terrain subdivisions 1–8. Every measured sole contacts the ground. At the two relocated caches the open bowl is visible from all 72 measured directions at 480 units, and the native collision geometry leaves a standing approach from each direction. [Foot and chamber audit](tools/chest_seating.py) · [Walking and sight-line audit](tools/chest_access.py) · [Installed measurements](../../../../../output/hesper_hive/review/chests/work/grounding/final-chamber.json)

### Monster density against shipped outdoor maps

Marker counts from `oymap export` of every shipped MM6-MM8 outdoor map, expected actors from map_stats count ranges
(scratch script, 2026-11-23). Late-game comparables: Sweet Water (the MM6 Hive's map) 20 markers / 60 actors,
Kriegspire 33 / 98, Dragonsand 74 / 206, Mire of the Damned 89 / 386, Land of the Giants 66 / 132, Mount Nighon
71 / 142, Shadowspire 56 / 112, Plane of Fire 70 / 140. Median of the late maps: about 65 markers, 140 actors, marker
nearest-neighbour median 1,500-2,400 units.

## Gaps and tool defects

- `oymap validate` warns that `line` and `height` do not apply to `kind: barrier`, though the schema describes a
  barrier along a `line` from `bottom` to `height` (structures.kind). The Brimstone Gap is closed without a barrier:
  the map has no east edge exit, so the lava lake is only a hazard, not a way.
