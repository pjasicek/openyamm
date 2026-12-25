# Elf (mm7_m218), Attack: donors and how they get onto the rig (adviser elf_donors)

## 1. Verdict
The user is right: the clip is a sideways swing that ends near the front, not a stab.
- Frames 14 to 20 (.47 to .67 s) the shaft lies 79 to 71 degrees off straight ahead, across the body. It swings in during frames 20 to 24 and is still 26 degrees off at the blow (frame 23, .767 s), 21 at best (frame 24).
- The left hand moves BACK during the "thrust": grip .65 m forward at frame 20, .53 at 23, .48 at 24. The tip gains its way by turning only.
- **Root cause: the grip.** `grip.npz` holds the shaft with the blade on the little finger's side, right for the carried spear (point down and back). `solve.attack` keeps that grip in both hands (`sign` 1), so a level thrust forces the high elbow and crossed arms of the user's picture. Every real two-handed thrust I measured has both thumbs towards the blade. New keys on the old grip will not cure it.
- Keep: the step with the right foot, first frames up to the upright spear, gaze on the target, 1.40 s, return to the stand.
- Note: tip positions in `elf_attack_numbers.txt` are about .15 m too far out; they fit the old spear (tip 1.155 m from the grip), the installed one has 1.005. Real reach at the blow is 1.44 m, not 1.58. Angles and joints are right.

## 2. Candidates, measured (scaled to the elf's legs, 30 fps; tip 1.0 m from the rear hand; "off" = angle to straight ahead)
| Clip | off in the thrust | tip way, time | off at full reach, tip height | hips, feet | |
|---|---|---|---|---|---|
| **2Hand-Spear-Attack9** | 3 to 8 | 1.47 m, .23 to .70 s, 10 m/s | 5, level, 1.28 m | hips +.75 m from the draw-back, drop .21; front foot steps .58 m | **1st** |
| **2Hand-Spear-Attack3** | 13 to 27 | 1.86 m, .43 to .70 s, 18 m/s | 27 to 34 down, .7 to .8 m | front knee high (foot up .49 m), deep step | **2nd**, nearest to the sprite |
| **2Hand-Spear-Attack1** | 14 to 17 | 1.57 m, .30 to .53 s, 17 m/s | 11 up, .76 m | feet planted, hips drop .31 | **3rd**, very low |
| Attack2 / 7 | 8 to 16 / 12 to 30 | 1.53 / 1.28 m | 26 down / 29 up | | point leaves the line |
| Attack4, 5, 6, 8, 10, 11 | 24 to 134 at top speed | | | | swings and spins (6 is the best of them) |
| 1Hand Spear R1, R7 | 14, 9 | 2.0, 2.1 m, 22 m/s | 23, 14 | hips +.49 | real one-handed lunges, .3 s; spare idea |
| Staff Attack1 to 6 | 29 to 129 | | | | no thrust |
- MM9 / Legends rigs that carry a pole, measured on the weapon mesh: GUARD Hattack1 is 80 off at top speed, Hattack2 117; YANMIR HAttack1 (today's donor) 34, thrust way only .18 m; TITANGRAND 101 to 135; KROHN has a spear but no attack. **No stab there**, so the library's first choice drops out.
- Mixamo: Bayonet Stab (in `_discarded`) is a true two-handed stab, but 22 off, slower, 3.27 s. Thrust Slash, Torch Stab, Stabbing: one-handed or travelling. Not better.
- **Tried on the elf** (project's own retarget, `legs.py`, `solve.hold`, in memory only), mirrored so that the left hand is behind and the right hand and foot lead. Side and front pictures: `/tmp/claude-1000/s/396160499640/scratchpad/adv_elf_donors/trial_9.png`, `trial_3.png`, `trial_1.png` there. 9 reads as a stab at once; 3 ends almost on one knee, tip .43 m to his left; 1 goes down to the knee and the shaft cuts the belly (frames 22 to 27).
- Trial 9: off 7 to 8 from .47 to .90 s, reach 1.74 m (1.70 at .767 s), tip way 1.41 m, height .89 m, top speed 8.5 m/s at .67 s.

## 3. The motion (Attack9 mirrored, 1.40 s)
| Time | Spear | Hands | Body |
|---|---|---|---|
| 0 to .22 | from the stand to upright before the left side, point down | left as carried; right reaches from .12 | hips sink a little, turn left |
| .22 to .40 | point comes up to the front, 72 to 14 off | right holds, thumb to the blade; left opens and takes the shaft again, thumb to the blade (.26 to .37) | weight on the left leg |
| .40 to .60 | level, on the victim, drawn back | left at the ribs behind, right .46 m further down the shaft | hips back over the left foot; right foot lifts at .55 |
| .60 to .77 | straight ahead, no turning | both push; left ends before the chest | hips +.35 m, right foot lands at .73, .47 m on; left heel up; head up |
| .77 to .90 | full reach, short hold | | |
| .90 to 1.40 | back, point sinks, upright at 1.12, swings to the stand | left turns its grip back 1.05 to 1.17, right lets go by 1.27 | right foot back by 1.30 |

Script changes:
- `donor.py`: reads only `rigs/*.glb` with `Bip01` names. Add a reader for `humanoid_set/2Hand Spear.glb` (`B_*` joints, looks the other way, .01 scale in the bind) that writes `work/ext_thrust.npz` like `ext_run.npz`; working code: `proto.py` in my folder.
- `donor_clips.json`: `attack` = `ext/thrust*`; reference = the set's RelaxIdle, not the clip's first frame (that is a twisted guard and would bend the back).
- `legs.py`, last block: warp (new s : donor s) 0:.06, .40:.24, .62:.46, .775:.60, .90:.88, 1.12:1.08, 1.40:1.20; blends .26 and .34; right foot plan (0-16), (22-29 at -.115, -.58), (39-42), step height .07.
- `solve.attack`: rear hand path = the donor's left palm from the chest, moved .12 m forward and .12 m down; direction from own keys. Left hand twice through `hold` (sign 1, then sign -1 with `w` and `free`), right hand sign -1. While the left hand is open the spear needs its own path `attack|S`; `film.spear_frame` and `export.py` already take it (the death uses it). Drop `soften(.62)`: it takes away the lunge.
- `tune_attack.py`: score both grips, add "off under 10 degrees from .55 to .85 s" and "rear hand moves forward"; free the tip x towards 0; today it only wants the tip far out and on a line. `attack_keys.json`: new keys, old ones do not fit.
- `sticks.py`: draw the hand-to-hand line, else a stab and a swing look the same.
- After it: `cloth.py`, `gate.py` (hand test must allow the open left hand), `look.py`; new `work/frozen/clips.npz` (export reads that; do NOT rerun `freeze.py`), and the reduced build `scripts/reduce/final.sh`, not `export/`.

Risks, seen in the trial: right wrist 83 sideways while it takes the upright shaft (.23 s) and 53 in the draw-back; left 32; shaft through body or twigs at frames 5, 8 and 33, tip 6 cm in the floor at .17 to .20 s; hips sink too early (.73 at .23 s). All in the pick-up and return, none in the thrust: raise the left hand about .10 m there and let the tuner run.

## 4. Limits for the new version
1. Shaft at most 10 degrees off straight ahead (side and height) from .55 to .85 s; tip within .12 m of his middle line at the blow.
2. Tip way forward at least 1.2 m between .45 and .80 s, with the rear hand itself moving forward at least .8 m; top speed at least 8 m/s, at least 80 % of it forward.
3. Reach at least 1.65 m at `impact` (.767 s can stay), right foot down before it; left foot on its spot.
4. Both thumbs towards the blade from .40 to 1.05 s; the left hand off the shaft at most .12 s each time, the right one on it then.
5. Wrists sideways at most 25, 35 at the blow; no contact of shaft with body, arms or twigs; tip never below the floor.

## 5. Not checked
Trial is raw: no tuning, loincloth not simulated, no gates, not in the game. Empty-handed Legends fighters only through the notes in `CLIPS.md` (short dagger stabs). Mixamo: 18 clips chosen by name, joints read in Blender. Not tried on the elf: the one-handed R1 and R7, and Bayonet Stab. Whether the change of grip is noticed at game distance.
