# Lead review of stage 4: colours in the real game (Claude, 2026-12-18)

Installed and checked in the game: shape, both hands, cloak, clips, far levels, sizes, impact times, validation and the six cleric regression cases are good. Cloth brightness is on target.
**Geometry, weights, clips, UVs, names, cloth ramps of A and B and the LOD chain are frozen.** Only texture values and material factors change now. Pictures: `review/ingame/before/01-close.png` (old model) and `review/ingame/after/01-close.png` (yours), same camera, same light.

## What the game shows

1. **Gold is dull dark bronze** (staff, cuffs, buckle). There is no environment to reflect, and a metallic texel has no diffuse term. Measured: cuff [82,72,46] luma 72, the old model [194,155,88] luma 157; staff shaft [52,47,33] luma 47, the old one [139,108,55] luma 111.
   See "With specular off, also set metallicFactor 0" in `CLAUDE_CREATURE_TEXTURES.md`. Take metallic to 0 or close to it, put the gold into the base colour (worn warm gold after the sprite, darker recesses, painted soft highlight), keep at most a small specular.
   Targets in the close shot: cuff luma 130–155, shaft 100–125, ring 110–150, hue 36–44°, saturation 0.52–0.65. Not flat lemon plastic like the old one: keep your wear and edges.
2. **Skin is grey.** Cheek A [184,144,119] saturation 0.35, B 0.34; the old model 0.46. Target 0.43–0.48 at hue 18–23°, luma A 140–152, B 115–125. Hands, neck and ears move with it, the border gates stay.
3. **Hair is ash brown.** A saturation 0.41, B 0.34; target 0.48–0.55 at hue 28–33° (honey brown of the masters), luma 92–104.
4. **Expression.** The lifted inner brows, pale lids and grey shadow under them make him look mournful, at 2 m more than at 1254 px. Level brows: inner ends down about half of the last change, a little darker and fuller; lids in skin colour, less white around the iris. He is a calm, sure priest.
5. **Belt** too grey: A [109,107,82] has a saturation of 0.25. Saddle brown as in stage 3, saturation 0.5–0.6, luma 85–105. The wooden shaft a little warmer too.
6. **C's trousers and boots** are bluish white: slightly warm pinkish white like the sprite, luma 8–10 % lower, so that folds show. C's trim stays white.

Far levels get the same changes: mean colour per region within 5 % of LOD0, gold included.

## How

For this round you may **reinstall exactly two files yourself** and look at them in the game: `mm6_cle.glb` and `mm6_cle_staff_astra.glb`. Nothing else outside the project folder, and no other model, row or engine file.

    tools/heavy.sh 8 python3 tools/install_model.py <P>/export/mm6_cle.glb --world mm6 --name mm6_cle.glb
    tools/heavy.sh 8 python3 tools/install_model.py <P>/export/mm6_cle_staff_astra.glb --world mm6 --name mm6_cle_staff_astra.glb
    python3 level_generation/creatures/astra_prompts/lead_ingame.py level_generation/creatures/mm6_cle_astra after2 --world mm6 --ids 490,491,492     (also: lod2b --lod 2, lod3b --lod 3)

Iterate until the numbers above are met in the game picture, then judge it by eye: faces, hands and staff of all three tiers cropped and enlarged 4× beside the old model. Measure with fixed boxes, the same for each try, and keep cross hair and background out of them.
Stop after at most five installs and tell me what is left. No Meshy. Leave the last accepted export installed and say its sha256.

Deliver `review/s4b/`: before / after / after2 crops of head, hand with cuff, staff head and belt per tier; heads at 1254 px; the far levels; `review/STAGE4B_REPORT.md` with the table of targets and measured values. Stop.
