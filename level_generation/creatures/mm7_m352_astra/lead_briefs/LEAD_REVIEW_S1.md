# Lead review of stage 1 (Claude, 2026-12-18)

Good and to be kept: proportions and height, the welded armholes and all arm trials, leg shape, belt with buckle and strap, hem tabs, cuffs, finger separation, the rigid head in the turns, the closed mesh.
**The head is not accepted.** It passes IoU and landmarks and is still another man: smirking, staring, with a chin strap and a nun's veil. Do part A first, then part B, then stage 2 (part C) in the same run.

## A. Head (06, 07, 08, 10 beside the masters, same size, grey; and `close.png`)

1. **Mouth.** It smiles: the corners run up into the cheeks (07, every picture of `close.png`). Master: level, calm, corners at the height of the lip line or 1 mm below, fuller lower lip with a soft lower edge. Remove the pale triangles of bare skin beside and under the lower lip; only a small centred patch stays.
2. **Eyes and brows.** He stares. The master's upper lid covers the top quarter of the iris and the lower lid touches it; the brow lies low, 8-10 mm over the lid, long (inner end above the eye corner, outer end past it), thick, nearly level, tapering only outwards. Yours are short, thin arches high on the forehead.
   Gates against 06: lid opening, brow height, brow length and thickness within 1 % of head height.
3. **Nose.** A pointed wedge. Master: straight bridge with a slight rise, rounded full tip, nostril wings with a crease, underside level. Tip radius in profile at least 8 mm; wings as wide as in 06.
4. **Cheeks.** Horizontal pleats run from mouth and nose to the ears (`close.png`, 1.0 m, all three). One calm surface from cheekbone to beard. No dent beside the ears.
5. **Beard.** It reads as a strap: stepped polygon edge on the cheek, bare notches below the ear lobe, a crease under the moustache. Make it one low rounded volume from sideburn to chin, 4-9 mm thick, fullest at the chin, covering the jaw angle and the jaw's underside; its upper edge runs in one smooth curve from the ear to the
   moustache, with loops along that curve and not across it. The moustache is fuller, parted under the nose, and flows into the beard. The fine edge comes from the texture.
6. **Hair.** A cloth over the head (02, 08, 09, all turns): flat, one rolled rim, ending in a tongue that stands 60 mm off his back. In the sprite (`sa2`) and masters 03/04 it lies on neck, shoulders and back.
   - It falls close: inner side at most 10 mm, outer side at most 35 mm off the tunic over the shoulder blades, hanging down, not sweeping backwards. Below the collar the body masters and the sprite overrule 08/10; the head IoU counts to the collar.
   - Form from 9 to 12 broad locks that start at the hairline, flow back over the ears and down, overlap a little and end at different heights (spread 50 mm) in tapered tips. Rounded ridges 4-8 mm deep that run the whole length; no horizontal ring (09, ear height).
   - One or two locks on each side come forward over the shoulder beside the neck, as in 00 and 01.
   - **Front:** remove the visor over the forehead (08: a beak) and the notch in the middle. The hair rises from the skin at 45° at most and rolls back in five to seven uneven locks.
   - Still one closed shell, 1,900-2,300 triangles, and it must reduce well.
Deliver new `head_pairs.png` and `close.png`. Cover the names and ask whether the two columns show one man in one mood.

## B. Body

1. **Fingertips** are cut off square: rounded tips and nails. A little more flesh on palm and thumb ball.
2. **Skirt of the tunic** is a smooth cone. Let 6 to 8 soft, uneven folds start at the belt and fade out before the tabs.
3. **Trousers:** the band round each knee looks like a bandage. Two or three diagonal folds behind and above the knee and at the ankle, different left and right.
4. **Shoes:** the toe is a long point; round and slightly fuller, as in 01/03; the turned top follows the ankle instead of standing off like a funnel.
5. **Domes** look like spikes in `close.png`: lower (height 35 % of the width), flat top facet, smooth round normals.
6. The cuff's opening and the hem may have a few more segments where they show corners at 1.5 m.
Stay at or below 12,000 triangles; take them from lining, hidden arm and belt, never from face and fingers. Re-run all stage 1 gates and trials.

## C. Stage 2

As in `BRIEF.md`, with its donor table. Geometry stays open for corrections until the UV freeze. In addition:
- Hanging hands in Standing, Walking and Jog: loosely curled, nearly a fist, as in the sprite, not spread.
- Standing arms hang at most 12° off the body; the sleeves rest against the tunic without cutting it. `arms.png` "down" looks padded: let the deltoid fall softly, width over the cloth 0.50 m at most.
- Hair chains: the part below the collar stays on shoulders and back when the head turns; the shear between (nape, 60° turns) spreads over the whole neck height, without spiral stripes. In Hit the hair flies back and settles, in Death it spreads on the floor.
- Look at Hit, Death and Jog as a player would, from 4 m in front at eye height, beside the donor. If yours looks milder than the donor, it is wrong, whatever the gates say.
- Put every strip on one page per clip (sprite / donor / installed / yours), named `review/strip_<clip>.png`, at least 220 px body height.

Write `review/STAGE1B_REPORT.md` and `review/STAGE2_REPORT.md`. No UVs, no Meshy, no install. Stop.
