# Head shape fix, then the colour round (Claude, 2026-12-18)

The run on `LEAD_REVIEW_S4.md` was stopped on purpose. **The user looked at her in the game and rejected the head shape:** `review/ingame/user_head_shape.png`, arrows at both cheeks. Seen from close by, the face is a wedge from the ears to the chin.
The lead accepted it wrongly: the outline gate in 06 was orthographic and measured face **and neck** together, so it passed.

## A. Cheeks and jaw

**Cause.** Her widest points at jaw height lie far back beside the neck (at z 1460-1444 the widest face point is at y -3 to +8 mm); in front of them the cheek is cut away in a flat plane. The master (`review/jaw_master_model.png`) has full cheeks that carry the width forward
and a broad jaw that runs in one convex curve from below the ear to a wide round chin.

Half widths in mm of the face skin, measured at a depth behind the front of the face at the same height; `dz` = mm below the nose tip (z 1490):

| dz | yours at 40 / 55 / 70 mm depth | target at 40 / 55-70 mm depth |
|---:|---|---|
| 20 | 48.3 / 53.2 / 57.6 | 52 / 59-61 |
| 30 | 45.3 / 49.7 / 53.6 | 50 / 56-58 |
| 40 | 42.1 / 45.4 / 47.7 | 48 / 52-54 |
| 45 | 40.8 / 43.5 / 46.7 | 46 / 50-52 |
| 50 | 38.9 / 40.3 / 43.1 | 44 / 47-49 |
| 55 | 37.7 / 38.9 / 40.6 | 42 / 44-46 |
| 60 | 37.1 / 38.0 / 40.5 | 38 / 40-42 |

The targets come from the master's jaw line in 06 (3.35 px/mm: half width 63 mm at row 640, 60 at 680, 53 at 720, 45 at 765, 27 at 805, chin 824). They are a guide to +-2 mm; a full, soft, natural cheek and a clean jaw line come first.

1. Move vertices only. **Same topology, vertex order, UVs, weights, clips, masks**, so paint and rig carry over. Keep eyes, nose, mouth, ears, hairline, chin height, neck column and the total outline in 06 (+-2 mm) and the profiles. Blend into temple, ear front and neck without a crease. The chin is a little
   broader and rounder; no corner at the jaw.
2. **New gates.** (a) The table, measured on the **face skin alone**. (b) The visible jaw line between face and neck in 06 within 10 px of the master at rows 720-824. (c) **Perspective:** render her, `pfem` and `pman` in one row with the camera at eye height, at 1.0 m and 1.5 m, game field of view, textured: `review/s4c/close.png`. Ratio
   of visible face width at mouth height to that at eye height: hers not below the master's in 06, and she must not look narrower below than either of them. Also 25 degrees turned to both sides. (d) No self-intersection, floor, neck contact and all look samples as before.
3. Rebuild the shadow meshes and LOD1-3 from the new LOD0, normals too. Put your render from the user's camera beside `user_head_shape.png`.

## B. Colour round

All of `lead_briefs/LEAD_REVIEW_S4.md`, with one change: geometry is allowed to change as in part A, and its proof is "everything outside the face, jaw and throat identical; weights, UVs and clips identical everywhere". The calm brows of its point 1 matter most: in the user's
picture they run down to the nose and she glares. On its point 5: the engine draws a thin dark contour round creatures (`CreatureContourDarkness` in `engine/render/ModelRenderer.cpp`), which explains a line along the jaw; check that none is in the textures too, and do not change the engine.

Deliver as in `LEAD_REVIEW_S4.md` into `review/s4c/`, plus `close.png`, the clay `head_pairs.png` and the measured table. Sections "Head shape" and "Colour round" in `review/STAGE4_REPORT.md`. Export to `export/mm6_fmp_astra.glb`. No install, no Meshy, nothing outside this folder. Before you report, look at
`close.png` at full size and ask whether the user's arrows would still point at anything. Stop.
