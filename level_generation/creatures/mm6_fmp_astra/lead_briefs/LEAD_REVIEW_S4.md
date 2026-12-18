# Lead review of stage 4 in the game (Claude, 2026-12-18)

Accepted and installed: mesh, clips, binding, LODs, tier masks, skin tone and brightness, hair, wool, hands. She fits the town. **One colour round, textures and ramps only.** Geometry, UVs, weights, clips, node and
material names stay identical in content. No Meshy, no install, nothing outside this folder: the lead's build and test suite are running on the installed model meanwhile.

Look first: `review/ingame/after/01-close.png`, `after/02-near.png`, and `review/ingame/cmp_faces.png` (top old, bottom yours; tiers left to right C, B, A). Means from the same spot and crops (`scripts/lead_luma.py`):

| Region | A Y' / S | B Y' / S | C Y' / S | Target |
|---|---|---|---|---|
| Cheek, sunlit | 166 / 0.39 | 163 / 0.39 | 139 / 0.38 (half shade) | reached, keep |
| Bodice | 69.2 / 0.24 | 59.5 / 0.24 | 51.0 / 0.24 | 80 / 72 / 63, S 0.30-0.34, warm brown |
| Sleeve | 144.6 / 0.36 | 116.9 / 0.36 | 84.4 / 0.34 | A 135-140, the others follow; **S 0.48-0.52**, hue 36-39 degrees |
| Apron | 139.2 / 0.10 | 138.5 / 0.39 | 113.7 / 0.46 | A 145-150; B keep; C 112-118, **S 0.60-0.66, hue 24-28 degrees** |

1. **Expression.** In the game she glares: the brows run down to the nose and are darkest there, the lid shadow joins them, and the whites of the eyes shine pale blue. Level the brows: lower the outer half's peak a little, raise and thin the inner ends, the
   inner third lighter than the middle, soft edges, dark brown instead of black; no shadow between brow and inner eye corner. Whites warmer and about 25 % darker, shaded by the upper lid; iris clearly dark brown; low specular and higher
   roughness on the eyeball so that the sky does not light it. She should look calm and kind at 2 m. Corners of the mouth level, the lips a little less purple.
2. **Blouse** is khaki in the game and near the skin at distance: more saturated ochre, see the table. Keep the weave and folds.
3. **Dress** is too dark and grey: lift and warm it, keep the flecks.
4. **Apron C** is tan: clear ochre-orange as on the sprite (`mm6_fmp/native_variants/*_791.png`), yellow in the lights, orange-red in the folds. Cap, band and bow the same.
5. **Jaw line:** tier B shows a thin dark dotted line along the jaw against the neck (`cmp_faces.png`, middle). The man had the same; use what you found there (`mm6_pman_astra/review/STAGE4_REPORT.md`). Remove it if it is in the textures, say so if it is the game's shadow.
6. Carry everything into the LOD2/LOD3 textures, repeat the 3 % region gate and the mask and border gates.

Predict from the measured numbers above, not from Blender renders: the game's light takes saturation away (blouse texture against 0.36 in the game), so overshoot by that ratio. Export to `export/mm6_fmp_astra.glb`, prove that geometry, skinning and clips did not change,
rebuild the viewer copies. Re-render only `head_pairs`, `head_2m`, `native`, `company` and the three tier sheets into `review/s4b/`, look at them at full size, append "Colour round" to `review/STAGE4_REPORT.md` with the predicted game values. Stop.
