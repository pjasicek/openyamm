# Hesper landmarks (lane K8, map 1 Kreegfall)

Modelled exterior BModels for Kreegfall's landmarks and dungeon mouths (MAP1_PLAN.md: built geometry for
architecture; DECISIONS H-44: Blender GLBs imported by Map Studio as outdoor BModels, `kind: model`, `from: {glb}`).
Lane file: `level_generation/projects/hesper_hive/lanes/K8.md`.

| Path | What |
| --- | --- |
| `lib/lm.py` | bpy helpers: faces with outward winding and per-face planar UVs at one texel per map unit (the face textures' logical sizes), lofts, prisms, ribs and tusks bent in one plane, blobs, arched portals with a door picture, teeth |
| `models/*.py` | one script per landmark (`blender --background --factory-startup --python models/<x>.py`, or `tools/blend.sh`); writes `out/<name>.glb` |
| `landmarks.py` | registry: structure id, GLB, title, door map, `raise`; placement by the door mesh (`at_for_door`) |
| `testfield/` | private test map hh_k8field.odm (id 9298), mount only |
| `tools/kreegfall_k8.sh`, `tools/bake_k8.sh` | private build and bake of K9's Kreegfall with `maps/kreegfall/landmarks_k8.py` hooked in, into `output/hesper_hive/K8/mount` |
| `tools/kreegfall_tour.py`, `tools/capture.sh` | the K2 cameras as an engine screenshot tour |
| `tools/paintover.py`, `tools/paint_all.sh` | Codex paint-overs of a capture (`concept/<shot>/`) |
| `tools/sheets.py` | paint-over against capture sheets, `output/hesper_hive/review/calibration/k8-*.jpg` |

Model rules (GAME_ASSET_MODELLING_GUIDELINES.md as the BModel importer applies them): map units, X east, Y north,
Z up, door modelled facing -Y (the Derelict's breach -X); a foundation skirt below the ground line (`raise` = -skirt);
convex faces only; long thin quads cut across into strips (`Part.face`), which the importer joins back, so no
triangle is a sliver; horns and ribs carry the horn picture once along their length. Budgets: a few hundred faces per
landmark after the importer's joining, the Hall of Sins under 1,500; no mesh over 1,000.

Deviation from the guidelines: no bevels and no normals (BModel faces are flat and the engine lights them per face).
