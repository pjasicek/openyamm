# Lead review of stages 1b and 2 (Claude, 2026-12-19), and the order for stage 2b

Accepted, do not touch: proportions, hands and grip, glove, belts, buckle, scabbard, tunic, greaves, sword, skeleton and names, grip frame, impact time and place, Walk2/Jog/Sprint strides and leg work, cape weight in the Attack, cut direction (flat, his right to his left, as in the sprite), Dead.

`review/inputs/lead_jumps.py` (mine; output `lead_s2_jumps.txt`) prints the speed of hips, chest, head, hands and blade tip every 1/60 s. Your peak table hides what it shows. Use it as a gate.

## A. Clips

1. **Attack: the whole body teleports.** Hips 0.1-0.2 m/s from 0.35 to 0.48 s (a freeze), 1.7 at 0.55, **9.8 at 0.567-0.583, 1.4 at 0.600**; chest and head the same. That is a 33 cm slide of the whole man in one 1/30 s frame, and the tip's 66 m/s comes mostly from it. Wanted: the weight goes forward over 0.42-0.64 s, driven by
   the rear leg. Gate: hips at most 3.0 m/s, chest 3.5, head 4.0; hip speed changes by at most 1.2 m/s per 1/60 s; no interval longer than 0.07 s between 0.15 and 0.75 s with hip **and** hand under 0.3 m/s. Order of the peaks: hips, then chest, then hand, then tip, 0.02-0.05 s apart.
   The blow must keep hand 18 m/s or more and tip 32 m/s or more **from the turn and the arm**; speed rises over at least four 1/60 s steps before its peak. If the full travel does not fit, take less travel, not a faster slide. Planted feet stay planted; the front foot steps during the wind-up.
2. **Attack wind-up.** Sprite `noblata1/2` and the highwayman carry the blade **low and back at his right**. Ours swings it upright past the head (tip at 1.81 m at 0.30 s, then down to 1.16). Lead it from the guard outwards in a low flat arc, tip never above his shoulder before the blow. His left hand stands in front of his face from the player's eye
   (`player.png`, 0.30 and 0.45): carry it at chest height to his left.
3. **Attack recovery** 0.80-1.02: two separate jerks (hand 8.9 m/s at 0.88, tip up to 1.59 m). One calm arc back, hand 5 m/s at most, tip below the shoulder.
4. **Hit:** hips jump from rest to 7.3 m/s (24 cm in one frame). Keep the jolt quick, but from the chest and head: hips 3 m/s at most, head 6, knees give 12-15 cm at most, then arms open to both sides as in `noblwic0/d0` and as the donor does (our left hand opens, the sword arm hardly).
5. **Death:** from 0.40 to 1.10 s he kneels upright and holds the sword out level like a lance: a dying man posing for 0.7 s. Wanted (`noblde*`): he folds while he sinks, head drops, trunk bends 25-40° forward and sags further while he kneels (use `nobleman` Hit2, the part where he folds), the sword arm falls until the blade's tip touches the
   floor, at most 0.35 s on the knees, then he tips over in one accelerating fall, hits the floor, a small bounce, the cape settles last. Length may fall to 1.5-1.7 s. No part of the body still for more than 0.12 s before he lies.
6. **Fidget:** the left hand lifts an empty hand for 1.4 s because the donor looks at his dagger. Left arm stays down and swings a little; he only raises and looks along his own sword.
7. **Standing** does not breathe (chest 0 mm). A quiet breath from the spine, chest 4-6 mm, shoulders follow, cape hem 5 mm. The installed one moves 10 mm.
8. **Jog, seen from behind:** the cape swings to the side by more than a body width, twice per cycle. Halve it. In Walk2 the cape hangs out behind him like a board at 25°; about 12-15° at the hem, curved, not straight. Running and Sprint: lean the trunk 6-8° further forward, as the old one did.

## B. Head (last geometry round before UVs)

The face is better: cheeks, jaw, moustache fit. Still wrong, in `clay_06`, `clay_07`, `close`, `look`:

9. **Hair front.** From the front and in three-quarter view the hair still ends on the forehead in a thick cut edge, like a cap, with short teeth hanging to both sides of the parting; from above (`look.png`, middle row) there is a **deep dark pit** in the lock on his right and spikes at the front edge. Build this part new: at the parting the hair
   starts **flush with the skin** and rises backwards; each wing first goes up and out in one rounded roll and then falls in front of the temple and ear. The edge towards the skin is hidden by the roll, it never lies on the forehead as a ledge. No pit, no tooth. Check it from 06, 07, from 35° above and from the player's eye.
10. **Hair sides** are flat boards (07, 10): a gentle outward bow at ear height and a slight wave, ends not cut straight.
11. **Eyes** rise to the outer corner, with a long sharp lash line; the master's are level, more open in the middle, the outer third of the lid hangs a little. Lower the outer corners by 1-1.5 mm, shorten the line. Round the hard dents in the cheeks at mouth height.
12. **Collar:** the black hole between collar and capelet on his left is still there (`clay_07`, `details`). Close it from every angle above 30° below the horizon. The undershirt collar has hard vertical edges: make it round.

## C. Body

13. **Capelet** outline is still a polygon at the shoulder (`clay_06`, `clay_07`, `lineup_rig`), and a flat shelf runs round the neck. More rings over the shoulder, smooth curve from the collar. Take the triangles from `Return` (794) and from the cord, which needs fewer sections.
14. **Cord** tapers to a blade beside the clasp and looks like a scalloped edge elsewhere. Round section, even 17-19 mm thickness to its ends, which go under the clasp.

Ceiling 12,000 stays. Replay stage 1 gates for what you changed, then stage 2 gates, half frames included. Show for Attack, Hit and Death a speed chart before/after, new strips, `player.png`, `look.png` plus one view from above, `close.png`, `head_pairs.png`. Old pictures to `review/before_2b/`.
Watch each video at normal speed and say in the report what you see. `review/STAGE2B_REPORT.md`, then stop. No UVs, no Meshy, no install.
