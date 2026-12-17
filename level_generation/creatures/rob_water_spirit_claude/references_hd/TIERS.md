# rob_water_spirit tiers (lane L1, 2026-12-10)

- A: Murky Elemental (811), Maestro `xm1046`, folder `references_hd/`
- B: Abyssal Elemental (812), Maestro `xm1047`, folder `references_hd/tier_b/`
- C: Sea Witch (813), Maestro `xm1048`, folder `references_hd/tier_c/`

The three sets differ in outfit (A smooth aqua skin, one head crest fin; B marbled deep blue, a spiky fin crown and hip fins; C a dark marbled body, a large frilled fin hood and a cloth sash): three master sets. The variant cuts the snake hair, the quiver and the tail's rattle, and adds a fish FLUKE at the tail tip and each tier's head fins (tiers hide the fins they lack). The body, arms and tail curve keep the base outline.

Read from each tier's `standing_views.png` beside the base masters (`rise_of_baa/work_l1/water_spirit.png`-style sheets, l1_family_sheet.py).

## Gate notes (lane L1, batch 3, 2026-12-10)

- The first 00 drafts redrew and moved the body, shortened the tail and drew a tiny fluke (IoU 0.77-0.80). The one
  correction kept the pose but drew it about 3 % larger and shifted. Each tier's 00 was then fitted (rows below 0.35,
  raw/prefit/) and conformed to the gorgon's 00 (`l1_ws_conform.sh`). Kept as drawn: the band above 0.47 (head,
  fins, shoulders, arms) and the fluke. The lower-band IoU is now 0.89 for A, 0.86 for B and 0.84 for C; the rest is
  the fluke.
- A: a small step where the tail meets the fluke (about x 320, y 860).
- The first selections are in raw/selection1/.
- RUN 2 (01-04) was likewise drawn off the gorgon's outline (lower band 0.70-0.94). Each view was fitted and conformed
  the same way (`l1_ws_conform_views.sh`), keeping each view's fluke as drawn. Lower-band IoU after: A 0.90/0.96/
  0.92/0.94, B 0.88/0.80/0.77/0.80, C 0.89/0.82/0.84/0.85 (01/02/03/04). The rest is the fluke in place of the
  rattle.
- Remaining: A's fluke is drawn smaller in 03/04 than in 00. In C's 04 the strip under the tail is a texture-copy
  fill with a step where it meets the fluke. Each view has a small step where the conformed tail meets the kept
  fluke.
