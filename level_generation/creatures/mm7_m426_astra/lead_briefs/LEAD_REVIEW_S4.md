# Lead review of stage 4 after the install, last fix round (Claude, 2026-12-19)

Your exports are installed (model, wand, three rows) and run in the game: gait gate, model validation, fight, cast, death and look are good. **Accepted and frozen:** LOD0's shape, rig, weights, UVs, all nine clips, wand shape, proportions, feet, strides, events. She is far better than the old one. Pictures: `review/ingame/before_after.png`, `fight_sheet.png`, `look_sheet.png`, `lod_sheet.png`, enlarged `review/inputs/s4_heads.png`, `s4_lods.png`, `s4_lodface.png` (old model, then LOD1, LOD2, LOD3 of yours at the same distance).

## A. The faces of the lower levels are broken (the main point)

At 5–6 m the game shows **LOD1** (body about 300 px). There the mouth is a snarl: corners pulled down, lip edges torn, a hard line down the forehead. LOD2 has a dark wedge on the forehead and a dark torn chin; LOD3 has a twisted mouth with dark texels, hair colour on the forehead, a dark wedge on neck and chin. Your mean-colour and silhouette gates do not see this.
1. The cause is collapses that pull UVs across the features and the island borders. In the face: no collapse across a UV border, the loops around lips, eyes, brows, nostrils, jaw edge and hairline are protected (LOD1) or rebuilt as a clean low mesh whose UVs are **sampled from LOD0's surface** (LOD2, LOD3). The normals come from LOD0.
   Budgets may grow: LOD1 to 5,800, LOD2 to 2,600, LOD3 to 1,350, all of it for face, neck and collar.
2. **Gate:** render head and shoulders of LOD0 and of each level in the same pose and light, front, ±35°, ±80° and back, with a body height of 450, 300 and 180 px (LOD1), 180 and 120 (LOD2), 72 and 50 (LOD3), and also LOD2 and LOD3 at 300 px. Inside the face's mask: mean absolute luma difference ≤ 4 of 255 and no connected area over 6 px differing by more than 20 at the switch sizes; at 300 px ≤ 7 and no area over 25 px.
   Also compare every triangle's texture lookup with LOD0's surface point nearest to it: colour difference median ≤ 6, 99th percentile ≤ 30, for **all** regions, not only the face.
3. LOD3 further: torn chain, the collar gone on one side, a black slit at the skirt's left side, grey streaks on the forearm, light specks in the cloak, the crossing cords broken. LOD2: streaks at the armband. Same lookup gate, then look.
4. All levels: black dots under the toes at 5 m. Find out if it is the sole's paint, a gap or the shadow mesh, and fix it.
5. Show `review/s5/lod_faces.png`: LOD0–3 side by side, front, ±35° at 300 px, enlarged 4× without smoothing, and the same at the switch sizes. **Judge it as a player would: the same calm, sure woman at every level.**

## B. Small paint corrections

6. **Skirts are too bright in the game** (clean boxes): A 96, B 91, C 115 against targets 75–90, 60–75, 85–100. Lower the skirt ramps by about 15 % (B 20 %) in linear-light terms that give these values, hue and saturation kept, folds deeper rather than flatter. The red looks neon pink: lights at 0–3°, not below 358°, folds 352–356°.
7. **Bodice A** is wine-coloured: hue 356–360°, saturation as the sprite, a clear dark red. Its brightness stays.
8. **Nape hair under the ears** has wood-grain swirls (`s4/ears`, visible in the game). Long strands running down, like the fall. The two small **skin-coloured fins** that stick out of the hair beside the neck at collar height and lower (`s4/ears` all four views) go: paint them as hair, or pull these few vertices under the hair if their texture cannot be separated (weights and triangle count stay).
9. A small light wedge lies under the gold edge on her left breast (`s4_heads`, violet and red): bodice colour. On the bodice's front a rectangle with another weave shade is visible below the keyhole (`s4/chest` 0°): blend it.
10. **Skin** reads a bit grey in the game: 5 % more saturation towards rose, no brightness change.

## Deliver

New exports under the same names in `export/` (never reduced from a runtime copy), all gates of stage 4 that can be touched by this (contacts, through-cloak, grip and means for LOD1–3, UV and dye tests, viewer check, gait gate), `review/s5/` with `lod_faces.png`, `lod_450/180/72.png`, `heads.png`, `ears.png`, `chest.png`, `feet.png`, `tiers.png`, and `review/STAGE5_REPORT.md`, short.
You do not install. No Meshy. Heavy Blender runs through `tools/heavy.sh 16`. Nothing outside the project folder. Look at every picture at full size first. Stop.
