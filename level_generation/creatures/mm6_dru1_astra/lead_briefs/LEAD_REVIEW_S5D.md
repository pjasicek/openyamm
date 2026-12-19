# Lead review of round 5c in the game (Claude, 2026-12-19): the shape is accepted, five seams are not

5c is installed as v5 (`export/mm6_dru1_astra_v5.glb`). Beside the peasant woman in the game she holds up (`review/ingame/pair_v5.png`, `faces_v5.png`). **Frozen now:** face shape and expression, eyes, brows, lips, bodice and chest, hair length and outline, arms, clips. Very good round.

What shows at talking distance is in `review/lead_s5/lead_5c_spots.png` (top: the game at 5x; bottom: your own sheets). These are seams of paint or normals, made by the repacking and the shortening:
1. **Straight cut across the front locks at chin height**, seen on her right lock (top left and middle, bottom left and middle): above it dark with strands, below it lighter and blurred, with a ruler-straight border.
2. **A second straight cut at the height of the torc**, on both locks (top left, bottom right): below it the hair turns dark at once.
   For both: strands, colour, sharpness and normals must run through without a step. Wave lines continue across the border. Use one continuous piece of the hair paint along each lock, or repaint across the border; a blur over the line is not a repair. The lower half is as sharp as the upper (fine detail within 15 %).
3. **Thin dark line right across under the chin**, where the new face meets her neck (top row). Either the normals or the paint of the join, or the chin's own edge with the engine's outline. Find out which and say so. The shade under the jaw goes softly into the neck.
4. **Forehead:** a rectangle of another skin tone with straight edges left and right, at the old headband's height, and in the game a short horizontal stroke in the middle above the brows. One even skin from brow to hairline, no edge, pfem's fine grain kept.
5. **A small triangular crease above the inner end of her left brow** and an angular shadow border at the brow in side light (bottom left). Smooth normals there; move vertices by at most 1 mm.

Also look once over the whole head for the same kind of fault: temples, behind the ears, hair along the cheek, back of the locks, inner side of the hood. Same check at LOD1 and LOD2.

**Gates:** across every UV border and every joined edge on face, neck and front hair, colour step ≤ 3 % and normal step ≤ 3° in the cooked model, in all three tiers; no straight light-dark border longer than 8 mm in a flat-lit render of the paint; everything that is frozen bit-identical in position, clips and, outside the named places, in paint.
A Meshy draw for the hair is allowed (10 credits, at most one) if the repair by hand stays visible. Judge it yourself at 5x in side light, in front light and from above, at 0°, ±40° and with the head turned 45°, beside v5.

**Deliver** `work/s5d/candidate.glb`, `review/s5d/spots.png` (each of the five places, v5 beside new, 600 px), `faces.png`, `look.png`, `levels.png` as in 5c, the measurements, gait and winding, and a short "Round 5d" in `review/STAGE5_REPORT.md`. Do not write into `export/`. No install, nothing outside this folder. Then stop.
