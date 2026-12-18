# Lead review of stage 1 (Claude, 2026-12-17)

Body silhouette, skirt, bodice, belt, sleeves and shoes: good, keep them. The gates pass, but the head and hands do
not yet look like the masters, and the face and hands are exactly what the user rejected on earlier pfem models
("face is terrible", "hands are terrible"). Stage 1b fixes them before any rigging.

## A. Face (priority 1)
Look at `clay_06/07/08` next to `references_hd/06/07/08` at the same scale: it reads as a blank statue.
- The bridge between the eyes is a wide flat plane; the master has a narrow bridge with the eye sockets set in
  under a soft brow ridge.
- Eyes are horizontal slots with no eyeball: give them real eyeballs (sphere with a slight cornea/iris bulge, or a
  convex eye surface recessed under the lids) and upper/lower lids with thickness and a crease; almond shape and
  tilt as in 06.
- Mouth: a wide smile line. The master has a neutral relaxed mouth, fuller lips, a philtrum and defined lip
  corners.
- Jaw too wide and heavy in front, chin weak; in profile the front of the neck runs straight from the chin with no
  jaw-neck angle. Slim oval face with cheekbones as in 06.
- Method: build the face on proper facial loop topology (MPFB2 female head is the research doc's recommendation,
  §4.3; or your own with the same loops: eye rings, mouth rings, nasolabial loop), warp it to many landmarks, then
  sculpt-by-script passes.
- Gate it harder: ≥ 30 landmarks per head view (06 front, 07 three-quarter, 08 profile: eye inner/outer corners,
  upper/lower lid apex, brow peaks, bridge width at eye level, alar width, nostrils, lip top/bottom/corners,
  cheekbone apex, jaw angle, chin, jaw–neck point, ear top/bottom), max error ≤ 2.5 %; head silhouette IoU against
  06/07/08/09 ≥ 0.93; and a **feature-line overlay** (master edges / landmark marks drawn over the clay at the same
  camera) so you can see shape errors that a point error hides.

## B. Hair
A faceted helmet with pleats, and a bare skin window between the hairline and the band. Rebuild: middle parting,
hair swept back with soft waves; the side masses cover the top of the ears and are wider than the skull as in 06;
the hairline sits at/under the band all round (no skin above the band); a few loose locks at the temples (cards
are fine); the braid a real three-strand plait from the nape with the leather tie, tapering toward mid-back as in
02/09. Smooth shading, no faceting.

## C. Hands
Mittens: tube fingers without knuckles, a short stubby thumb without a thenar pad, a sharp wrist crease, facets.
Use MPFB2's female hand and forearm (the installed model's route, `mm6_pfem_rebuild_claude/scripts/mpfb_arm.py`,
reshaped to your arm) or model to that standard: knuckle bumps, tapering fingers with a nail area, three loops at
each finger joint, a thumb rising from the wrist with a thenar volume, a cupped palm. Gate: finger length ratios
against a real female hand and close-ups of back, palm and side of each hand.

## D. Budget
Rebalance the 12k: face + ears + eyes ≥ 2,500 triangles, hair + braid ~1,500, each hand ~700–900. Take it from the
skirt lining (hidden, can be coarse), the skirt interior rings and any hidden geometry. LOD0 may reach 13k now if
needed; the post-weight reduction brings it back.

## E. Smooth shading
Remove faceting at ears, fingertips and shoe toes; sharp edges only at deliberate creases.

Stop again after stage 1b with `review/STAGE1B_REPORT.md` and the same picture set plus the feature-line overlays.
