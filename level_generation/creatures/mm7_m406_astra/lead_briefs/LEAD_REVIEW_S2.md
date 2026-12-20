# Lead review of stages 1b and 2 (2026-12-19)

Do points 1 and 2 as **stage 2b** (report `review/STAGE2B_REPORT.md` with before/after pictures), then go on with **stage 3** of `BRIEF.md` in the same round (UVs, freeze,
Meshy body and head retexture, tiers; report `review/STAGE3_REPORT.md`) and stop before stage 4. Put the head clay close-up after point 2 at the top of the stage 3 report.

## Accepted, keep it

- Stage 1b: tabard drape and flutes (0.844 at the belt, five peaks per hem), the coif cape lying on the shoulders, wider face with level mouth, calf-shaped greaves,
  thin gap lines, gauntlet lames and finger scales. The rig (94 joints, dookmilitia axes, `Sword` frame to 0.00014 mm).
- **Standing** (`s2/standing.png`): the sword across the body as `m406sa0-1`, a broad upright stance. **Hit** (`s2/strips/Hit_front.png`): the jolt and the arms thrown out as `m406na-nc`.
  **Death and Dead**: falls back, arms spread, sword in the hand, nine views clean (`s2/Dead_4m.png`). **Walking, Jog, Running, Sprint** and **Fidget**: accepted.
- Look limits 45° yaw, 25° up, 18° down: accepted (the lead puts them in the binding). Strides 1.70 / 2.08 / 2.71 m: the lead re-measures with `gait_gate.py` at the install.

## Faults

1. **The Attack's wind-up goes sideways, not overhead** (`s2/strips/Attack_front.png` 0.30-0.70 s, `s2/eye.png` 0.650-0.700 s). The right arm goes straight out to his right at shoulder height and the
   blade points out horizontally. That is the donor's sideways load, and it reads as a wide horizontal slash. The sprite (`m406aa`, `m406ac`, the 0.55-0.70 s column of your strip) holds the hand
   **above the head** with the elbow bent and the blade lying back over the head and shoulders. Then it chops diagonally down from above his right shoulder across to his left. The MM9
   `clansoldier` AttackMelee has exactly this right-arm path: sword raised above the head, then a chop down in front (`review/mm9_donors/attacks_front.png` row 1). The left arm holds his shield,
   so take only his right arm from it.
   - **Fix:** right clavicle, arm, hand and sword path from `clansoldier` AttackMelee, retimed to your phases. Keep everything else from `dookmilitia` AttackMelee and your lunge: the left arm
     thrown out, trunk turn, step, hip drop, timing, the blow at 0.75 s, the follow-through low to his left and the return. Blend the arm sources only before the wind-up peak and after the
     follow-through, with no jump (`lead_jumps.py`).
   - **Gates:** at the top of the wind-up the right wrist is at least 15 cm above the helmet rim and within 25 cm of the head's centre line in the front view, the elbow bent 60-110°, and the
     blade behind the head's frontal plane, pointing back or to his left. From 0.60 s to the blow the tip moves down and across, never sideways out to his right more than 45 cm from the
     shoulder. All the strength and edge gates of stage 2 still hold: hand ≥ 12 m/s, tip ≥ 25 m/s, shoulder turn ≥ 60°, chest forward ≥ 40 cm, edge ≤ 15°, one speed peak. No contact of the
     blade with the helmet spike, the coif or the left arm (check the spike especially: it is 9 cm tall). New strips front and left, `eye.png` and `impact.png`.
2. **The beard's upper edge is a straight horizontal line across the cheeks** (`s1b/portrait.png` after, `s1b/native.png`). It reads as a mask or a block. In master 06 and 07 the cheek line runs
   **diagonally**: from the coif at cheekbone height down and forward to about 1 cm above the mouth corners. The moustache is a separate soft volume over the lip that joins the beard at the
   mouth corners. The beard is fuller and rounder under the chin.
   - **Gates:** in the front view the cheek line falls 18-28 mm from the coif to its lowest point beside the nose. The moustache's lower edge covers the upper lip's top edge by 1-3 mm and leaves
     the lower lip visible. The beard's outline under the chin is round, not square: at 70 px it reads as a beard, not a box. Pictures: clay at 1 m front, three-quarter and profile, and at 70 px
     beside 06.

## Stage 3 notes for this model

- Meshy prompts: "riveted steel chain mail rings" for the coif and the shirt (check that the result reads as rings, not knit or leather). "Bright worn steel" for the helmet and plate.
  "Off-white linen" for the tabard's white half. "Calm face, dark brown short beard" for the head.
- The masters carry blood on the skin and the tabard. Remove all of it from skin. On the white half keep at most three small faded brownish-red stains, as in the sprite.
- Tier mask: only the dyed half of the tabard and the ground between the chevrons change (green, blue, red from palettes 70, 74 and 409). The chevrons stay white. Check that the mask also
  covers the dyed hem insides and the back panel.
- Lessons in `BRIEF.md` stage 3 apply: gold with metallic 0 and the gold in the base colour, steel with a spread of values, a face kept from the raw paint (85 % of its fine detail),
  warm colours painted 0.12-0.20 more saturated than they should look in the game.
