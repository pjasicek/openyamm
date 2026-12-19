# Lead review of stage 4 in the game (Claude, 2026-12-19): cloak folds and three colour points, then stop

Installed and accepted: body, face, hair shape, scales, gold, hands, all nine clips, binding, gait (PASSED), head turns, LOD2/LOD3, Xeen. Every model validates (0 refused), her own test passes. In the fight she is strong.
Look first, at full size: `review/ingame/cmp_zoom.png` (old / new / new from the front, below: old cloak / new cloak / Xeen), `cmp_close.png` (top old, bottom new), `after/`, `after_look/`, `cmp_fight.png`, `cmp_lods.png`.

## A. The cloak hangs like a flat board

From the front, the view players see most, it is a straight-edged triangle with a nearly even lining and a straight hem. The old model's cloak had real folds, and so do the sprites and 01/02: 7-8 deep tube folds that start under the collar and open to the hem. In this one point we are worse than before, so it needs geometry:

1. **Modelled folds** on both sides of the cloth, moved together: 7 folds across the back, uneven in width (60-120 mm at the hem) and depth: 0 at the collar, 15-20 mm at the waist, 35-50 mm at the hem, ridge and valley on existing columns. If the columns are too few for a round fold, add up to 600 triangles in LOD0 for the lower two thirds. The front edges roll
   inward by 30-40 mm so that they read as cloth, not as a cut. Hem: follows the folds, height varies by 20-40 mm, never under the floor.
2. Width seen from the front stays about as now; the outline may curve a little (narrower at the hip, opening below the knee), no straight ruler line from shoulder to hem.
3. Weights and cloth keys: the folds go into the bind shape, the clips stay. Only where a fold now touches a leg, boot or hand move that column's keys outward. Same gates as before for all 713 samples: no limb, boot or hair through cloth, no flapping; the accepted swing of the hem stays within 10 %.
4. **UVs stay** (p90 stretch may rise to 1.25 on the cloak), so no new Meshy job. Paint of outside **and lining** follows the new folds: valleys 0.62-0.70, ridges 1.15-1.25 of the region mean, soft; the lining gets the same folds as the outside, its mean 20-25 % under the outside (now it is darker and even).
5. Rebuild LOD1-3 from the new LOD0; the folds stay as 7 / 5 / 4 large ones. Shadow LODs too.

## B. Colour, from my measurements in `after/01-close.png` (measure there yourself, same spots as in `before/`)

1. **Leather** (boots, bracers, belt) is plum in the game: boot A 87/44/37. Wanted red-brown as on the sprite and in 01: ratio R : G : B about 1 : 0.48 : 0.31, Y 46-52, hue 14-18°. Mind that the sky adds blue; overshoot in the texture.
2. **Hair** looks mauve: hue to 22-26° in the game, B down by about 12 %, Y stays 82-88, saturation 0.40.
3. **Mouth:** a light dot sits at each corner also in the game (`cmp_zoom.png`, top middle and right). It is not the paint. Look for teeth, inner lip or a gap between the lip loops and close it in the geometry; the corners may move by up to 2 mm.
4. The chin's lower border against the neck shows a ragged step in `s3c/paint_check.png` (right column). Feather it over 15 mm.

## C. Export

`scripts/rebuild.sh` with all gates of stage 4: parity for everything that did not change, winding, weights, floor, region means, viewer, gait gate with `--candidate`. Export over `export/mm6_dru1_astra.glb` after keeping the installed one as `export/mm6_dru1_astra_v1.glb`.

Deliver `review/s4b/`: `cloak.png` (front, 30°, side, back beside 01-04, and beside the old model's cloak from `work/before_install/mm6_dru1.glb`), clay of the cloak from the front and back, strips of Walking, Jog, Attack, Cast, Hit, Fidget, Death, Dead with the cloak, `busts.png`, `boots.png`, `look.png`, `lods.png`.
If the cloak still reads as a flat triangle from the front at 5 m, go on before you export. Append "Round 4b" to `review/STAGE4_REPORT.md` with predicted game values.

Run independent checks side by side, heavy ones through `tools/heavy.sh 16`, at most three at once; re-render only what changed. No install, no Meshy, nothing outside this folder. Stop.
