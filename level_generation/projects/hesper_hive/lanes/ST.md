# Lane ST: stairs on Kreegfall and Vharakesh (2026-11-27)

The user: the stairs to the Hall of Sins (and maybe others) need a jump; the party should walk them.

Work folder `output/hesper_hive/ST/` (risers.py, column.py, plot.py, measure*.py and their runs, stage_cycle.sh,
install.sh, the staged roots and builds).

## The engine's step

Outdoors the party is a sphere of radius 37 (low sphere centred 37 over the feet) plus the 192-high body
(`OutdoorMovementController.cpp`). It steps up (to 128, `maxStepHeight`) only when the sweep's first contact is a
floor face's edge; a contact with a riser (a wall) slides it with no upward part. A riser lower than the low sphere's
centre is met at its top edge, shared by the riser and the tread; a riser at or over 37 is met on its face, a wall.
Measured (scenario movement, no jump): 16 and 32 climbed on the Hall of Sins; 35 off the land failed (the Ossuary
jaw: the riser's top edge won the tie with the jaw's front edge), 37 off the land climbed (the Demon Gate: the tread's
edge won), 32 between two BModel floors failed on Gate Mesa's tiers and on the new Demon Gate flight; 40, 48, 56 and
64 failed. Which of the two coincident edges the sweep meets first is a float tie (face order, winding), so no riser
height is safe. Every flight therefore gets a walking ramp: a slope a few units over the nosings (an invisible face
over visible steps, or a visible slope where it reads as one). Ramps and walkways (the palace stair, the Hive-Ship's
trench, the Gullet) climb reliably. No engine change (MM6-MM8's party collides the same way, sphere 37). For the
engine owners: `collideSphereWithFace` adds edge and vertex sweeps, so a riser's top edge, shared with the tread's
front edge, can win the equal-distance tie as a wall (`faceSlopeTooSteep` then drops the slide's upward part) even
for a riser of a few units; the original MM sweep tests only the projected point and steps over a riser lower than
the sphere's centre.

## Staircases found (installed maps before ST)

| Map | Where | Leads to | Risers | Walks |
| --- | --- | --- | --- | --- |
| Kreegfall | Hall of Sins front stair (hall_of_sins.py) | D05 | 16, 7 x 48, 32 | no (stops at the first 48) |
| Kreegfall | Gate Mesa platform (mesa_platform.py) | the Ancient gate ring | 3 tiers of 64 | no |
| Kreegfall | Derelict breach (derelict.py) | D03 | rubble bed 40 over the land, corridor floor 56 over it | no |
| Kreegfall | Ossuary skull jaw (entrances.py) | D07 | jaw slab 35 to 50 over the sloping land | no |
| Kreegfall | Crucible, Kennels, Spawning Pits, Gullet doors | D01, D02, D04, D06 | none at the door (land, ramps) | yes |
| Vharakesh | Demon Gate stair (demon_gate.py) | D11 | 6 x 64 (the first half buried) | no (stops at the second) |
| Vharakesh | Palace stair (walkway, two sloped flights) | D12 | ramps | yes |
| Vharakesh | Hellforge, Roost, Storm Spire, Palace, Hive-Ship, Brood shaft, Gap return doors | D08-D10, D12-D14 | none (land, ramps) | yes |
| Vharakesh | Rib causeway's land end | D10 road | the land slopes onto the deck | yes |
| Vharakesh | Hornholt hall, kennel and vault doors | sealed doors | plinth 64 (a ledge, no stair) | door reached from the ground |

Not stairs, seen in the walking tests' jumps (left as they are): a Kreegfall horn brazier (fire_bowl_21) and a
scatter rock on the road; Vharakesh's Ruins core flesh mass, a banner and weapon rack in Hornholt, the route crossing
under the palace walkway's first flight. The walk tests only reach within 1,300 of each door and the route sets the
party at the door, so neither climbed these stairs.

## Fixes (sources)

- `level_generation/props/hh_landmarks_claude/lib/lm.py`: `RAMP` (material `hh_stairramp`) and `stair_ramp()`, an
  invisible walking ramp 3 over the second-last nosing, from under the ground at the foot to the last nosing.
  `landmarks.py` maps `hh_stairramp` to an invisible face (`RAMP_TEXTURES`) for the Hall and the mesa.
- `.../models/hall_of_sins.py`: 13 blocks, risers 32, treads 80 (was 8 x 48 on 112; the flight 144 longer, the
  causeway moves with it) and the invisible ramp from the causeway to the top tread.
- `.../models/mesa_platform.py`: six tiers of 32 (each of K8's three split, outer ring 1,070), a visible sloped foot
  ring from the land (1,200, 24 under the ground line) to the first tier, and an invisible cone over the tiers.
- `.../models/derelict.py`: a visible rubble ramp from 16 under the ground line, 704 out, to the corridor floor (96).
- `.../models/entrances.py` (ossuary_skull): the chin as a visible ramp onto the jaw, 500 out from 24 under the
  ground line.
- `level_generation/projects/hesper_hive/maps/vharakesh/landmarks/models/demon_gate.py`: 12 risers of 32 on treads of
  128 (was 6 x 64 on 256; same footprint, dais and origin; treads are half tiles of hh_obsflr now), the invisible
  ramp from 322 in front of the foot, and a buried invisible tile as far behind the dais so the model's bounds keep
  their middle (Studio stands a model on the land under that middle; the ramp alone lifted the gate 80).
  `rows_crown.py` maps `hh_stairramp` to an invisible face.
- GLBs re-exported (`tools/blend.sh`); demon_gate.glb copied into the frozen snapshot `output/hesper_hive/V-O/vl_glb`
  (only that file; the snapshot matched V-L's out/ before).
- New test `tests/st_stairs.yml` (picked up by the Hesper suite): the five flights walked with the forward key
  alone, hostiles round each foot cleared first (an Ossuary monster standing in the jaw stops the walk like a wall).
  Angled and downhill walks measured too (`output/hesper_hive/ST/angles.yml`).

## Rebuild drift (today's oymap, outdoor)

A rebuild of the unchanged Kreegfall project already differs from the installed ODM: every bridge gains 4 small
kerb end faces, and scatter is placed differently (Kreegfall 19 scatter collision models and 7 scatter decorations
moved, Vharakesh 39 collision models), some face attributes in the scene change. Terrain identical. The new bakes
cover it; the seam checks and the walk/route tests run on the rebuilt maps.

## Log
- 19:2x measured every staircase and door approach (movement_segment, no jump; `output/hesper_hive/ST/measure*.yml`,
  traces with OPENYAMM_GAMEPLAY_TRACE_FILE). Drift check: a rebuild of the unchanged Kreegfall project already
  differs (above).
- 19:4x first staged cycle (risers 32, Derelict and Ossuary ramps): Hall climbed, the mesa and the Demon Gate did not
  (BModel risers of 32 stopped the party): invisible walking ramps added (Hall, mesa, Demon Gate), the Vharakesh bake
  of the earlier geometry stopped (own PID). The Ossuary's last stop was a monster in the jaw (trace: actor collider),
  so the test clears hostiles at each foot.
- 20:2x final stages baked (`ST/stage_kreegfall`, `ST/stage_vharakesh`; Kreegfall 20:43, Vharakesh 20:56). Check root
  `ST/check` (assets_dev hard links + both maps): st_stairs passes; angled and downhill walks reach top and foot;
  Hesper suite 70/71 (`ES/ST_check`; mg_implant_drops fails only there: IL's hesper_common.lua of 21:05 came after
  the snapshot, passes on assets_dev, `ES/ST_devcheck`); campaign full 2128/2128 (`V-Q/campaign/full.1795809434.log`)
  and map2 pass (`map2.1795811455.log`); outdoor_joins FAIL 0 both maps (Vharakesh 26 allowed, as before),
  shell_joins 16 as before, texture_joins passes; stale_bakes on the stage root 0.
- 22:17 **installed** Kreegfall (odm, scene, studio, lighting, bake.json) under world_install.lock, orchestrator told
  first. Vharakesh's install queued behind lane SP's Vharakesh bake and was then cancelled (orchestrator, per
  `lanes/MAP_OWNERS.md`: SP owns the final builds of both outdoor maps): assets_dev's Vharakesh untouched by ST.
- **SP's builds carry ST's stairs.** SP rebuilt Kreegfall and Vharakesh from ST's stage (`output/hesper_hive/SP/
  stage_<key>`); checked on its staged ODMs: the Hall (invisible ramp face), the mesa (12 cone faces), the Derelict
  and Ossuary ramps, the Demon Gate (ramp and balancing tile). ST's Kreegfall install stays until SP's replaces it;
  after SP's install, `tests/st_stairs.yml` is run once on assets_dev.
- 23:2x after SP's install (23:24): `tests/st_stairs.yml` on assets_dev passes 30/30 (`output/hesper_hive/ST/runs/
  final`): Hall z 1793 at the door, mesa top, Derelict hatch, Ossuary jaw door, Demon Gate dais. (SP's Kreegfall ODM
  equals ST's, its file was kept; its Kreegfall and Vharakesh bakes and Vharakesh map are SP's.) Lane ST done.
