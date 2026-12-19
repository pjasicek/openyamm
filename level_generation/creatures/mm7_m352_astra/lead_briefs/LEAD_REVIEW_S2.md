# Lead review of stages 1b and 2 (Claude, 2026-12-19)

**Accepted, do not touch:** the face (calm, same man), nose, lids and brows, hands, belt, skirt folds, tabs, trousers, shoes, cuffs, rig, Standing, Walking, Jog, the timing of all clips, the reach to the cuff, both strides (1.25 and 1.833).
**Not accepted: the hair.** This round is short: hair, five small points, then stop. UVs start after my next look.

## A. Hair: build the part behind the ears again

What is wrong now (`clay_09`, `clay_03`, `head_pairs` 06-10):
- A cap and a pleated curtain, joined in a horizontal step at ear height. From the side it is a notch in the outline, from behind a band across the whole head. The last review asked for no ring.
- The ridges are parallel pleats of equal width, like a curtain. The lower edge is a thick, cut rim.
- The locks at the shoulders end in square boxes that stick out sideways (06, 09: horns left and right; 07: a stub floating beside the jaw). From the side the hair ends under the jaw in a flat horizontal flap.

Build it like this:
1. **One flow from hairline to tip.** Loops run along the hair from the forehead and temples over the crown to the tips. No ring of edges changes the radius abruptly: along every lock the outline's direction changes by at most 12° between neighbouring loops, except where the hair meets the shoulder.
2. **Seven to nine locks of different width** (25 to 60 mm), lying over each other like tiles, not side by side. Each is slightly S-shaped; neighbours cross or part once on their way. Ridge depth varies from 3 to 9 mm and fades out on the crown, which is nearly smooth.
3. **Tips:** every lock narrows over its last 60 to 90 mm to a rounded point at most 8 mm wide and 4 mm thick, resting on the cloth. Lengths differ by 50 to 70 mm, longest in the middle of the back. No lock ends in a face wider than 10 mm.
4. **Shoulders:** one lock on each side falls behind the jaw down the side of the neck and over the collar, and lies on the front of the shoulder, its tip 40 to 70 mm below the collar's edge, pointing down and slightly inwards. It touches neck or cloth (gap at most 6 mm) and does not flare. Left and right differ.
   From 06 the outline of the hair runs inwards or straight down below the ears, never outwards at the end.
5. **Front:** the roll over the forehead stays but becomes lower in the middle: at most 9 mm in front of the skin in profile (08), and no groove in the centre line.
6. The shell is closed, 1,900 to 2,300 triangles, total at or below 12,000. Keep the weights' principle; the shoulder locks follow neck and upper spine, not the head alone.

Gates: largest step along a lock and tip widths in `gate.json`; head IoU to the collar stays at or above .93 in 06, 07, 08 and 10; 0 crossings in all clips.
Pictures: `head_pairs.png`, `clay_03`, `clay_04`, `clay_09`, and a new `hair.png` with eight directions at 45°, grey, 700 px each. **Judge `hair.png` yourself with one question: hair, or a hood? If a hood, go on.**

## B. Head turns

The binding will be lowered to 45° yaw and 20° pitch (as on the MM6 peasant). Within this range, on Standing and Walking, there must be no crossing of hair, beard, neck, collar or cloth, sampled every 15° and 10°. Give up nothing beyond it. Write the new grid to `look_contacts.txt`.

## C. Small points

1. **Beard edge on the cheek** (07, 10): comb-like dark stripes and a step in front of the ear. One smooth curve, sideburn as wide as in 08. The crease from the mouth's corner up into the cheek still reads as a smirk in `close.png`: flatten it.
2. **Sleeve under the arm:** the 3.8 mm edge that opens to 39 mm in Death would smear the texture tenfold. Spread the slack over several edges; no edge of the garment longer than 3 times its rest length in any clip, or report the ones that remain with a picture.
3. **Hit:** the sprite is thrown back much further than the donor. Add to the nobleman's motion: chest and head together 12 to 15° further back at the peak, knees giving with it, feet planted, peak reached in the first 0.2 s. Length stays 0.733 s.
4. **Corpse:** he lies as an exact T. Bend one elbow by 25 to 35°, turn the arms 10 to 20° towards the feet by different amounts, roll the head 15 to 25° to one side. The fall runs into this pose without a jump. Hair spreads on the floor under the head.
5. The hanging curled hand: finger tips closer to the palm by about a third, thumb over the index finger, so that it reads as a loose fist (sprite) and not as a hook.

Re-run all gates and strips of the clips you changed, `gait` and `arm` included. Write `review/STAGE2B_REPORT.md`. No UVs, no Meshy, no install. Stop.
