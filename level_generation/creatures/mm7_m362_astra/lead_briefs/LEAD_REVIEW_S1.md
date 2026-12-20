# Lead review of stage 1 (Claude, 2026-12-19)

Good and to be kept: height and proportions, the line-up, the laced shirt and collar, the vest with its white bands, split skirt and vents, the belt shape, the rapier (hilt, scabbard angle, hanger)
and its clearances, the boots' outline, the hands, the welded armholes and every arm trial, the rigid head in the turns, the closed mesh and the triangle budget.
**The head is not accepted.** It passes IoU and landmarks and is still another man: a smiling boy with a doll's face under a bowl-cut cap. The master is a grown man with a strong, square, calm face
and a heavy, swept-back mane. Do part A first, then part B, then stage 2 (part C) in the same run.

## A. Head (`head_pairs.png` 06, 07, 08, 10; `close.png`)

**Measure before you model.** On master 06 (and 10 for depths) measure, with the pupil distance as the unit: face length (hairline to chin), cheekbone width, jaw width at the angle, chin width,
nose length and width, mouth width, brow-to-lid distance, lid opening, ear height; in profile the nose projection, chin projection against the lower lip, jaw angle position. Write the table master / yours
into the report. Each must be within 4 %.

1. **Jaw and chin.** Yours tapers to a narrow, soft V (06, 07) and in profile the jaw melts into one diagonal plane from chin to collar (08, 10). Master: broad square jaw, a clear jaw line from a squared
   chin to an angle just under the ear lobe, a distinct underside of the chin, then the neck. Gate: in profile the jaw line and the throat meet at 100-115°; from the front the jaw width at the angle is the
   master's (about 0.9 of the cheekbone width).
2. **Cheekbones and planes.** Yours is a smooth egg. Master: defined cheekbones high and wide, a slight calm hollow under them, the cheek plane turning towards the jaw. Not gaunt.
3. **Mouth.** It smiles: the corners turn up (07, 08, 10, `close.png` all angles). Master: closed, level, corners at the lip line or 1 mm below; upper lip thinner with a clear bow, fuller lower lip with
   a shadow under it, a philtrum. No smirk in any view.
4. **Eyes and brows.** He stares: almond outlines with white all round, thin lids, shallow sockets, brows like thin painted ridges. Master: the upper lid covers the top quarter of the iris with a visible
   fold and thickness, the lower lid touches the iris, the socket lies deeper under a brow ridge with volume; brows thick, nearly straight, 8-10 mm over the lid, inner end level with the brow's middle (no frown).
5. **Nose.** Make the bridge start higher between the eyes and run straight, with a firm tip and nostril wings with a crease (10). Yours is short and soft.
6. **Ears** stand out and look pasted (08, 10, `turns.png`): smaller, closer to the skull, upper half under the hair, real helix and lobe.
7. **Hair: a cap with a brim.** From 35° above (`close.png` "0° high") it is a ribbed mushroom with a rolled rim over the forehead; in profile it is a beret with a flat back ending in a roll above the nape;
   from behind (09) a bag. Master (06, 07, 08, 10, 09) and sprite: **swept up and back from the forehead**, lifted 25-35 mm above the hairline at the front, slightly off centre, falling to both sides over
   the temples and the upper ears in three or four broad locks per side, the crown 25-35 mm above the skull, the back a heavy mass ending at the nape just above the collar in 6-8 tapered locks of uneven
   length (spread 30-40 mm); a few shorter locks at the temples. Gates: the hair's front edge overhangs the forehead skin by at most 10 mm anywhere; from 35° above no continuous rolled rim and no ribs
   running round the head (ridges run front to back and down); the profile outline matches 08/10 above the collar (IoU of the hair alone ≥ 0.90). Still one closed shell, rounded ridges 4-8 mm deep,
   1,600-2,200 triangles, reduces well.
8. **Neck**: the front of the neck in profile shows a hard fold under the jaw (08). One smooth throat; the sternocleidomastoid may show softly.

Deliver new `head_pairs.png` and `close.png` (add a row "35° above" at 1.5 m) and **`review/head_master_side.png`: your head and the master at the same size, in front, three-quarter and profile,
rendered with the same flat grey light, the master desaturated.** Cover the names and ask whether the two columns show one man in one mood. If not, it is not done.

## B. Body

1. **Shoulder rolls** are angular chevrons that make the shoulders square and wide (`clay_01`, `arms.png`). Master and sprite: rounded, stuffed puffs over the shoulder seam, three or four sausage-like
   segments with soft creases between them, arching over the top of the sleeve head and fading into the vest front and back. Overall shoulder width at the rolls as in 01 (measure it). At least 10 segments
   round each puff's section; no hard corner visible at 1.5 m.
2. **Sleeves**: one more segment round the puff and a few soft vertical gathers at the roll and at the cuff (they look like smooth balloons with facets in `arms.png`). Keep the volume.
3. **Belt domes** look like hexagonal nuts (`details.png`): round low domes (height 35 % of the width, at least 8 sides, smooth normals).
4. **Boots**: shape the calf and ankle (front view: they are straight tubes). A slight inward curve at the ankle, the calf fullest a third of the way down from the cuff.
5. **Vest skirt**: three or four soft folds that start at the belt and fade out before the hem, different left and right. Keep the vents.
6. **Breeches at the knee**: they should blouse a little over the boot cuff, not end in a step.
Stay at or below 12,000 triangles; take them from lining, hidden arm, boot interiors and belt, never from face, hair and fingers. Re-run all stage 1 gates and trials.

## C. Stage 2

As in `BRIEF.md`, with its donor table. Geometry stays open for corrections until the UV freeze. In addition:
- Hanging hands in Standing, Walking and Jog: loosely curled, as in the sprite, not spread.
- Standing arms hang at most 12° off the body; the puffed sleeves rest against the vest without cutting it.
- Look at Hit, Death and Jog as a player would, from 4 m in front at eye height, beside the donor. If yours looks milder than the donor, it is wrong, whatever the gates say.
- Fidget: show the four auditions on his body side by side (`review/fidget_auditions.png`, 8 frames each, front and from his left) and say which you chose and why.
- Rapier clearance and the rolls in every clip: the rolls ride on the shoulder in Hit and Death (arms flung out and up), no gap to the armhole, no plate standing off.

Write `review/STAGE1B_REPORT.md` and `review/STAGE2_REPORT.md`. No UVs, no Meshy, no install. Stop.
