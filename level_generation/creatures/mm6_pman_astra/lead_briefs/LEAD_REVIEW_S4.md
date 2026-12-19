# Lead review of stage 4 (Claude, 2026-12-18)

Accepted and installed: mesh, clips, binding, LOD shapes, motion. Walking, fall and forced LOD2/LOD3 look right in the game. One colour
round remains, textures and ramps only. Geometry, UVs, weights, clips, node and material names stay byte-identical in content.

Measured in the game, same spot and crops, old installed man against yours (`review/ingame/before/01-close.png`, `after/01-close.png`,
enlarged faces in `review/ingame/cmp_faces.png`, top row old, bottom row yours; tiers left to right C, B, A). Y' is Rec. 709 on sRGB.

| Crop | Old Y' / S | Yours Y' / S | Target |
|---|---|---|---|
| Cheek A, B (sun) | 179 / 0.37 | 148, 149 / 0.40 | Y' 163-168, S 0.38-0.42, hue unchanged |
| Cheek C (shade) | 98 / 0.33 | 78 / 0.36 | Y' 86-91 |
| Neck A, B, C | 117, 110, 102 | 117, 102, 89 | follows the face gain, no step at the collar |
| Hair A, B, C | S 0.42, 0.46, 0.46 | S 0.34, 0.39, 0.39 | S 0.45-0.50, hue 18-21, Y' as now (+-5 %) |
| Tunic A | 69.8 | 67.2 | keep |
| Tunic B | 64.7 | 58.8 | 63-66 |
| Tunic C | 54.7 | 49.0 | 53-56 |

1. **Skin:** in the game's light it reads grey-brown. Raise the shared skin (face, ears, neck, V, forearms, hands) by one common factor to
   reach the cheek targets. First check whether the darkness comes from paint, occlusion or the normal map on forehead and cheeks, and fix the
   cause: the forehead is clearly darker than the cheeks in all three tiers. Repeat the neck border and hand gates.
2. **Hair:** the copper is lost and single strands flash pale. Put the colour into the highlights, lower the contrast of the light
   strands, check roughness and normal strength so that no strand turns grey-white.
3. **Jaw line:** at tier A and C a thin dark dotted line runs along the jaw against the neck. Find out whether it is in the base colour,
   occlusion or normals, and remove it if it is in the textures. If it is the game's shadow, say so and leave it.
4. **Front seam and V:** the centre seam is nearly black in the game. Lighten it to a normal stitched seam.
5. **Tunic ramps** B and C to the targets.
6. Carry all changes into the LOD2/LOD3 textures with the area-averaged method and repeat the 3 % region gate.

Predict the game values by scaling from the measured numbers above, not from Blender renders. Export again to
`export/mm6_pman_astra.glb`, prove that geometry and clips did not change, rebuild the viewer copies and re-render the head sheets.
Append a section to `review/STAGE4_REPORT.md`. No install, nothing outside this folder, no Meshy. Stop.
