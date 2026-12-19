# Lead review of stage 1 (Claude, 2026-12-18)

Good, keep: proportions and height, the one-piece cloak with its lining, the arm openings, the raised symbol, the gold cuffs, the gathered sleeves, the blouse over
the belt, the separate skirt panels, the buckle's design, finger separation and lengths, the closed meshes, the **whole staff**. Beside the others he fits the set.
The gates pass, but the points below show at once in the full-size pictures. Fix them (stage 1b), then go straight on to stage 2.

## Stage 1b

**Hands first (`open_*`, `fist_*`, `standing`).**
1. The fist reads as a ladder: four fingers with air between them. Fingers of a closed hand touch: gaps between neighbours ≤ 1.5 mm from knuckle to middle joint, staggered
   knuckles, the little finger wrapped as far as the others. The palm and the thumb's base lie on the shaft; the thumb wraps and rests on the index, not a straight peg.
   Judge it in `standing.png` at 2 m: it must read as one fist round the staff.
2. The palm is a flat plate: add the thumb pad, the little-finger pad and the hollow between. Back: four soft knuckles and a hint of tendons. Thumb tips end in a cut-off square:
   round them. The wrist is pinched below the cuff: make it as wide as a man's (about 0.75 of the palm's width).
3. The relaxed right hand: fingers together and curled evenly, no spread, thumb beside the index.

**Head (`clay_06`, `clay_07`, `clay_08`, `head_pairs`).**
4. Hair front: a tooth hangs down in the middle of the forehead with a dark cave on each side. The masters show the opposite: at the parting the hairline is **highest** and the two wings
   rise from the skin there, arch up and out, and fall beside the temples. Build that.
5. Hair edge behind the ear, at the neck and at the temple is a polygon sawtooth (`clay_08`), the sideburn a pointed triangle, the nape a flat cut. Smooth flowing outline, a soft
   tapered sideburn, the nape ending in a few short uneven lock tips. Locks **flow** from the parting back over the ear and down; now there are random cross dents. From the front it is
   too wide at ear height: take 6–8 mm off each side, towards the sprite.
6. Ears stand off as round discs with a jagged lower edge. Lay them closer, their upper third under the hair, with a real lobe.
7. Face: lips end in long pointed corners (a smirk): shorter, soft corners, fuller lower lip, a philtrum. Jaw: one knife crease runs straight from chin to ear: model the jaw angle below
   the ear, a rounded edge and a soft recess below; the lower face tapers a little more to the square chin. Brows are hard flat bars rising outwards and he glares: softer, nearly level, thinner at the outer
   end, a little more upper lid. Aim for a calm man of 35.

**Body.**
8. Shoulders (`clay_01`, `clay_02`, `neck_*`): collar, slope, shelf, corner. One falling curve from the collar over a round deltoid, in front and back, smooth outline (more rings there). In `clay_02` the piped edge makes
   a pointed wing and a notch at the top of each opening: let it run round the arm in one arc. In profile the opening is a round arch, not a hexagon.
   Gate: shoulder outlines within 1.5 % of body height in 01, 02, 03, 04.
9. Cloak: a stiff cone with blotchy dents and a nearly flat hem. Five to seven long folds that start at the shoulder blades and open into rounded flutes at the hem, uneven, the hem rising and falling with them as in
   master 02 and `clesta3/4`; the front edges curl in softly instead of running as straight boards.
10. Collar: a funnel standing up to 2 cm off the neck. Closer (gap 4–9 mm), slightly lower in front, soft rolled top edge.
11. Belt and buckle (`clay_03`, `clay_04`): the buckle and tongue float in front of the body with a dark gap, and the belt stands off the waist. Seat them: belt ≤ 3 mm, buckle ≤ 5 mm, the tongue lying on the skirt.
12. Legs: trousers are tubes with a bulge over the boot. Give them thigh, knee, calf and a few diagonal folds at knee and ankle; boots are wedges with pointed toes: round toe box, instep, creased shaft, even thin sole, low heel. Toes out ≤ 12°.

Budget stays ≤ 12,000 triangles. Take them from the face (3,336 is more than it needs), the hidden neck, the symbol and the belt; give them to shoulders, cloak, hair edge and boots. Never take from the fingers.
Re-run every stage 1 gate and trial, keep the old pictures in `review/before_1b/`, and deliver new `head_pairs`, `standing`, `lineup`, hands and the five body views in `review/STAGE1B_REPORT.md`.

## Then stage 2 of `BRIEF.md`, completely. Besides the brief:

- **Standing** is what players see most: the staff upright and planted, elbow lowered and bent so that the arm rests on the staff instead of pointing, shoulders level, right arm hanging close with the relaxed hand, breathing every 2 s, slow weight
  shift, a little head drift. Render it also from behind.
- **Speeds.** Gait targets for scale 110 (model metres per second): walk authored near 1.53 (allowed 1.21–1.94), run near 3.07 (2.42–3.88). Measure strides from planted feet with the house tools, not by hand.
- **Cloak and skirt in motion** were the weak point of every earlier version. Chains simulated per clip against legs, seat, back and arms, with the loops closed; the cloak trails in Walking and Jog, swings with
  the turn in Attack and Cast, falls over him in Death. No calf or heel through the cloak, no knee through the panel, no lining through the outside, no self-crossing. Gate at half frames in every clip, plus pictures from behind.
- **Attack and Cast:** compare with the installed clips frame by frame (same release, same idea). The chest and bib turn with the throw without tearing at the piping. The staff clears the floor, the head and the cloak.
- **Hit:** the free hand comes up before the face as in `clewina–d`, and never through the face or bib.
- **Death:** staff and hand reach the floor together, no bounce or slide, arms not in a cross, the cloak lies over him. `Dead` is its exact last pose.
- **Fingers:** the right hand keeps its relaxed curl in every clip, opens for the palm thrust in Cast and closes again.

Deliver as listed in the brief, with `review/s2/` strips (front, side, back) at the party's eye height, both hands close up per clip, `review/head_game.png` (head and shoulders in Standing at 2 m: front, three-quarter, side) and
`review/STAGE2_REPORT.md`. Look at everything at full size and fix what is wrong before you report. No UVs, no Meshy, no install. Stop.
