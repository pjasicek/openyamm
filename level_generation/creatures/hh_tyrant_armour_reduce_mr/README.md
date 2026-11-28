# hh_tyrant_armour_reduce_mr: Ossuary Tyrant bone armour and scythe (lane MR, 2026-11-27)

Triangle budget of the HH Ossuary Tyrant (boss, 25,000 per descriptor): the nine rigid add-ons of
`hh_kreegan_lords_claude` 24,502 -> 15,138 runtime triangles at LOD0 (after the cook's back-face split); the descriptor
33,913 -> 24,549 with the unchanged `hh_pitlord.glb` body (9,411). No credits, no retexture: every LOD0 corner is a
source vertex (position, UV, normal exact), so the painted maps stay valid. Not installed (the lane lead installs).

## Route

1. `scripts/qem.py` (rigid, rest-pose cut-down of the MM9 reductions' `mpqem.py`): half-edge collapse of the source
   LOD0 with seam slides only, open borders only along themselves, the chart guard (`reduction_uv_audit.Charts`) on
   every changed face, a distance guard (cap in % of the part's longest side, per group), tips (corner angles < 200
   degrees) and bounding extremes kept, groups from `scripts/groups.py` (connected pieces by size rank).
   The MeshLab texture collapse (`scripts/reduce.py`, candidate a) put 8 % of the reduced faces off the painted charts
   and shortened spikes by up to 5 % of the part; error-lock rounds only moved the error.
2. `scripts/build_u.sh`: LOD1-3 = the creature project's route (Blender collapse to 0.5 / 0.25 / 0.12 of LOD0, UVs
   kept), taken from a second qem.py pre-cut (fewer Blender collapses: LOD1-3 UV escapes at the source's own
   baseline), with an inverted decimate group on the extremes along 13 directions (LOD bounds kept).
   `scripts/pack.py` swaps only the four meshes into the source part GLB.
3. `scripts/fit_parts.py` (copy): fits as the project does, but the placement comes from the unreduced
   `work/before/ty_*.glb`. **Do not re-run the project's own `fit_parts.py` on the reduced `ty_*.glb`**: it measures
   the part's box over all four LODs and the grip axis from the bottom 15 % of the points, so the fit would move (ribcage
   2 % larger, up to 5 mm).
4. `scripts/fit_cook.sh`: cook into a scratch root (`cook_models.py --source/--output`; the before files reproduce the
   installed runtime byte for byte) and count.

| Part | Groups (ratio, cap % of longest side) | LOD0 export |
| --- | --- | --- |
| helm | skull 0.45 (3 %), horns 0.7 (1 %), horn wraps and teeth kept | 2,999 -> 1,760 |
| ribcage | ribs/sternum 0.45 (1.5 %), skull 0.6, strap 0.55, wraps/studs/straps 0.7 (0.6 %) | 3,500 -> 2,314 |
| pauldron | shell, plates 0.45 (3 %), spikes 0.75 (1 %), skull 0.6, cords 0.7 (0.6 %) | 2,799 -> 1,798 |
| bracer | bones 0.45 (2 %), wraps 0.7 (1 %) | 2,000 -> 1,154 |
| greave | bones 0.45 (3 %), cords 0.7 (0.6 %) | 1,999 -> 1,185 |
| scythe | grip bands kept exactly (both hands, 10 cm margin, `scripts/grip_band.py`), haft 0.65, blade 0.35 (1 %), floor-contact vertices kept (`scripts/low_vertices.py`) | 4,000 -> 2,420 |

Groups stop where the cap stops them (targets are not all reached). Exact settings: `work/ty_*_{u0,u1,w0,w1}_q.json`.

## Gates (`work/gates/`, review `output/hesper_hive/MR/review/tyrant/`)

- UV audit LOD0: 0 escaping faces on every part (source 0); LOD1-3 at the source's baseline (within about 15 faces).
- Scythe lowest point per clip identical to `hh_kreegan_lords_claude/work/tyrant_scythe_floor.txt` (prop_floor.py
  output byte-identical; strike -0.288); left hand to haft identical in every clip; no add-on deeper inside the body in
  any clip (gates.py, 15 Hz); armour lows move up by at most 8 mm and stay over 0.1 m.
- Winding 0 inverted closed parts on all 15 exports; drop-in check (`scripts/dropin_check.py`): nodes, materials,
  images, mesh names and extras identical to the sources.
- texture_quality: atlas 67-70 %, stretch p90 1.28-1.50, spread <= 1.24; fragments 1.7-8.1 % (source <= 0.2 %): the
  collapse splits charts into small islands; the paint is unchanged, so they are not specks.

## Install (lane lead) and rollback

Not in `kc_apply.py` SOURCES/SKINS. Under `flock output/hesper_hive/world_install.lock`:
`tools/install_model.py level_generation/creatures/hh_tyrant_armour_reduce_mr/export/hh_tyrant_<part>.glb --world hesper
--root output/hesper_hive/root` for helm, ribcage, pauldron_l, pauldron_r, bracer_l, bracer_r, greave_l, greave_r,
scythe. Rollback: the same call on `work/before/hh_tyrant_<part>.glb` (sha256 in `work/before/SHA256SUMS`).
