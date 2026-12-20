# M362 · Stage 6 · Reduce LOD0 to about 8,500 triangles without visible loss

The user asked whether the man can lose some triangles without losing quality. LOD0 is 11,998, right at the brief's
ceiling; the user's guide for clothed humanoids is about 5-8k. Stage 5 (wax repair) is installed: the installed source
`assets_source/worlds/mm7/models/mm7_m362.glb` equals `export/mm7_m362_s5.glb` (sha256 7f466e86…). Copy it to
`work/before_s6/` first. Write the candidate to `export/mm7_m362_s6.glb` and stop before install.

## Target by part (STAGE1B_REPORT table → about)

| Part | Now | Target | Notes |
|---|---:|---:|---|
| Face, eyes, brows, lips, ears | 3,004 | ~2,500 | front of the face (eyes, lids, nose, lips, jaw line, brows) exact; thin only the scalp under the hair, the back of the skull and the ear backs |
| Hair | 1,848 | ~1,300 | keep the three sweeps per side, the eight nape tips and the locks over the ears; collapse flat runs inside locks |
| Hands and nails | 1,716 | ~900 | five separate fingers, knuckle bend loops kept, nails may become painted (texture is already there); grip on the hilt and the Fidget hand on the hilt must still clear |
| Belt, brass, laces | 1,260 | ~650 | studs as low domes of about 6-8 triangles, plainer belt edge, laces kept readable |
| Sleeves, rolls, cuffs | 1,078 | ~800 | puff silhouette and the three bands on the rolls unchanged |
| Shirt, vest, trim | 936 | ~800 | collar and chest opening unchanged |
| Boots and soles | 860 | ~550 | |
| Rapier and hanger | 570 | ~450 | hilt guard and pommel still read |
| Neck, trousers | 726 | ~700 | |

Total about 8,500. These are guides: stop earlier on a part when it shows.

## Keep

The textures are not repainted: keep every UV on its painted chart (collapses along chart edges keep both sides' UVs;
no face may leave a chart). Rig, weights (renormalised), clips, shadow levels, region masks, ramps, materials, specular
flags, bindings and LOD1-3 stay byte-equal unless a LOD needs nothing at all from LOD0 (say so if they do). Weights on
the collapsed vertices come from the surviving ones; no new seams in normals at skin (smooth normals as before).

## Checks before you stop

1. `claude_shared/reduction_uv_audit.py export/mm7_m362_s6.glb work/before_s6/mm7_m362.glb --json review/s6/uv_audit.json`:
   0 LOD0 faces leaving the painted charts. Then `reduction_uv_closeups.py` close-ups of face, hands, belt, hair.
2. Same gates as stage 2 on every clip: no body crossing at half frames, arm and hand gate, grip and Fidget hilt
   contact, stride clearance, head turn at 60° yaw / 35° pitch, closed shells, winding 0 inverted.
3. Side by side, before and after, same light, textured and lit clay: eight views full body, plus close crops of face
   (front and three-quarter), hands, belt, hair from above and behind (`review/s6/compare_*.png`). Silhouette IoU and
   textured SSIM per view in `review/s6/compare.json`. Nothing visible changes at 450 px, and only the expected small
   things up close.
4. `texture_quality.py`, `check_viewer.mjs` on a fresh `review/s6/viewer/`, and the in-game candidate test as in
   stage 5 (nine looks close, heads, head turn), brightness against `review/inputs/luma_before.txt`.
5. `review/STAGE6_REPORT.md`: triangles by part before and after, the checks and the exact replay (`scripts/stage6.sh`).

All work stays in this project: no shared edits, no git, heavy jobs through `tools/heavy.sh`, helpers closed on every exit.
