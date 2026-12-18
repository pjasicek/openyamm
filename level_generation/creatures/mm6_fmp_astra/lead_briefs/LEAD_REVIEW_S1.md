# Lead review of stage 1 (Claude, 2026-12-18)

Good, keep: height and proportions, head size, bodice, bust and waist, the skirt's folds and wavy hem, the apron as a real second layer with closed
edges and matching rows, waist tie and bow, cuffs with buttons, stand collar, finger separation, the one-piece closed mesh, the layer trial.

**The head and the shoulders are not accepted.** They pass IoU and landmarks and are still not the woman of the masters. Do part A and part B first,
then stage 2 (part C) in the same run. UVs are not frozen and no Meshy before I have seen the new head.

## A. Head (compare 06, 07, 08, 10 with the masters, in grey, at the same size; the male peasant's 1b head is the standard to reach)

1. **Expression.** She glares. Remove the two furrows above the nose and the dark hollow at the inner eye corners. Brows: yours are hard-edged
   polygons whose inner ends dive to the nose; make them level and soft, inner ends 2–3 mm higher, outer tails as long as the master's. Where the
   master itself looks stern, be calmer than the master.
2. **Mouth.** It is about a fifth too wide and ends in two dark pits with pointed corners. Master 06: corners 270 px apart on an 1800-px-per-1000-px
   crop, yours about 330. Fuller, softer lips, a closed calm line, corners closed and level, no pits, soft lower edge. Gate: mouth width within 2 %
   of head height, corner height within 1 %, no open gap at the corners.
3. **Eyes.** The irises are cut to rounded squares; the lids end in long V-shaped slits, worst in 08/10. Round iris, at least 24 visible segments, the
   upper lid covering its top quarter, the lower lid just touching it; almond eye with a soft inner corner; eyeball surface filling the opening in
   profile, no wedge of darkness behind it.
4. **Ears.** A pointed fan with a hole, tilted back. Rebuild as you did for the male peasant: helix, antihelix, concha, tragus, round lobe, upper third
   covered by hair, at the master's place and angle (08, 10).
5. **Nose.** Nostril wings are missing in 06 and the tip is cut off below in 08. Rounded alae, level full tip, short clean underside.
6. **Jaw and chin.** In 06 the cheeks run in corners into the neck; in 08/10 there is no jaw line from ear to chin and the chin is a polygon. Full
   cheeks, round chin, one smooth jaw edge from below the lobe, the neck starting inside it, soft recess under the chin. The little dark point under
   the chin goes. Gates: face width in 06 at mouth, lower-lip and mid-chin height within 2 % of head height; profile contour forehead to chin within
   1.5 % at every row in 08 and 10.
7. **Hair.** The relief is random dents, worst on her right side and at the back (07, 09, 10). Make six to eight broad, calm ridges per side, flowing from the
   parting over the ear to the tie, all running the same way, as in 08 and 09. Hairline: smooth curve instead of steps at the temples and behind the
   ear; hair starts at the skin without a ledge (≤ 45°, ≤ 8 mm within 10 mm of the hairline). In 06 the side masses bulge too wide at the temple
   and break off above the ear; follow the master's outline down to the tie.
8. **Ponytail.** A smooth sausage. Give it three or four lengthwise ridges, a fuller middle and an uneven tapered end; the tie round and snug.
9. **Cap.** The outline is a polygon (06, 08, from above). Enough segments that the silhouette is round at 1 m (no visible corner at 1254 px), a soft rolled
   top edge, two or three soft creases in the crown. It must look like cloth, not a tin lid. The band point over the forehead is right.

## B. Body

1. **Shoulders are too broad and square** (`shoulder_hang_*`, `lineup`): wider than the male peasant's, flat on top, then a corner, with sleeves like a
   weightlifter's. Widths over the cloth with hanging arms, at a fraction of height below the cap top; master = `05`:

   | Height below top | Master | Yours |
   |---:|---:|---:|
   | 0.20 H | 0.344 m | 0.455 m |
   | 0.22 H | 0.398 m | 0.495 m |
   | 0.24 H | 0.421 m | 0.503 m |
   | 0.30 H | 0.452 m | 0.515 m |

   Sleeve thickness at 0.34 H: master 0.091 m, yours 0.106–0.116 m. Gate: every row within 0.02 m of the master in the hanging trial and later in
   Standing; a gently falling line from collar to deltoid and a round fall into the arm. Keep a little fullness in the upper sleeve, as cloth. The
   straps follow the shoulder instead of forming a flat yoke. Keep the A-pose IoU gates; if they conflict, the hanging pose wins and you report it.
2. **Upper back (side views):** a corner at the shoulder blades. One smooth curve from nape to waist.
3. **Sleeves** get three or four soft diagonal folds at the inner elbow and towards the cuff instead of the swelling forearm.
4. **Hands.** Saw-tooth webs between the fingers, shading breaks across the knuckles (`open_back_*`), a hard oval dent in the palm (`open_palm_right`). Round
   webs, soft knuckles, thumb and little-finger pads, slightly curled fingers of a little more even width.
5. **Cuffs:** a visible air gap round the wrist from some angles is fine, but no look into an empty sleeve.

Stay ≤ 12,000 triangles: take them from the skirt lining, the skirt's middle rows, the straight parts of the sleeves. Never from face, hands or cap outline.
Re-run every stage 1 gate and trial.

## C. Stage 2 of `BRIEF.md`, completely

Your G1 choices are accepted: MM9 `stand1` rhythm under her own stance, installed Walking, Jog, Fidget, Hit, Death, and Dead as Death's end pose. Also:
- **Arms.** The installed clips hold them off the body like a doll's. Bring them in: in Standing and Walking the hands hang 2–5 cm beside the skirt, elbows soft,
  hands curled, palms towards the body. The skirt is wide, so the forearms rest along its slope instead of sticking out.
- **Standing** must not move in step with the finished woman, who uses the same source: different length or phase, plus a small slow weight shift of her own.
- **Walking** has a short 0.80 m stride at 0.8 s. Check it with the gait gate at her game speed; if the feet trip too fast, lengthen the stride (up to about 1.1 m) and
  the cycle together. Head calm, hips and shoulders counter-rotating a little.
- **Jog:** one hand may gather the skirt if it looks natural; do not force it. No elbows pumping like an athlete's.
- **Death:** hands go to the belly as in `fmpdyib`–`fmpdyid`, knees, then forward. In the installed fall the hands and arms sink into the skirt: yours must not.
  **Dead:** head turned to one side, cap still seated, one arm bent beside the head, skirt and apron lying flat and wide over the legs.
- **Apron lag and gap gates** exactly as `BRIEF.md` states, with a strip that shows Walking and Jog from the side at the hem of the apron.
- Report clip lengths, strides, scale in the final Standing, upper-body root and look nodes.

Deliver `review/STAGE1B_REPORT.md` and `review/STAGE2_REPORT.md`; `review/head_pairs.png` in the same layout; `review/head_game.png` (Standing, head and shoulders, front,
three-quarter, side, from the party's eye height at 2 m); `review/standing_lineup.png` beside pfem, the male peasant and the guard; strips, `Dead` views, turntable.
Keep the first version's pictures in `review/s1/`. Look at everything at full size and fix what is wrong before you report. No UVs, no Meshy, no install. Stop.
