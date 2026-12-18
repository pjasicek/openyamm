# Lead review of stages 1b and 2 (Claude, 2026-12-18)

Large step forward. Accepted, keep: height, shoulder width, dress, bow, cuffs, finger shapes, Standing's timing and stance, Walking (1.070 m, 0.900 s), Jog (1.460 m),
Fidget, Hit, the fall with the hands on the belly, the apron as its own moving layer, the calm brows, round irises and mouth width. This is the **last
shape round before the UV freeze**: do only the points below, re-run the gates they touch, and stop for my look at the head. No UVs, no Meshy, no install.

## A. Rig fault: the head must be rigid

1. `bind.py` ramps the weight from `B_Neck` to `B_Head` with height through the face, so the face shears when she looks around (`s2/aim.png`: streaks across the cheek, a
   pointed chin at pitch -35°, a 60° turn that only shows 43°). Everything above the jaw edge belongs **100 % to `B_Head`**: face, jaw, chin, ears, hair, cap; the tie and the
   ponytail root too, with the tail on its own chain. Only the neck below the jaw edge blends `B_Head` > `B_Neck` > `B_Spine2`, over the full visible neck. Gate: in every look
   sample no distance between two head vertices changes by more than 0.1 mm; nose direction follows the commanded yaw and pitch within 2°. Then re-run all look samples, also for
   the tail against collar and back. If full pitch makes the chin meet the collar, tuck the collar's front edge or let the neck lean; do not soften the head again.
2. The same shading streaks run across the cheek in every strip and the turntable at rest ("war paint" lines from nose to ear). Find the cause in mesh, normals or review renderer and
   remove it. The strips must show the same calm cheek as the Cycles renders.

## B. Head shape

1. **Jaw and neck (06, `head_game`, shoulders sheet).** The lower face is now a narrow wedge, pinched at the jaw, and the neck flares out again below it like a ring. In the master the cheek is full,
   the jaw runs in one soft curve into the neck, and the neck is a straight column. Outline on her left side in 06, px right of x = 650 in the 1254 px master:

   | Row | 640 | 700 | 720 | 740 | 760 | 780 | 800 | 820 |
   |---|---:|---:|---:|---:|---:|---:|---:|---:|
   | Master | 193 | 176 | 164 | 154 | 153 | 152 | 151 | 151 |

   Yours is near 115 at row 790 and near 150 at row 830. Gate: within 10 px at every row from 600 to 860 on that side, mirrored on the other; no notch anywhere between ear and collar, front and back
   (`clay_09` shows two notches and little skin tabs beside the tie). The chin is broad and round, its lower edge at the master's row, not a wedge.
2. **She must look like the master, not just measure like her.** Broad oval face, full cheeks, a firm rounded chin, deeper-set eyes under a soft brow bone. Yours has flat eye sockets and a thin lower face and
   reads as another person. Open the sockets a little at the inner corner, give the upper lid its fold, close the eyes slightly (the upper lid covers the iris' top quarter).
3. **Lips:** in 08/10 the lower lip is a separate wedge with a hard facet. One soft roll each, closing in a calm line, softer corners.
4. **Nose:** rounded wings with a soft crease to the cheek (06, 07), level tip, clean underside in 08/10.
5. **Ears:** still a cup with a triangular hole. Use the ear topology of your male peasant (`mm6_pman_astra`), scaled to her and with the upper third under the hair.
6. **Forehead and temple:** remove the fine crack under the hairline over her left eye and the second line below her left brow tail.
7. **Hair.** At the back the ridges run level round the head like a beehive. They must fall from under the cap and **converge towards the tie** (09): nearly vertical in the middle, sweeping in a V from the sides.
   On her right side (10) the dents are still random: same flow as on her left. Hairline at temple, behind the ear and at the nape as a smooth curve without polygon corners.
8. **Ponytail:** now an onion. Longer than wide (about 1.8 : 1), full in the middle, lock ridges along its length, an uneven soft end.
9. **Cap:** better. The crown still shows five straight edges in 06/08/09: one or two more rings towards the top so that the outline is a curve, and a slight soft dent so that it reads as cloth.

## C. Arms and shoulders

1. **Elbows (`shoulder_hang_front`, Standing, Walking).** The forearm kinks outward at the elbow, as if it bent sideways, with a step in the sleeve. An elbow bends only forward. Tilt the whole arm 6–9° outward from the
   shoulder instead, upper arm and forearm in one line from the front, a soft bend of 10–20° forward from the side. Gate: from the front, upper arm and forearm within 5° of each other in Standing and Walking;
   hands still 2–5 cm beside the skirt; the width table still within 0.02 m.
2. **Strap and sleeve cap (`s2/shoulders.png`).** The strap ends in a corner like an epaulette, then the sleeve drops a step below it, and at the armpit the bodice edge has a jagged tooth. The line from collar
   to deltoid is one falling curve across strap and sleeve with at most the strap's own 3 mm edge; the armhole is a clean oval seam.
3. In Death (frame 15) the sleeve bulges at mid upper arm: keep its thickness within 20 % of Standing.

## D. Skirt

1. **Walking and Jog:** front and back kink outward at one height, like a lampshade. Spread the bend over the whole lower half, knee by knee, with the back hem trailing a little later than the front.
2. **Dead:** the skirt stands higher than her back and arches off the floor like a shell. Let it collapse: over the legs at most 0.22 m high, falling to about 0.08 m at the hem, the hem touching the floor all round, folds wide and flat.
   Still no look inside and no cut legs. Blend it into Death after frame 32 without sliding.

Deliver: updated `head_pairs.png`, `head_game.png` (add a fourth view from behind), `standing_lineup.png`, `s2/aim.png`, `s2/shoulders.png`, all changed strips, `Dead` views, and `review/STAGE2B_REPORT.md`. Keep this version's pictures in
`review/s1b/`. Stay ≤ 12,000 triangles and ≤ 110 bones. Before you report, put `head_pairs.png` up and ask whether a stranger would say the two columns are the same woman; if not, go on. Stop.
