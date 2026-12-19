# Lead review of stages 3 and 4 (Claude, 2026-12-19)

**Accepted:** tunic colours in all nine looks, wool, seams, brass, belt, buckle, hair strands, soft beard edge as a technique, skin match of face, neck and hands, variants, clips, reimport, strides and `look` 45/20.
Geometry, rig, clips and UVs of LOD0 stay frozen. **No new Meshy job: everything needed is in `textures/raw/`.** Corrections:

## A. The face: go back to the raw paint (most important)

`raw_paint.png` shows the man of the masters: pores, modelled cheeks, eye sockets, natural lips, brows of hairs. Your graded face (`nine_heads`, `close_paint`) has lost that: flat orange skin, hard black brow shapes, an angry cartoon face.
1. Rebuild the graded face **from the raw paint** and correct it only where needed: the two vertical creases between the brows and the horizontal lines on the forehead (down to 15 % of their contrast), the hair on the ears, the light rim round the eyes. Everything else of the skin detail stays.
   Gate: high-pass energy (sigma 4 px at 4K) of cheek, nose, temple and lower lid at least 85 % of raw; medians match as before.
2. Skin hue and saturation as in the raw paint and masters 06-08, not more orange. Keep the target brightness.
3. **Brows:** the raw hairs with soft ends, thinner towards the outside, inner ends not lower than in 06. The dye's weight follows the hairs, not a filled shape. Compare with 06: he is calm, not angry.
4. Dark fringe on the neck behind the jaw, pale notch and hard line below the ear lobe (`paint_pairs` 08 and 10, `nine_heads` three-quarter): one clean skin surface with a soft shadow under the hair.

## B. Colours of beard, brows and hair

Keep the palettes' character and value, but make it human hair:
- `ac`: burgundy beard -> dark auburn, hue 8-16°. `ca`: maroon -> dark brown, hue 12-22°. `bc`, `cb`: purple-grey -> brown, hue 15-25°. No ramp step of hair or beard has a hue between 280° and 5°.
- `bb`: hair lemon with green shadows -> wheat blonde, hue 42-50°, shadows 32-42°; brows dark blonde, not olive. `bc` sandy likewise.
- `cc`: brows and beard neutral to slightly warm grey, not blue-green.
- `aa`, `ab`: black hair needs a little more form; a soft sheen band on the crown and along the locks, medians within the target range.

## C. Cloth and leather

- **Shoes** show a woven pattern like cloth: smooth leather with a few creases at the instep and stitching; same for the normal map.
- **Trousers:** the fine regular weave makes moire stripes (`details_paint`, knee and hem). Break it up, finer and irregular, half the contrast; folds at knee and ankle a little stronger than now.
- **Tunic:** grain good. The folds under the belt and at the waist may be a quarter stronger, within 0.70-1.20.

## D. LODs

- **LOD1 and LOD2, ankles:** torn spikes of trouser and shoe into each other (`lods.png`, plainly visible at 450 px). Keep the closed ring of the shoe's turned edge and of the trouser end; no crossing in any clip.
- **LOD2:** one eye is smeared. Both eyes, brows and the mouth are readable and symmetrical at 180 px. LOD3: no see-through or smeared buckle shape; belt straight.
- Re-run region means, crown difference and silhouettes.

## E. Pictures

New `raw_vs_graded.png`: raw and graded face, unlit, front and three-quarter, 1000 px each, side by side. New `nine_heads`, `close_paint`, `paint_pairs`, `details_paint`, `lods`, `nine_front`. Judge the face with one question: same man as in 06, in the same mood?
I measure brightness in the game meanwhile and put the numbers into `review/inputs/luma_candidate.txt`. Look for that file before you bake the ramps: if it is there, correct them by it towards the targets of `LEAD_REVIEW_S2C.md`.

Repeat only the gates these changes can affect, run independent jobs side by side within the memory rules.
Export again to `export/mm7_m352_astra.glb`, refresh the viewer, write `review/STAGE4B_REPORT.md`. Stop.
