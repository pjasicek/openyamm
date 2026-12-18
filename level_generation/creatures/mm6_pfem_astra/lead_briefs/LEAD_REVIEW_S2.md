# Lead review of stage 2 (Claude, 2026-12-17)

Accepted: the rig, weights, clip choices and the authored shoo. The walk, clasp, hit and gates are good work.
Two fixes before UVs (geometry must be final before stage 3), then stage 3.

## 1d-1. Hair: rebuild the method, not the noise
1c made the crown read as crumpled foil (noise-like grooves), the braid crossings angular, and the temple roots
pinched. Stylised game hair that paints well is built from **locks, not displacement**:
- A smooth scalp shell (the current volume is roughly right) under **lock strips**: each lock a flattened tube
  (elliptic section about 2.5–4 cm wide, 0.6–1 cm thick) swept along a curve from the parting back over the crown
  to the nape, or from the parting down over the ear for the side waves; 6–9 locks per side, slightly overlapping,
  tapering at their ends, each with smooth shading and 1 subdivision-worth of roundness where it matters. The
  grooves are the gaps between locks, never random dents.
- Temple locks: the same ribbon construction, growing from under the side lock (no pinched root).
- Braid: alternating lobes of equal size along a straight-ish centre line that follows the back, each lobe a smooth
  rounded tube segment; every crossing tucks under the next lobe; it grows from the nape tie.
- Rigid on the head bone as now (braid on its chain); check every clip again for hair through the neck, collar or
  shoulders.
- Budget: hair + band + braid 1,600–2,200 triangles; keep the total ≤ 12,000 after the post-weight reduction.

## 1d-2. Death and Dead: the skirt lies down
In Death frames 29–56 the skirt stays a rigid bell on the floor and the camera sees under it to the cut calves and
lining. When she lies on her back, the skirt chains must fall with gravity: the front panel lays down over the legs
toward the floor, the hem rests on the floor all round, the legs stay under the cloth. Check with the robe gate and a
front/three-quarter view of Dead at the party's eye height (1.55 m at 3–5 m): no lining or cut leg visible.

Re-render the head set (06–09, with the 1c set as "before"), Death, Dead and a Standing turntable.

## Then stage 3 (UVs and Meshy textures) of BRIEF.md, completely
- Freeze geometry and weights first. `uv_atlas.unwrap` with the house defaults (PartUV charts, seam pass, sparrow
  pack), the head set (face, ears, eyes, hair, band, braid) separate and denser; gate with `texture_quality.py`
  (atlas ≥ 65 %, stretch p90 ≤ 1.5, fragments ≤ 3 % apart from hair locks), save the layout.
- Claim the Meshy workspace (`--budget 60`), body and head retexture jobs at 4K with the HD masters as
  multiview images as BRIEF.md says; one draw each; a second draw only if a paint is clearly broken (budget).
  Write request JSONs in `requests/` and keep every task id and result in `creature_3d_progress.json`.
- Post-process per the textures doc: 2K once, skin albedo × fine shading where Meshy blotches, region mask + three
  tier ramps measured from the native 786/787/788 pixels (bodice and hem bands only), AO, gentle grade,
  `gutter_fill.py` last; `texture_quality.py` before and after.
- Look: lit renders of all three tiers (front, three-quarter, back), face and hands close-ups, next to the HD
  masters at the same scale; inspect yourself and fix what is wrong.
- Write `review/STAGE3_REPORT.md` and stop before stage 4. Release the Meshy claim at the end.
