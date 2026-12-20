# Lead review of stage 1 (2026-12-19)

Do the corrections below as **stage 1b** (report `review/STAGE1B_REPORT.md` with before/after pictures of every point), then go on with **stage 2** of `BRIEF.md` in the
same round (report `review/STAGE2_REPORT.md`) and stop. The rig is built on the corrected mesh; nothing is frozen yet.

## Good, keep it

- Height (dome −0.38 %, spike +0.03 % against the installed) and the 10.7 % over the MM7 peasant; scale 119.
- One welded surface from torso to arm: round deltoids, biceps, triceps, clean armpits; the leather armhole binding lying on the shoulder, also in the raise and the
  side extension (`armholes.png`, `arm_trials.png`). The mail shirt showing at the open sides.
- The helmet: dome, strips, rim band, rivets, slim spike. Correct from 35° above too.
- The grip: fingers closed round the installed sword's 26 mm grip, thumb over the index, the `Sword` frame as installed (`grip.png`).
- Knee cops with side wings, sabaton lames, belt and buckle, the panel over the forward thigh in the stride (`step.png`).
- Mesh hygiene and the triangle count by part.

## Faults

1. **The tabard is a flat board** (`flat.png`, `clay_01.png`, `clay_03.png`, `step.png`). This is the very thing the user named in the old model ("mail and tabard are flat").
   The cloth must drape over a real chest and be cinched by the belt:
   - Above the belt: the tabard lies on the pectorals and falls in to the waist; 2-3 soft diagonal folds from each shoulder strap towards the belt buckle, a few small
     gathers just above the belt. From the side (`clay_03`) the front must not hang straight down off the chest like an apron: it comes back in to the belt.
   - At the belt: gathered under it with 6-8 uneven folds per panel, 10-25 mm deep, that fade out within 8-15 cm.
   - Below the belt: front and back panels with 4-6 long uneven vertical-diagonal flutes, 12-25 mm deep at the hem; the hem rises and falls with them (±15 mm), slightly worn, with
     cloth thickness 3-5 mm at every edge. Panels open at the sides.
   - **Gates:** front view, tabard width at the belt ≤ 0.85 × its width at the chest (nipple height); hem cross-section of each lower panel: depth range ≥ 15 mm and at least 4 local
     maxima; above-belt cross-section at mid-chest: depth range ≥ 8 mm; dihedral rule as before on smooth cloth (folds are smooth, not creased); clay front, side and back at 4 m
     (about 300 px tall) must show the folds. Keep the chevrons and the split straight in the flat pass (they bend with the folds, they do not break).
2. **The coif is a narrow tube** (`head_study.png`, `look.png`, `flat.png`). Masters 06-10: the mail coif falls from the face opening and spreads into a **short round cape that lies on
   the shoulders and the top of the chest and back**, over the tabard's neckline, ending in a leather-bound edge (with a few brass rivets in 06). In 06 its hem is about as wide as the
   helmet rim and lies well out on the shoulder slope; in 09 it is a broad bell at the back. The tabard neckline is a lower round neck under it, not the current high square collar.
   - **Gates:** front view hem width ≥ 1.0 × helmet rim width (06 measures about 1.1); hem 0-6 mm off the shoulders and tabard all round (no gap, no intersection); in the back view the
     hem reaches about 9-12 cm below the base of the neck; the face opening unchanged (it is right). Mail texture comes later; now a smooth shell with a little thickness at the bound edge.
   - Plan the weights now (stage 2): the cape part on `Bip01 Spine3`/clavicles/neck, the face opening on the head, the neck in between, so a 60° turn twists the neck part and leaves the
     cape on the shoulders.
3. **The face is too long and narrow, and he smirks** (`head_study.png`, `seventy.png`, `features_06.png`). Master 06 is a broad, strong face of about 40: wide cheekbones, heavy straight
   brow ridge, broad straight nose, square jaw under the beard. Yours: a narrow long face, thin nose, the lower lip pushed forward and the mouth corners up (a smirk in profile and
   three-quarter), a goatee-like beard leaving the cheeks bare.
   - Beard: a short full beard that covers the cheeks up to about 1.5 cm under the cheekbone line, the jaw and the chin evenly, joined to the moustache, 8-15 mm thick, a soft
     lower edge; it meets the coif at the sides with no bare strip. Brows: dark, thick, level, inner ends level with the middles.
   - Mouth: closed, calm, level corners; lips thinner than now; lower lip not more than 2 mm ahead of the upper.
   - **Gates:** face width at the cheekbones / face height (brow line to chin) within 5 % of the same ratio measured on 06; nose width at the wings / pupil distance within 8 % of 06;
     mouth corners within 1 mm of the lip-centre height; the face skin measured alone 40-70 mm behind its front at cheek, mouth and jaw height
     (`mm6_fmp_astra/lead_briefs/LEAD_REVIEW_S4C.md`), within 6 % of 06's widths. Show the head at 1 m and at 70 px beside `mm7_m352_astra`'s man and beside 06 (same height), clay
     and flat.
4. **The greaves and cuisses are straight tubes** (`flat.png`, `clay_01.png`, `clay_03.png`). Masters 01, 03: greaves follow the calf, wider at the calf bulge, tapering to the ankle, with a
   soft front ridge; the cuisses follow the thigh. Gate: greave circumference at the calf bulge ≥ 1.18 × at its lower rim; front view outline curved like 01, IoU unchanged or better.
5. **Dark gap bands read as holes** above and below the knee cops and at the ankle (`flat.png` front and back, `step.png`). Keep a dark gap under each plate edge, but visible at rest only
   as a thin shadow line: at most 8 mm high from the front at eye height; below the knee cop the greave's top rim rises to meet it. In the stride a dark band may open behind the knee only.
6. **Gauntlet back plate is one flat box; finger plates are thin rings** (`gauntlet_right.png`, `flat.png`). Master 01, 03, 04: 3-4 overlapping metacarpal lames with rolled edges, a raised knuckle
   ridge, finger plates as overlapping scales over the back of each phalanx (not bands round the finger), a thumb plate, a flared wrist cuff. Keep the closed fist exactly as good as now.
   Gate: from the back, each lame edge visible as a step of 1.5-3 mm; each finger shows 3 scales; the fist gate and the 26 mm grip clearance unchanged.

## Stage 2 notes for this model

- Donors and gates as `BRIEF.md`. Show me the Standing pose early in your report (front at eye height, three-quarter and side), with the sword across the body as `m406sa0-1`.
- The coif cape and tabard panels follow the rule of point 2 and the brief; look check at ±60° yaw / ±35° pitch with pictures; propose lower limits only if it still creases.
- Attack from the player's eye at six times around the blow, and a single frame at the blow from the front at 4 m.
