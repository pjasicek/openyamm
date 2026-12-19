# Lead review of stage 2b (Claude, 2026-12-19), and the order for stage 3

**Accepted and frozen:** all clips, skeleton, weights of the body, sword, body geometry, face, eyes, moustache, collars, capelet, cord. My own measurement agrees with your speed table.

## A. One last geometry point: the hair front (before UVs)

From the front the outline fits, but `above.png` shows why it still reads as a cap: the hair hangs **forward over** the forehead as a straight fringe with a ledge and a shadow under it. The cleric of your own project has it right (`close.png`, third row; `../mm6_cle_astra/scripts/`): the wings spring from the skin at the parting, rise, and fall to the
sides. Build ours the same way with this man's outline (06, 07, 08).
Gates: within 15 mm of the hairline the hair stands at most 4 mm in front of the skin's continued surface, rising smoothly from 0 at the line; from 35° above, at yaw 0 and ±35°, the forehead is visible right up to the hairline with no overhang; the parting is the highest point of the hairline, at least 18 mm above the line's height over the outer eye corners;
no pit or tooth. Re-run head IoU, landmarks, look gate. New `above.png` and `close.png` beside the cleric. **If these gates do not hold, stop and report; no UVs, no credits.**

## B. Stage 3: UVs and textures, as in `BRIEF.md`

1. Order: UVs, `texture_quality.py`, freeze, region mask by geometry (not by paint colour), then claim (`--budget 60`), then one body and one head retexture. Keep both Meshy originals and the job receipts. If a job returns HTTP 402, stop. A second job for the same part only if the first is unusable; say why.
2. **Body regions:** capelet+cape (tier 1), tunic+panels (tier 2), sword belt+sword grip (tier 3), gems (tier 4), and fixed: cord, gold, steel, red inlay and collar, brown leather, charcoal cloth, scabbard. Ramps from the palettes of `mm6_nobl/native_variants/*_777|778|779.png`; show a table with measured sprite hue, saturation and value per region and tier beside yours.
3. **Levels:** the targets of `BRIEF.md`, stage 4, are in the game's light. Start from the installed model's texture means per region, and lift sleeves, trousers and gloves by 25-50 %: in the game they read black. Grain, folds, gold and steel as in `BRIEF.md`. In earlier characters the cloth came out smooth as plastic (1-3 % fine grain in the game, wanted 4-6 %):
   put the grain into base colour and normal map from the start, irregular, surviving ramp and compression.
4. **Cape folds** look evenly spaced from behind: vary fold depth and width in the painted shading and normals (folds 0.70-1.20 of the median), following the geometry.
5. **Head:** age lines, light bags under the eyes, hollow cheeks softly, no dirt; calm brows, light grey; pale green-blue irises with a highlight; silver hair with strands flowing from the parting and a soft painted transition of 6-10 mm at the hairline (single hairs into skin, no hard line); moustache the same silver, slightly yellowish-grey shade under the nose.
   Embroidery on the collar sharp and symmetrical, gold 0 metallic.
6. **Cord:** black and white strands twisted at 35-40 mm, crisp, no smear on capelet or tunic.
7. Sword texture at once: steel with soft edge light, two gold lines, gold guard and pommel, ribbed grip in the tier colour.

Deliver `work/candidate.glb` with the three variants and `work/candidate_sword.glb` (LOD0 is enough), and pictures: each tier from front, back, three-quarter beside its sprite variant; `head_pairs.png` in colour; head at 1.0 and 1.5 m in perspective from three sides beside mage and cleric; hands; clasp, collar and cord; belts and scabbard; greaves and shoes;
cape from behind; the sword; Attack at 0.45 and 0.60 s textured; three tiers together at 4 m; a line-up with the other characters; the maps themselves with masks. Compare with the installed model's `review/ingame/before/01-close.png`. `review/STAGE3_REPORT.md`, credits used, then stop. No install.
