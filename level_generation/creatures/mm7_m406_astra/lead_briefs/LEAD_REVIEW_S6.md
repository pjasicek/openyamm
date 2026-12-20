# Lead brief: reduce LOD0 (2026-12-19)

The installed guard (`export/mm7_m406_astra.glb`, sha256 `b2e64041…`) has 11,688 triangles at LOD0 (body 7,304,
head set 4,384, face 2,092). That is above the house range for a clothed humanoid (about 5-8k). The user asked to try a
lower LOD0 with the house reduction tools. Do this as **stage 5**, then stop with `review/STAGE5_REPORT.md`.
Do not install.

## Route: the house texture-aware reduction, no retexture

Read `level_generation/creatures/RETOPOLOGY_PLAYBOOK.md` (default route and the "No part to rebuild: skip the
retexture" branch, weld rules, thin painted lines, drift lock, held weapons). Copy the scripts from
`level_generation/creatures/mm7_m406_reduce_claude/scripts/`: the old m406 was reduced with them, and
`mm7_m414_reduce_claude/` (Titan with sword) shows the per-region set-up (`m414_sets.py`, `run_ladder.sh`,
`rest_error.py`, `grip_check.py`, `height_check.py`, `texture_drift.py`, `drift_lock.py`). Keep their limits.
Read the README of `mm7_m414_reduce_claude/` first.

- MeshLab quadric decimation that keeps UVs (`decimate_tex.py`), never Blender's Decimate. Source vertices keep their
  source weights (`exact_weights` / `piece_weights`). Weld only duplicates with identical weights.
- The UVs stay the frozen ones, and the body and head maps of stage 4c stay byte for byte. No Meshy.
- Work from your packed master (`work/s4c/m406.blend`) so variants, materials, shadows, viewer and export stay in your
  own chain.

## Budgets: try a ladder, pick the lowest step that looks the same

Run three steps, at about **9,500, 8,500 and 7,500** LOD0 triangles, with per-region ratios:

- **Keep exactly:**
  - the eyes, lids and a 3-texel margin around each opening (the stage 4c paint);
  - lips and nostrils;
  - every finger and the hand, both gauntlets (vertices with hand + finger weight > 0.5);
  - the sword fist and grip contact;
  - the tabard hem rows and side edges;
  - the dye split line and the chevrons: a strip of faces across each painted boundary;
  - knee-cop rims and wings;
  - belt and buckle;
  - helmet spike, rim band, rivet rows;
  - coif bottom edge, armhole edges;
  - soles (lowest 6 cm);
  - the Death and Dead floor-contact points;
  - any vertex pair with different weights at the same spot.
- **Face** on its own at about 0.75-0.8 (2,092 → about 1,600), forms checked in profile and three-quarter view.
- **Most of the cut goes to:**
  - broad plate shells (greave, cuisse and vambrace faces between their rims);
  - the tabard panel interiors;
  - the back and sides of the coif;
  - the mail shirt;
  - the helmet dome between bands;
  - the faces hidden in every pose (`visibility.py`).
- **The tabard lining stays an exact offset copy of the reduced outer panel**, with the same weights (the Meshy cloth
  lining rule). Never decimate the two separately.
- **Shadow LOD0** is rebuilt from the new LOD0. **LOD1-3 stay as they are** (4,998 / 2,020 / 1,202). Rebuild a level
  only if the new LOD0 breaks one of its gates.

## Gates (all on the chosen step; ladder numbers for all three)

- Shape error over every clip, with the playbook's limits for his height. The rest-pose error map (`rest_error.py`)
  must show no spot above the limit on the face, hands or hem.
- `claude_shared/reduction_uv_audit.py <candidate> <current export>`: 0 new escapes at LOD0.
  `texture_drift.py`, then at most one `drift_lock.py` round.
- Grip check: all fist vertices unchanged. The sword clears arms and chest in every clip. Panel and hem contacts as
  in stage 2. Floor audit. Heights unchanged (spike top, dome).
- Your own stage 2-4 checks: 690 pose samples, reimport parity, `KHR_materials_variants` on every primitive, winding,
  viewer (`check_viewer.mjs`).

## Pictures

- Close-ups straight from the GLBs, current vs each step, textured and clay, at the same cameras:
  - face front, three-quarter and profile;
  - both hands with the sword;
  - knees and greaves;
  - the hem front and back;
  - the coif back.
- A 450 px sheet (where LOD0 is seen) with all three tiers.
- In-game private candidate runs (close, look, fight), with 2× crops beside the installed model.

Report a table of each step's triangles per region, the gates, and your pick, with reasons.
