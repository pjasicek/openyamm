# Lead review of stage 1 (Claude, 2026-12-18) — do stage 1b (shape only), then stop

Good, keep: height, proportions and stance, the separate layers (gown, cloak, legs, skin), the cloak clear of arms and gown, one armband on the left arm, the flat belt and cords, the closed meshes, the wand's
frame and length, the calm mouth, the cheek width that now grows with depth. She fits the line-up. The gates pass, but the faults below show at once at full size, and several are the first thing a player sees.
No rig, no clips, no UVs in this round. Keep today's pictures in `review/before_1b/`.

**Why the numbers passed:** the head masks end at the chin, the body masks are a filled outline of cloak, gown and arms, and the sides are covered by the cloak. Hair fall, folds, collar, chest and feet were never measured.

## A. Hair (priority 1)
`standing` −90°, `head_pairs` 08 and 10, `neck_trial`: a tight bathing cap with a thin **paddle** hanging in the air behind her. In the sprite (`m426sa2`, `sa3`) and in 03, 04, 08, 10 it is one full, heavy head of hair.
1. **Volume.** From the crown the back outline runs in one long curve outwards and down to the fall, without the waist at the nape. The mass fills the space behind the neck: no air between hair, neck and cloak from the side; the neck's back is not visible. Depth front to back near the centre line, yours from `review/inputs/s1_slices.txt`:

| height z (mm) | 1560 | 1520 | 1480 | 1440 | 1400 | 1350 | 1300 | 1250 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| yours, free lock | – | – | 41 | 43 | 43 | 48 | 54 | 44 |
| target | from neck to the outline of 08 | from neck to the outline of 08 | 100–125 | 85–100 | 80–95 | 75–90 | 65–80 | 45–60 |

   It **lies on the cloak** (0–6 mm) from the roll down to the tip, its back outline within 12 mm of 08/10 down to the shoulder and then between the master's and the sprite's closer fall. Width as 09: about 160 at 1560, 185 from 1480 to 1350, then a round point. The edges are round (radius ≥ 25 mm), not a board's.
2. **Front.** Above the forehead the hair rises 25–35 mm in a soft swept-back wave (06, 08, sprite), instead of starting flush like a cap. Hairline: one soft curve with a small widow's peak as 06, no square M with corners; the temples run back to the top of the ear.
3. **Beside the neck** in 06: two flat grey planes with sharp corners (`close`, `head_pairs` 07). They become the round front edges of the same mass, running from behind the ear down behind the shoulder. Remove the torn notch behind and below each ear (08, 10, `shoulder_wide` side).
4. **Locks.** 10–14 broad, long S-ridges (3–6 mm high, 20–35 mm wide) flow from the hairline over the crown into the fall, as 08 and 09: real form, not noise. No line where cap and fall join (`head_pairs` 09).
5. New gates: the depth table, hair outline in 08/10 within 12 mm to the shoulder, hair-only IoU ≥ 0.90 in 02 and 09 down to the tip. In the neck trial the fall slides and bends on the cloak; it neither kinks like a pipe (`neck_60_35`, `neck_-60_35`) nor lifts off.

## B. Face
Much better than the first heads of pfem and fmp. Still to do, beside 06–08 at equal size:
1. **Worried look.** The inner brow sinks in a dark dent beside the nose root and the brow falls outwards. Brows level, inner ends calm, softly arched outwards as 06; fill the dent.
2. **Nose** too long and wedge-shaped, its tip droops and its sides are flat planes. Narrow straight bridge, small round tip, nostril wings, a soft shadow plane; in profile the straight line of 08 with the tip 2–4 mm shorter and lifted.
3. **Eyes** too small and flat: opening 10–15 % larger to the master's corners and lids, a visible lid fold, iris round and under the upper lid.
4. **Under the jaw** a rim runs from ear to chin like the edge of a mask (`head_pairs` 06 and 07, `close` −32°). The jaw turns softly into the throat.
5. Ears lie closer to the head; no bare plane between ear and hair (10).

## C. Cloak
1. **Collar.** Today two stiff pointed shirt lapels and a dark hole between collar and neck. The masters and the sprite have a **soft round roll**, 35–45 mm thick, lying on the trapezius behind the neck and over the back of the shoulders, thinning out in front to the chain ends on the collarbones. No points, no flat facets, no hole.
2. **Shoulders** from behind are a box with two corners (`shoulder_wide` back). The cloak follows the round slope of the shoulders, then falls.
3. **Flutes.** The back is a plain cone. 02 has 7–9 long round flutes from the shoulder line to the hem, uneven in width, 20–40 mm deep below the hips, fading out upwards; the hem follows them. The front borders keep an even width of 35–40 mm, as a band, not a strip that twists to a line.

## D. Bodice, chest, shoulders
1. The chest is a flat board and the keyhole a shield with a square notch at its foot. Give the bodice the chest form of 01, 03, 04 under the cloth (fitted, decent, as the costume), and the opening the **tear shape** of 01, pointed at the top, round below, at least 14 segments, with round piping of even width.
2. The upper edge runs in a soft curve from the armpit over the chest as 01. Under each arm it now ends in a **rectangular step** with a white flap (`shoulder_wide` three-quarter and side, `shoulder_overhead` side). It must go round under the arm in one line, to the back.
3. **Shoulder and raised arm.** Hanging: shoulders too sloping, arms like hoses. Show deltoid, the dent below it, elbow, a forearm that tapers to the wrist, as 01. Raised: the upper arm ends in a square sack under the armpit (`shoulder_overhead` side). Clavicle and shoulder blade lift with it, the armpit becomes a hollow with a front and a back fold, the skin flows into chest and back.
4. **Chain:** from 2 m it is a crooked scratch. As 00 and the sprite: a thin chain over the collarbones and a small **flat bow** with two loops and two ends, about 55 mm wide, lying on the skin, then down to the point of the keyhole. Still no free ring.

## E. Skirt
A cone with a shelf: below the belt it juts out with a corner (`body` 03/04, `shoulder_hang` side). It follows waist, hip and seat without a corner, then falls. In front and at the sides 6–8 long soft folds, two or three of them starting diagonally at the hip (sprite `m426sa0`), uneven, 12–30 mm deep from the knee down. Hem height varies by 20–35 mm.

## F. Feet
They are bare, always visible, and look like flippers: no heel behind the ankle (15 mm **in front** of the ankle's back line), no ankle bones, a step across the toes, toes like pegs. As 01, 03, 04: a round heel 18–25 mm behind the back of the ankle, inner and outer ankle bone (the inner higher), Achilles tendon, instep and inner arch,
the big toe clearly larger, the others in a falling curve, round tips, no line across the toe roots. The foot grows out of a calf with form.

## G. Hands
1. Open: a large flat palm with a corner at its base, thin short fingers side by side like a rake. Fingers 10 % thicker at the root and tapering, joints visible, webs at different heights, pads of thumb and little finger with a hollow between, four soft knuckles. Relaxed: fingers closer together, curling more towards the little finger.
2. Fist: the fingers stand apart and the thumb points past the wand like a peg. Fingers touch each other, their tips return to the palm, the thumb lies **across** index and middle finger with its tip bent.

## H. Wand
The prongs are two thin blades. The sprite has a tulip of **two broad ribbed wings**, each 50–60 mm wide at its widest, scalloped on the outer edge like a bat's or dragon's wing, with 3 ribs, cupping the crystal, and a small third leaf behind if it helps the side view. Crystal 48–55 mm, cut facets. The whole head is about 110 mm wide. At 2 m it must read as a tulip with a gem.

## Budget
12,000 is the ceiling: aim for **11,500**. Take from nails, hand interior loops, cuffs, earrings, the gown's lining and legs above the knee. Hair about 2,000–2,300, cloak 1,300–1,500, skirt 800–900, feet about 350 each.

## Gates and deliverables
All stage 1 gates and trials again, plus the new ones above, plus the same picture set. Also:
- `review/s1b/front.png`, `side.png`, `back.png`: grey master and clay at the same size and camera, whole figure, at least 1,400 px high each;
- `review/s1b/hair.png`: 03, 04, 08, 09, 10 and `m426sa2`–`sa4` beside the clay;
- `review/s1b/costume.png`: chest with chain, collar front and back, armpit in all four shoulder trials, feet from four sides, fist, wand, each at least 500 px;
- `review/close.png` again.

**Look at them yourself at full size before you report. If hair, collar, chest or feet still differ plainly from the master, keep working: do not stop because the numbers pass.** Report in `review/STAGE1B_REPORT.md`, with what you know is still weak. Then stop.
