# elf_fighting: Elven warrior (mm7_m218), Attack, as a spear fighter would do it

## 1. Verdict: it does not make sense as a thrust. It is a sideways sweep that passes the target for two frames
- **Weapon line.** The shaft lies across the body, 77 to 82 degrees off the target, from frame 11 to 19 (.37 to .63 s). It swings in 59, 41, 26, 21 degrees (frames 21 to 24) and out again to 34 at frame 26. It never gets closer than 21 degrees, and never slides along its own line, which is what a stab is.
- **Speed.** At the peak (frame 22, 10.3 m/s) only 7.2 go forwards. From frame 24 the tip moves back. At the game's hit (.88 s) it is already 20 cm behind its furthest point and leaving at 3 m/s.
- **Grip, the root cause.** In the stand the little finger is on the blade side, the thumb on the butt side (measured on the rig). That is right for carrying point-down behind. The left hand keeps this grip, and the right hand takes the same reversed grip (`sign: 1`). With both hands reversed at chest height the forearms must lie across the shaft: the crossed arms the user saw at .73 s. A two-handed thrust needs both thumbs towards the blade and the rear hand at the hip.
- **No drive.** The right hand sits 26 to 28 cm in front of the left one through the blow; nothing slides through the front hand, and the rear hand does not push.
- **Hips and feet are too early.** The right foot is down at frame 18 (.60 s), the pelvis is furthest forward at 20 and 21, and he already rises (head 1.28 to 1.37 m) while the tip goes out. The right shoulder leads by 12 degrees, the wrong way for a left-handed thrust. Ankles only .51 m apart: a step, no lunge.
- **Fault in the return.** The tip goes 5 to 7 cm under the floor at frames 36 to 38.
- **Keep:** left foot planted, right knee lifted and right foot stepping (correct for him, see 2), eyes on the target, 1.40 s, start and end in his stand, loincloth handling.

## 2. What it should be: a one-handed overarm lunge with the left hand
His carry already holds the spear in the overarm grip. If the hand rises from the hip to beside the ear, the point swings down and forward by itself until it faces the victim: no change of hands, no regrip, and the way back is the same arc. Right foot forward with the left hand striking is the thrower's order (opposite foot leads), so the hips can turn the left shoulder into the blow. The right hand stays off the shaft.

| Time | Weapon | Left hand (metres; forward = towards victim) | Trunk, hips, feet, head |
|---|---|---|---|
| 0 to .30 raise | point passes down beside the left leg, then forward; hand above 1.10 m before the shaft is upright | rises outside the body, .5 to .6 to his left | weight on the left leg, right foot leaves the ground |
| .30 to .62 cock | level to 12 degrees down, within 15 of the target, aimed at the chest | beside the ear, about 1.45 high, .6 to the left, elbow bent | left shoulder drawn back about 20 degrees, right knee high; short hold so the player reads it |
| .62 to .76 step | line stays, tip creeps forward | stays back, travels with the body | right foot lands long at about .74 to .76, before the arm goes; hips start first |
| .76 to .87 thrust | blade runs along its own line, 15 to 20 down, tip to 1.7 m or more, about .95 high | shoots .5 to .6 forward, elbow nearly straight, fist stays closed: no sliding | left shoulder comes 20 degrees in front, pelvis still going forward, left heel up, right shin upright, right arm back as counterweight; head level, eyes on target |
| .87 to .93 hold | still | still | deepest point of the lunge |
| .93 to 1.05 pull | straight back along the same line | back to the ear | push off the right foot |
| 1.05 to 1.40 | the raising arc in reverse, tip clear of the floor | down to the hip | right foot back, body upright, his stand |

**Two hands?** I tried it: left hand as above, right hand under the shaft with the thumb forward. The right arm is 10 to 12 cm too short at the blow (up to 20 while raising) and lies across chest and chin again. A proper low two-handed thrust would need the left hand turned round, that is a visible change of grip or another stand. Not advised.

## 3. How to get there
- **Tried on his own rig** (scratch copy, nothing changed in the project): present legs re-timed, own hand path, `motion.hold` for the left arm. It reads as a stab from front, side and quarter. Full reach at frame 26 (.87 s): tip 1.72 m forward (now 1.58), 22 degrees off, of which about 10 sideways; cock 12 degrees off; tip lowest 9 cm above the floor; shaft at least 14 cm from skin (his left forearm and hand left out), 16 from the stick, 17 from the leaves.
  Pictures: `/tmp/claude-1000/s/396160499640/scratchpad/elf_fighting/one3b.png` (large), `/tmp/claude-1000/s/396160499640/scratchpad/elf_fighting/one3.png` (whole clip), `/tmp/claude-1000/s/396160499640/scratchpad/elf_fighting/two.png` (rejected two-handed trial); script `p3.py` beside them.
- **Keys of that draft**, left hand from the left shoulder joint (his left, minus = forward, up) and blade direction: .15 (.20,-.16,-.27) (.02,.30,-.95); .28 (.20,-.20,-.05) (-.02,-.62,-.78); .44 (.21,-.06,.08) (-.05,-.95,-.25); .64 (.21,.06,.06) (-.12,-.97,-.17); .76 (.20,.03,.08) (-.14,-.96,-.20); .86 (.04,-.42,.13) (-.17,-.92,-.33); .92 (.04,-.42,.11) (-.17,-.91,-.35); 1.04 (.17,-.14,.10) (-.10,-.93,-.33); 1.15 as .28; 1.26 as .15.
  Smoothing .7 instead of 1.2 frames. Trunk turn over the three spine joints: 0 at 0, +10 at .30, +18 at .62, +14 at .76, -26 at .87, 0 at 1.10. `lean` .6. Body time to donor time: .25 to .23, .45 to .38, .60 to .47, .76 to .60, .92 to .72, 1.04 to .86, 1.40 to 1.40.
- **`solve.py`, `attack()`**: hand path from the shoulder instead of the chest; new keys; the trunk turn; the right arm free all the time (`free_arm`), so the right-hand `hold`, `bulge`, `REACH` and right `shrug` go. **`legs.py`, last block**: re-time as above; right footprint from -.50 to about -.65, landing at frame 22 or 23 and leaving at about 31. Then loincloth step, gates, export.
- **`actors.yml`**: `impact` from .767 to about .86, three rows, both attack events.
- **Best donors** (measured and drawn as stick figures; all right-handed, so mirror them): `2Hand Spear/…Attack5` for the body: left foot leads, right shoulder comes through, right hand alone carries the blow at shoulder height, reach at .67 s. `1Hand/…Spear-Attack-R1` for the arm: hand drawn back at head height, then straight out. Use timing, hips and shoulders only: in both the thumb points to the blade, so their wrists do not fit him. Attack1, 6 and 7 are two-handed and R2, R4, R5 low, all with a thumb-forward grip: wrong for his carry. MM9 `GUARD` Hattack1 and 2 (sheet seen) are axe blows.
- **Risks.** Left shoulder twist reaches 115 degrees in the cock (the solver's cost rises from 75): bring the elbow lower or further out and look at the armpit. Wrist sideways 33 at the blow (limit 40), 31 in the hold. Do not aim for a level shaft at full reach: this grip cannot lie in line with the forearm; 15 to 20 degrees down is right. Leaves and stick with the head turned 45 degrees. A longer step may bring the loincloth fault at the raised thigh back.

## 4. Limits for the new version
1. Shaft within 15 degrees of the target in the cock (about .47 to .73 s) and within 22 at the hit; sideways part at most 12 from the cock to the end of the pull-back.
2. From .76 s to full reach the tip moves forward only, at 6.5 m/s or more at its peak, with at least 85 % of its speed towards the victim (now 70 %, draft about 83 %). Full reach within one frame of `impact`.
3. Tip at 1.65 m or more forward, .9 to 1.2 m high, no more than .15 m beside the middle line.
4. Right foot down one to three frames before the arm shoots; ankles .62 m apart or more; pelvis furthest forward within two frames of full reach (now two or three early, and five before the hit); head not rising before the hit.
5. Tip never under 3 cm above the floor; left wrist sideways 25 at most, 40 at the blow; right hand never closer than 10 cm to the shaft.

## 5. Not checked
- The draft is not final: no new footprints (the longer lunge is untested), loincloth not re-solved, no head turn test, no gates, not seen in the game or against a victim. Peak tip speed in it is 6.9 m/s.
- The game's hit time is from the brief and `actors.yml`; I did not read the code. Mixamo throws and stabs only by name; other MM9 and LoMM rigs only through the index and notes.
- The native sprite also sweeps the spear across his front before a low two-handed stab, so this departs from it, as the user's wish allows.
