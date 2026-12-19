# Lead review of stage 1 (Claude, 2026-12-18)

Good and to be kept: proportions and height (1.750 m), level shoulders, the one-piece neck and its turn trials, the V collar,
the arm bands, the finger separation, the closed mesh, the hem's shape. Beside the woman and the guard he fits the set.
**The head is not accepted.** It passes IoU and landmarks and still reads as another man in a beret. Fix part A first, then
the body points in part B, then do stage 2 (part C) in the same run.

## A. Head (compare 06, 07, 08, 10 with the masters side by side, in grey, at the same size)

1. **The hair is a beret** (07, 08, 10, every neck trial): a thick cap with a rolled rim that overhangs forehead, temples and
   ears, over a shaved-looking temple. Hair must grow out of the skin. At temples and above the ears the volume starts at the
   hairline with no step and carries on into the sideburn and behind the ear down to the nape. Only the front locks rise and
   lean forward, as in 08/10, and their lower edge is made of five to seven broad lock tips of different length, not one
   smooth lip with a central notch. The crown and back get broad flowing locks (09 shows their whorl) instead of random dents.
   Gate: along the temples, above and behind the ears and at the nape the shell leaves the skin at ≤ 45° and stands ≤ 8 mm off
   it within 10 mm of the hairline; no rim shadow in 06/07/08/10 outside the front locks.
2. **The expression is a smirk under angry brows.** The master's mouth is level and calm: corners at the height of the lip
   line, no upturned corner creases, fuller lower lip with a soft lower edge instead of a pointed shield shape. Brows: the
   master's are thick, nearly level, with a soft arch; yours dive to the nose and end in hard polygon tips. Remove the two
   glabella furrows. Gates: mouth-corner height against lip centre, and inner/outer brow slope, within 1 % of head height and
   3° of the master in 06. Aim for friendly-neutral; if in doubt, calmer than the master.
3. **Irises are rounded squares.** Round, at least 16 segments, partly covered by the upper lid; pupil centred.
4. **Dents and creases:** the horizontal dent across each cheekbone, the pit in the chin, the pinches at the mouth corners, the
   nick beside his left ear lobe, the crease from temple to eye corner. The cheek is one calm surface from cheekbone to jaw.
5. **Profile (08, 10):** the nose tip turns up like a ski jump; the master's bridge is straight and the tip level and fuller.
   The jaw needs its angle below the ear and a clear line from there to the chin; now cheek, jaw and neck run together, and a
   loose fold runs from behind the ear to the nape. Gate: forehead-to-chin contour within 1.5 % of head height at every
   row against both profiles.
6. **Ears:** a ring with a hole. Model helix, antihelix, concha, tragus and lobe in simple broad forms, lying at the master's
   angle to the head.
Deliver `review/head_pairs.png`: the four views, clay beside the desaturated master. Look at it and ask whether it is the same man.

## B. Body

1. **Upper back (03, 04, `shoulder_*_side`):** collar, a step, then a corner at the shoulder blades. One smooth curve from nape
   to waist, the collar following the neck.
2. **Shoulder width when the arms hang:** the sleeve caps push out and read as padding. Width over the cloth in the hanging
   pose ≤ 0.53 m, with a rounded deltoid that falls into the arm. Remove the hard-edged patch on the chest in front of each
   armpit.
3. **Belt:** constant width all round, as in the masters. Remove the hexagonal plate; the ring lies on the belt.
4. **Trousers:** the outer thighs bulge out under the tunic hem; they must come from under it. A few broad, soft folds at knee
   and ankle.
5. **Shoes:** high, wide blobs. Lower toe box, a narrower waist, a visible heel and a thin sole, as in the masters.
6. **Hands:** give the back knuckles and a hint of tendons and the palm its thumb and little-finger pads. Shape only, no
   texture-like detail.
Stay ≤ 12,000 triangles: take them from hidden lining, belt and arm interior, never from the face or fingers. Re-run every
stage 1 gate and trial.

## C. Stage 2

Your G1 choices are accepted (installed Standing, Walking, Jog, Fidget, Hit; MM9 `die1` for Death and its last pose for
Dead). Follow stage 2 of `BRIEF.md`, and:
- **Standing:** the installed man stands with his legs wide apart (`review/ingame/before/01-close.png`). Ankles 0.20–0.27 m
  apart, toes out no more than 15°, knees soft, arms hanging close without touching the tunic. Fidget, Hit and Death start
  from that stance.
- Shoulders level and relaxed in every frame of Standing, Walking and Fidget. Render these three also from behind.
- Walking: hips and shoulders counter-rotate calmly, hands relaxed, no marching.
- Report clip durations, stride of Walking and Jog, scale measured in the final Standing, joint names for upper body, neck and
  head.
- Contact strips at the party's eye height, plus `review/standing_lineup.png`: Standing beside the woman's and the guard's.

Write `review/STAGE1B_REPORT.md` and `review/STAGE2_REPORT.md`. No UVs, no Meshy, no install. Stop.
