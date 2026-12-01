# Xeen Giant (`xeen_giant.glb`) triangle reduction: kept (no useful gain), 2026-12-01

Brief: [xeen_reduce_20261201/BRIEF.md](../xeen_reduce_20261201/BRIEF.md) (no-retexture branch, geometry only). Lease
`xeenreduce:giant`; the creature project's own lease (`xeen_giant`) was free. No Meshy, no credits. **Nothing installed or
exported**: the installed model stays as it is.

Source: the installed `assets_source/worlds/xeen/models/xeen_giant.glb` (sha256 3b7dcaea, identical to
`../xeen_giant_claude/export/xeen_giant.glb`); copies in `work/before/` with the hooks and the cooked runtime copy
(`SHA256SUMS`). Installed LOD0 10,353 triangles in the source (11,222 at runtime with the cook's back-face copies);
hooks 384 each, left alone.

## Measured first: protected share 79.7 %

`scripts/sets_giant.py a` (one primitive; the head set is merged into the body atlas at u > 0.5):

| Kept exactly | Faces | Why |
|---|---:|---|
| loose pieces | 3,553 | beard, eyebrow and ear-tuft cards, eyes, tongue, teeth, rope belt, 127 torn flaps (`../xeen_giant_claude/scripts/garments.py`); the brief keeps the beard and face exact, small pieces taper at any cut |
| head-set shell | 1,620 | face, ears and the bald scalp that carries the hair cards (the cranium alone is about 285 faces: about 100 saved at 0.65) |
| hands and fingers + 1 ring | 2,730 | the polish pass's fist grip round the hooks (index curl, 4.5x knuckle stretch) |
| neck seam, soles | 351 | |
| **free** | **2,099** | body shell: torso, arms, legs, trousers (1,803) and feet (296) |

The body was already reduced in its own build (Smart Topology 15.0k -> 10.4k with head and hands protected): thighs carry
30 cm2 per face. Removing every free face would save 20 %; any useful cut has to take most of them.

## Ladder (`scripts/mpqem.py`, pose-aware, chart guard, seam slides; `work/selection_a.json`, `review/ladder_sheet_a.png`)

Body shell at the step ratio, feet 0.9 x step; stop rule at 2.0 m: p99 <= 6 mm, max <= 30 mm, IoU >= 0.98, SSIM >= 0.93.

| Step | LOD0 | Saving | p99 / max mm (worst) | IoU / SSIM | |
|---|---:|---:|---|---|---|
| r70 | 9,701 | 6.3 % | 7.93 / 34.6 (Death:15) | 0.995 / 0.991 | fail |
| r55 | 9,391 | 9.3 % | 14.1 / 40.6 (Hit:6) | 0.989 / 0.985 | fail |
| r40 | 9,121 | 11.9 % | 23.5 / 80.2 (Hit:3) | 0.969 / 0.975 | fail (belly and thighs visibly flatter) |

No step passes, and the largest possible cut stays under the brief's ~15 % bar: **kept (no useful gain)**. A real cut would
need the hands (2,656 faces, 26 % of the mesh) or the beard cards, which the brief keeps exact.

## Scripts

`survey.py`, `survey2.py` (where the faces are), `sets_giant.py`, `tex_extract.py` (guard images), `mpqem.py` (Imp copy with
`MP_MULT`), `import_source.py`, `dump_mesh.py`, `reduce_ladder.py`, `compare_ladder.py`, `run_mp.sh` (the Imp's route,
`mm9_imp_reduce_claude/`). `build_cand.sh`, `build_lods.py`, `viewer_tiers.py` and `lodrepair/` are copies prepared for a
candidate build that was not needed.

Replay: `REA_GLB=level_generation/creatures/xeen_giant_reduce_claude/work/before/xeen_giant.glb REA_NODE=Giant blender -b -P
scripts/import_source.py; blender -b -P scripts/dump_mesh.py; scripts/tex_extract.py; scripts/sets_giant.py a;
MP_CHART=1 MP_SEAM_GROUPS=0,3 MP_GROUPS=0:1.0,3:0.9 MP_MULT=1 SETS=a mpqem.py work/before/xeen_giant.glb 0.7,0.55,0.4`, then
`reduce_ladder.py` (REA_METHOD=texture REA_RATIOS=0.7,0.55,0.4) and `compare_ladder.py` (REA_HEIGHT_M=2.0).
