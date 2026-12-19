# Lead review of round 2c and the body paint (Claude, 2026-12-19): body paint fixes, hair finish, head paint, then stop

**Accepted:** the hair construction from the parting to the mouth, forehead arch, cloak edge, claim and first draw, tier hues and the wool mean, region IDs, body UVs, all clips. Keep `review/s2c/` and `review/s3/`; new pictures go to `review/s3b/`.

## A. Body paint: correct, but too smooth and too flat. She looks like plastic beside 01.

Measured on your own sheets (master / yours): scales Y spread 35 / 20, thigh spread 11 / 1.1, boot spread 13 / 10 with saturation 0.81 / 0.98, belt spread 7 / 3. Means are fine; keep them (brightness targets of the last review stay). What is missing is contrast inside each material. Take it from the raw 4K draw and the masters, not from a formula.

1. **Scales.** Pits are right, but each scale glows orange and its stud has a dull green-grey centre. Wanted as in 01: dark brown scale (hue 15-18, saturation about 0.65), lighter lower lip, black gap, and one small stud with a light copper top and a dark ring. The raw draw has better studs than the final. Spread 30-36. Remove the straight cuts where
   projections meet (`panel.png`: vertical steps at both sides of the panel, a diagonal one at the right hip, horizontal steps under the belt). Blend along scale gaps only.
2. **Skin.** Restore the draw's own variation (spread 5-9 on the thigh): slightly darker sides of the form, warm knees, knuckles and elbows, collar bones, a soft line between the breasts, all low-contrast. No hard line. **Nails:** now square light blocks; make them small ovals as in 01 with a thin darker rim. The finger creases on the palm are stripes; halve their strength and fade the ends.
3. **Gold.** Buckle, side discs, trim and armlets are flat peach. Same mean, but with the raw draw's and the master's light/dark: bright upper edge, dark brown recess, worn spots; discs with the cracked relief of 01. The trim's border with the belt leather is a sawtooth (`belt.png`, `chest.png` torc): redraw that border at 4K as a clean line with a thin dark contact line.
4. **Boots, bracers, belt.** Saturation 0.78-0.85. Your crease and seam lines are lighter than the leather, they must be darker; add the fine grain and the ankle folds of 01 and a darker sole edge.
5. **Cloak.** One long dark line runs down the left back panel (`cloak_back.png`): it reads as a drawn seam, remove it. Fold contrast a little stronger (0.70-1.20 as ordered; now 0.77-1.19), and it must follow the modelled folds. The hood lining has brown patches from the painted hair (atlas, right side): replace with lining cloth.

Gate: `s3b/` with the same sheets as before plus `spread.json` (master and model, same crops). Put both at full size side by side and look.

## B. Hair finish (small, no new construction)

1. Above the parting you can look into a black hole under the hood's peak (`hairfront.png`, all three crops). Raise the rear part of the parting to the lining so hair fills it. From 10° below and above too.
2. Below the mouth the locks are now smooth sausages; your earlier version had waves. Let the six ridges run on to the ends, with the slow S-waves of 01 (2 waves, 5-8 mm deep, not the same left and right), and end each lock in 3-4 tapering strands of different length (25-45 mm) instead of a round stump. Silhouette from the front and the side must show it.
3. Up to 300 more triangles. Cloth and hair gate again for all clips; head UVs again with the same gates.

## C. Head paint

When B passes its own gates and you have looked at it beside 06 and 01, submit the head retexture yourself: **10 credits, one draw.** The total may then be 20 of 60. No redraw without me. Then:
- Skin of face and neck equals the body at the torc: Y 168.6 and saturation 0.475 in the texture, ±3 %, no visible step in `close.png`.
- Eyes: clear green iris, dark pupil, lid line, one small highlight, both looking straight ahead and level; whites not brighter than 0.80 and not blue. Brows as in 06, no black bars. Lips muted, no lipstick edge. No frown painted on top of the modelled one. No painted hair on forehead or cheek and no skin colour on hair.
- Hair: hue and mean of 06 (cooler, darker brown than now; game target Y 80-92, saturation 0.34-0.40; factor from the installed model as you did for the body), fine strands that follow the ridges, highlights at 1.3-1.5 of the mean, dark between the strands. No blur at the joins, no stripe across the strands.
- Deliver `s3b/`: `raw_head.png`, `face.png` (front, 25°, 60°, profile, perspective, 900 px face height, beside 06-10), `close.png`, `look.png` (shared script), `busts.png`, turntables A/B/C, `sprites.png`, atlas maps.

## D. Candidate

Write `work/stage3_candidate.glb`: LOD0 only, final names, materials, three variants and all nine clips, so I can run my checks on it. Then `review/STAGE3_REPORT.md` (short: what changed, credits, what is still weak). Release nothing, install nothing. Stop.

Work economically: re-render only what changed. Renders, gates and encodes that do not depend on each other may run side by side, each through `tools/heavy.sh 16`, at most three at once.
