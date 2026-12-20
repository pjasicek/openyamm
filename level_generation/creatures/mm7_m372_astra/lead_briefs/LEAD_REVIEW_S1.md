# Lead review of stage 1 (Claude, 2026-12-19)

**Good, keep:** height (174.72 against 174.77 units), body proportions and the bodice with its princess seams and bust, the hands (ten separate fingers, good
ratios), the shoes with sole and heel, the braided cord, ring, stone and tassels, the circlet, landmark positions (`features_06.png` lines up well), the head turns
(rigid within 0.0003 mm), the closed shells and clean mesh counts, the sleeve lining showing at the opening, the forearm reaching far into the sleeve.

**Not accepted yet:** the face, the hair, the beads, the veil's cowl, the skirt and the sleeve bells. The face matters most: in this character it does all the work.
Do **stage 1b** (the fixes below, geometry only), then the first step of stage 2 (donor strips, no rig on her yet), and stop.

## Faults

1. **The mouth smirks.** `head_pairs.png` rows 1-2 and every `close.png` view: both corners turn up into a smile, strongest in three-quarter. Master 06/07: closed,
   level and calm, full lips, the lower lip fuller than the upper. **Fix:** corners level with the line between the lips, a small inward turn at the corner (a soft
   modiolus), no upward curl in the upper lip line. **Gate:** in front view each corner within 0.5 mm in height of the lip line's midpoint; in `features_06/07` the lip
   line on the master's to 1 % of head height; I judge it again in `close.png`.
2. **The face reads young and flat, too close to pfem.** `close.png` beside pfem: same small almond eyes, same soft round cheek and short nose; the cheek plane is
   faceted at the jaw (1.0 m views). Master: a woman of about 35 with high, forward cheekbones and a soft hollow under them, a straight, longer nose with a defined
   bridge, a firm jaw line from ear to chin, a narrower chin, larger eyes with a visible upper-lid crease. **Fix:** move the form, not the landmarks (they are already
   right): cheekbone 2-3 mm forward and higher, a 1-2 mm hollow below it towards the mouth corner, jaw edge sharpened so it catches light at 1.5 m, nose bridge
   1.5 mm higher at the eyes, eye opening 10-15 % taller with the lid crease modelled, the lower lip 1 mm fuller. Smooth the shading at the jaw and cheek (no facets
   at 1.0 m; add the edge loops there, the face budget allows it). **Gate:** in `close.png` she must not read as pfem's sister; send also
   `review/face_three.png`: master 07, pfem and her at the same size and angle, clay and lit with one key light from above left.
3. **The side hair is a dark patch on the cheeks.** `head_pairs.png` rows 2, 3 and 5, `details.png` "Hairline": below the circlet the hair runs down in front of the
   ears onto the cheek and reads as sideburns or a beard shadow. Master: below the circlet only a short soft lock at the temple, ending at about eye height, then skin to
   the bead row. **Fix:** end the side hair at eye height at the temple, tucked under the bead row; skin from there down. **Gate:** no hair vertex below the outer eye
   corner's height.
4. **The hair is a smooth helmet with a hard rim above the circlet.** `details.png` "Hairline", `close.png`. Master: the crown combed smooth to the hood edge with fine
   lock lines, and a **straight-cut fringe** with a slightly uneven, soft lower edge lying on the forehead just above the brows, thinner than now. **Fix:** fringe 4-6 mm
   thick at its edge, 10-14 shallow lock grooves fanning from the crown over the fringe, the lower edge cut straight with 1-2 mm unevenness; no step or rim where
   circlet and hair meet (the circlet presses slightly into the hair). Keep one closed shell, dihedral ≤ 35°.
5. **Beads are faceted polyhedra and too small and sparse.** `details.png` "Hairline" and "Neckline", `close.png`: they read as spiked stars, with bare rod between
   them. Master 06/07: round, glossy beads, nearly touching, with small gold spacers. **Fix:** round beads (UV-sphere-like, 32-40 triangles in LOD0 for the 26 at the
   face opening, 24-32 for the necklace; low-rings are fine as long as the outline is round), diameter about 1.3× now so the gaps are about a third of a bead, a short gold
   spacer in each gap. Take the triangles from the cord, ring and legs (gold, cord and stone use 1,118 today; the legs under the gown can lose detail above the ankle).
   **Gate:** each bead's silhouette deviates at most 4 % from a circle in any of six views; LOD0 still ≤ 12,000.
6. **The veil's cowl is thin, flat and made of rings.** `head_pairs.png` rows 1, 2 and 4, `details.png` "Cowl" and "Neckline": the cowl is one band with two parallel
   steps, the back ends in a flat triangle. Master 06/07/09: a thick wool cowl that wraps round under the chin and sags in three to four deep, **uneven, diagonal** folds
   from shoulder to shoulder, deepest at the front, the lowest fold lying on the upper chest; at the back the cloth gathers in two or three soft folds over the nape and
   falls in a rounded drape to the shoulder blades (sprite sa4). The hood over the crown keeps its volume. **Fix:** model the cowl folds with 15-30 mm depth, different
   from fold to fold, crossing each other slightly; roll the front edge; give the back two long soft folds and a rounded end. **Gate:** in front view at chin, mid
   cowl and lowest fold height, the cowl's front profile has three to four distinct maxima with depths differing by at least 25 %; I judge it in `head_pairs.png`.
7. **The skirt has no folds.** `body.png`, `standing.png`, `details.png` "Hem": a smooth cone with a slightly wavy hem. Master 00-04: about ten broad flutes from the hip
   down, deepening towards the hem (deeper at the back and sides), the hem following the flutes. **Fix:** 8-12 modelled flutes, uneven in width and depth, 15-40 mm
   deep at the hem, fading out above the hip; the hem's thickness kept. **Gate:** count and depth of the flutes at 0.3 m height in the report, picture `review/hem.png`
   from the front, the side and below at 30°.
8. **The sleeve bells are stiff spoons.** `standing.png`, `arms.png` row "hang", `details.png` "Sleeve mouth": smooth shells with no folds, the mouth a round oval
   facing the camera, and the bells stand away from the body. Master and sprite sa0/sa2: soft cloth with three or four long folds down the bell, the mouth narrower
   and falling into a drooping point, the bell hanging close beside the thigh in Standing (sprite). In `arms.png` "overhead" the bells stand out like horns: that is the
   rig's job in stage 2 (sleeve chains under gravity), but the rest shape must allow it. **Fix:** three or four modelled folds per bell, a mouth about 25 % narrower
   (front to back) that droops to its point, the bell's inner and outer wall with real cloth thickness (keep the rolled rim). **Gate:** in the hang pose the bell's
   inner wall at most 6 cm from the thigh's outline in front view.
9. **The neckline.** Master 01/06: the round neckline is a scoop with a little skin showing above it, the necklace lying on the rim, half on skin and half on cloth.
   Now the gown closes higher and the necklace lies on cloth only. Lower the neckline by 15-20 mm at the front so a band of skin shows below the cowl, and keep the skin
   one shell with the neck.

## Stage 2, first step only (no rig on her yet)

Render `review/s2/donors.png`: for every clip of the brief's table, sprite frames (from `mm7_m372/native/`) and each named donor on its own body, at least eight frames,
front and side, at the party's eye height: `peasantf1` Standing, Walking, Running, Hit, Death, Fidget, Talk, Conv1; `ebora` Walking, Running, Death, Fidget2;
`nobleman` Hit. Add a table with each donor's trunk travel, shoulder twist and hand speed (`mm6_pmn2_astra/review/inputs/motion_strength.py`) and your choice per clip
with one line why. I choose from it.

## Deliver and stop

`review/STAGE1B_REPORT.md` (short: the nine faults, what you changed, the gate numbers), refreshed `head_pairs.png`, `close.png`, `face_three.png`, `details.png`,
`body.png`, `standing.png`, `hem.png`, `arms.png`, `lineup.png`, and `review/s2/donors.png` with its table. Then stop.
