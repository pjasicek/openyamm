# mercenary_fighting: mm8_m656, clip Attack

## 1. Verdict: no, this is not a cut. The user is right.
Axes: x = his left, y = to the victim, z = up. Sword mesh: blade along Y, edges along X (43 mm wide), flat along Z (8 mm). Speeds are at 52 cm up the blade, or at the tip where I write "tip".
- **The flat leads, not the edge.** Angle between edge and direction of the cut (0 = clean cut, 90 = slap): .50 s 82, .53 s 89, .57 s 84, .60 s 79, .63 s 73, .70 s 73, .77 s 80 degrees. You can see it at .60 s: from the front the blade is a thin line while it moves down at 5 m/s, so he slaps downward with the flat.
- **The blade lies across him during the whole blow.** It points 74 to 81 degrees to his left from .50 to .70 s, 88 at .73 s, and then back past him (107 at .80 s, 122 at .93 s). At the hit (.63 s) the hand is right (x -.13, y .60, z 1.26) but the point is at x +.60, y .85. This is the user's picture: arm straight ahead, sword sideways.
- **It cannot reach.** The tip never gets past y .85 m; the victim stands at 1.2 to 2 m.
- **Speed is spent too early.** The tip is fastest at .53 s (10.6 m/s), still above head height (z 2.03); at the hit it does 6.3 m/s, of which 1.1 forward.
- **The body does not carry the blow.** Shoulders are wound back 46 degrees at .27 s, but already square at .43 s with the hand still behind the head; from .57 to .63 s they do not turn on (19 to 16). A second twist comes when the blow is over: 8 to 74 degrees from .83 to 1.00 s (hips 12 to 47) while the blade hardly moves. This is much of "the motion overall".
- **Free arm:** from .13 to .90 s the open left hand hangs .43 to .62 m out to the side at chest height, like a scarecrow. The sprite has the elbow bent and the hand up near the body.
- **Feet:** the left foot steps .17 m and lands by .57 s, before the hit (good), but the ankles are only 13 cm apart sideways, as if on a rope.
- **Good, keep:** upright start, blade behind the head at the top (as on the sprite), hand path from above the right shoulder to before the left knee, elbow 99 degrees at the top and 160 at the hit, step before the hit, planted right foot, bent knees, trunk going from leaning back to forward, calm head.

**Cause (measured):** the donor is not to blame. In LoMM `BANDIT/Wattack1` the blade is the **minus Y** axis of `RHand1` (only that fits its stand: blade up and out to the right). At donor time .53 s it points (-.12, .91, .40), straight at the victim. `once()` in `clips.py` drops this and rebuilds the sword from the copied hand (`R[:, HR] @ K_SW`); in our clip it is then (.95, .21, .24), about 75 degrees off. `wield()` keeps the edge in the plane of forearm and blade, so a wrong blade direction also turns the flat into the cut. The pirate's README (mm8_m412_opus) already notes that this donor's wrist must not be copied.

## 2. The cut he should make
A descending forehand cut: from above the right shoulder, through the victim's head, neck and chest, to low before his own left knee. It suits the armour: the elbow goes up in front, so the shoulder plate only tips back; a flat side swing would push the plate into the helmet and horn.

| Time | Blade | Sword arm | Trunk, hips | Feet, free arm, head |
|---|---|---|---|---|
| 0 to .34 wind up | from upright back over the right shoulder; point behind, 10 to 20 degrees below level at most | hand to right of helmet, z 1.60, elbow about 95 | shoulders -40, hips -20, lean back at most 10 | weight on right foot; left hand rises before the chest; eyes on victim |
| .34 to .50 start | point still behind, hand leads | elbow comes forward first | **hips turn first**, shoulders follow (-20 at .45) | left foot steps .25 m forward, .20 to .25 m beside the right |
| .50 to .57 throw | upright over the hand at about .55 | forearm opens, 100 to 140 | shoulders +10 | left foot flat by .55; left elbow pulls back |
| **.60 to .67 hit** | **point to the victim: side within 15, 45 above level falling to 20; height 1.8 to 1.4 m; edge first** | hand x -.10, z 1.25, elbow 155 to 165, not locked; wrist closes towards the little finger | shoulders +20 to +30, hips +15, lean 8 to 12 | front knee bent, rear heel light |
| .67 to .85 through | passes level at about .72, ends low, 35 to 45 to his left, still pointing **forwards** | hand to x +.10, z .80 | stops at +35 to +40, lean at most 20 | left hand at the left hip or ribs |
| .85 to 1.05 | short stop there, point towards the enemy | elbow bends | no second twist | eyes on victim |
| 1.05 to 1.80 back | point rises **in front of him** to upright | hand to the carry | unwinds evenly | left foot steps back 1.15 to 1.45 |

## 3. How to get there
- **Keep the donor `BANDIT/Wattack1`; repair the sword.** In `clips.py`, Attack: take the blade from `-Y` of `RHand1` (from `work/donors/b_w1.npz`, same frame change as the body) and pass it to `wield()` instead of `sword_dir(R, ...)`; keep the blends to `CARRY`.
- **Open the wrist limit for this clip:** `wield(..., lo=-.62)`. Today's -.42 keeps the blade at least 54 degrees off the forearm, so it stays too steep at the hit. -.62 gives 42 degrees; -.85 gives 30, but that is more than a real wrist does in a stiff gauntlet.
- **I calculated this** with the installed forearm, nothing else changed (`lo=-.62`): .63 s blade (-.14, .67, .73), point y 1.17, z 1.81; .67 s side -6, 30 above level, point y 1.33, z 1.50; .70 s y 1.39, z 1.27; edge 15 to 28 off the cut from .50 to .77 s. So one repair fixes direction, reach and most of the edge. The last 10 degrees: roll the hand about the blade into the plane of its movement. Blade line stays .36 m or more from the head joint and .42 from the thighs.
- **Retime:** warp `(0,0) (.34,.20) (.48,.38) (.62,.55) (.80,.72) (1.15,1.04) (1.80,1.70)`: donor .40 to .55 in about .13 s instead of .18. `impact` can stay .63, or go to .65 for the chest.
- **Trunk:** hold back the donor's shoulder and hip turn after .72 s; add hip turn before .55 s. Drop `swing_arm` and `rot_ex` first and put back only what clearance needs: they were tuned for the sideways blade.
- **Free arm:** own keys through `left_arm` or two-bone solving. **Feet:** `L1_` to .25 m forward and .06 to .08 further out.
- **Other donors, measured only:** `SKELETONWARRIOR/Wattack1` (blade to the victim within 1 degree at .40 s, about 19 m/s, feet still, but it ends behind the right hip); `ORC/WAttack1` (more round, side cut); `1Hand/SwordAttackR1` (forehand, edge about 15 off by the knuckles, but the shoulders turn far too much for this armour). None beats the repaired Bandit.
- **Risks:** hand and forearm roll by about a quarter turn against today: check gauntlet cuff, fist and forearm twist on every frame; the blade behind the head against horns, hair and right plate; low end against skirt tabs and left knee; wider step against the skirt panels.
- **Fidget has a similar fault:** at .80 to 1.27 s the blade lies across to his left (side 97 to 107); the sprite lifts it upright before the face. Give it own blade keys. Hit is close enough to its donor. Walk and run: no sword fault seen.
- `mercenary_fidget.png` shows the **walk**, not the fidget; film it again.

## 4. Limits for a new version
1. From .60 to .70 s: blade side angle within 15 degrees of the victim, and never past 60 to his left before .95 s.
2. From .53 to .75 s: edge at most 20 degrees off the cut, at `impact` at most 15.
3. At `impact`: point at y 1.15 m or more, |x| at most .25, z 1.3 to 1.8; greatest y of the clip 1.35 or more.
4. Speed at 52 cm up the blade at `impact` at least 9 m/s and at least 65 % of the clip's peak (today 5.4, 57 %).
5. Shoulders turn at least 15 degrees forward in the .10 s before `impact`, never beyond +45, no second turn; left hand never more than .45 m out from .40 to 1.0 s.

## 5. Not checked
- No new clip was built or filmed; the calculated blade is a line, not the mesh, so contact with horns, plates, skirt and fingers is open. The faster timing and the speed limit are estimates.
- Donors were judged by numbers, not by film. The donors' edge direction is unknown. For `1Hand` the blade is guessed from the fingers.
- Not looked at: the game itself, Death, far levels, sounds; whether the sprite steps with the left or right foot.
