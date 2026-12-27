# Mercenary (mm8_m656), all movement: report of the animator
Axes as in the brief (x = his left, y = to the victim, z = up). "Yaw +" = right side forward. Frames at 30 fps.
## 1. Verdict
**Why the whole of him looks wrong.** Legs, trunk and sword arm do not belong to one body.
- **Hips on rails.** In the walk the pelvis moves 0 cm sideways and turns 0.3 degrees; only 5 cm up and down is left. The feet are 28 cm apart (10 cm in the stand), so nothing carries the weight over the standing leg. The donor's own note says "the hips do not sway at all: add 0.03 to 0.04 m"; that was not done. `gait_gate.py` passes it because it only has upper limits (pelvis 0.0 %, limit 4).
- **The sword arm is one frozen pose** in stand, walk, run and sprint. Fore-and-aft travel of the hand against the shoulder: walk 7 cm (left hand 53, donor 37), run 12 cm (left 41, donor 75). `right_arm()` replaces the donor's arm. The blade stands like a candle.
- **The trunk does not drive.** Walk: leans 0 to 3 degrees backwards. Run 3 to 9 forwards (donor 14). In the attack it turns after the blow.
- **The blade lies across him** in attack and fidget, and every clip returns to feet together, square to the front.

| Clip (worst first) | Word | Main reason |
|---|---|---|
| Attack | **replace** | blade 77 degrees off the victim at the blow; body weight 0.37 s late |
| Walking | **adjust, much** | hips on rails, frozen sword arm, leans back |
| Fidget | **replace the sword arm** | frames 21 to 43: blade level to his left, 85 to 107 degrees off, like turning a crank; feet never move, hips only rock 5 cm forward and back. The sprite holds it upright before his face |
| Running, Sprint | **adjust** | upright trunk, sword as on a tray, left arm reaches out sideways (front view, run frame 11, sprint frame 9) |
| Standing | **adjust** | in 3 s: hips 1 cm, trunk 2 degrees; ankles 10 cm apart, a toy soldier |
| Hit | **adjust** | head first goes forward (frames 1 to 3), rests at frames 9 to 14, then the sword snaps back at 9.4 m/s, almost as fast as his blow (10.6) |
| Death | **keep** | knees, head back, face down: clear, follows the sprite. Still from 1.40 s, fine |

**Attack in detail.** Frame 19 (.63 s, hit): blade 77 degrees off, tip only 0.85 m ahead although the hand is at 0.68. From the front one sees an arm held out and a bar across the belly: the user's picture. In no frame is the blade closer than 48 degrees to the victim, and that is frame 41, in the recovery. The tip is fastest at frame 16 (10.6 m/s), above his head; at the hit it is 6.3 m/s, only 1.1 of it forwards.
- Weight late: at the hit the hips are 5 cm forward and the chest turned 16 degrees. They peak at frame 30 (24 cm, 74 degrees), when the sword has stopped. That is why it feels like an arm, then a stumble.
- Wind-up: the hand is up in 7 frames; the blade then lies level over the helmet to his left (frames 7 to 14) and hides the threat. Step only 17 cm, on a 13 cm wide base. Frames 26 to 36 (.33 s) are dead: tip about 3 m/s, low. Then the blade rises across his own body (36 to 43).
- **Cause:** `clips.py` takes the blade from the donor's hand joint and our fixed grip (`R[:, SWD] = R[:, HR] @ K_SW`), not from the donor's weapon socket. Read from the socket, the bandit's own sword is about 25 degrees off at .53 s. (I had to take the axis as -Y, the only sign that fits the note's stand; the note says +Y.)
**Good, keep:** height and clarity of the raised arm, the free arm as a counterweight, head on the victim, planted feet and stride lengths, calm head, skirt and scabbard, the whole death.
## 2. What it should be: attack, 48 frames (1.60 s), hit at frame 17 (.57 s)
A chop from over the right shoulder, down through the victim's neck and chest, with a real step. Hand = middle of the grip.

| Frame | Phase | Hand x y z | Blade | Hips, trunk, feet, free arm |
|---|---|---|---|---|
| 0 | stand | -.27 .33 1.08 | upright | |
| 4 | gather | -.36 .15 1.35 | up, 15 back | weight on right leg, hips x -.03, z -.02; chest yaw -20 |
| 9 | top, held to 12 | -.34 -.10 1.62, drifts 3 cm | back over the right shoulder, 40 up, never to his left | hips y -.05, yaw -15; chest -40, lean -8; left hand points at the victim, chest high; left foot lifts and travels |
| 14 | hips first | -.32 .15 1.66 | still behind | hips yaw 0, chest still -15; elbow leads |
| 15 | step lands | -.27 .32 1.60 | upright | left foot y +.30, x +.12, heel first |
| **17** | **hit** | **-.10 .68 1.28** | **ahead, 35 up, at most 20 sideways** | hips y +.13, yaw +12; chest +15 to +25, lean 12; forearm 20 down; left arm swings back |
| 19 | through | .00 .66 1.02 | ahead, 10 up, at most 30 left | chest +30, lean 18 |
| 22 | low end | .08 .52 .82 | 12 down, 45 left, clear of the knee | hips y +.18, z .80 (lowest); chest +35, lean 22 |
| 22-26 | settle | 2 to 3 cm on | tip lags, then stops | knees give 1 cm more, right heel up |
| 27-36 | recover | -.28 .30 .92 | ahead, 25 up, passes his right side, not the belly | pushes off left; foot back in frames 29 to 36 |
| 37-48 | stand | to frame 0 | rises to upright | hips arrive first, sword last |

Head: eyes on the victim until frame 19, chin down with the blow. **Walk:** hips 2.5 to 3 cm towards the standing leg, yaw +-5, hip drop 3; feet 20 cm apart instead of 28; trunk 4 to 5 forward, chest against the hips. Sword hand 18 to 22 cm fore and aft with an elbow that gives, blade nods +-10, two frames behind the hand.
**Run, Sprint:** trunk 12 and 16 forward, hips yaw 20, sword hand 25 to 30 cm, left arm closer. **Stand:** weight on the right leg, left foot 10 cm ahead, ankles 18 cm apart, hips over one side; one slow shift of 2 cm.
**Fidget:** raise the blade upright before the face as on the sprite, look along it, let the hips shift and the left hand move. **Hit:** back from frame 1, no rest, sword back up over 10 frames.
## 3. How to get there
- **Attack body: `lomm/DWARF WAttack1`** instead of `b_w1`. Measured: chest yaw -44 at the top, +42 at .53 s; lean -13 to +26; blade 10 degrees sideways at .53, 26 off at .60; blade to forearm 65 to 94 degrees, inside our wrist range (54 to 96). Feet stay planted, so our step goes on top. Second choice: `lomm/SKELETONWARRIOR Wattack1` (22 off at .40 s, tip 1.61 m ahead).
- `work/donors.txt`: `d_w1 rigs/lomm/DWARF.glb WAttack1`. In `clips.py`, `Attack`: warp about (0,0) (.30,.33) (.40,.38) (.57,.53) (.73,.66) (1.60,1.50); replace `sword_dir` by blade keys from the table and pass them to `wield()`, which finds the forearm roll itself; drop `swing_arm` and `rot_ex` (they were patches for the lying blade); left foot `L1_`: step -.165 -> -.30, on the ground from frame 15.
- **Limit to respect:** the wrist lets the blade come no closer than 54 degrees to the forearm. With a straight, level arm it can never point ahead. So: elbow a little bent, forearm 20 down, blade 35 up at the hit.
- **Walk, run:** in `gait()` keep the legs; add sideways hips and hip yaw before `plant`; in `calm.py` `side` only scales what is there, and there is nothing. Raise `bob`, pass a `lean`, `out` .44 -> .28. `lomm/ORC Walk` (hips 7 cm, yaw 13) shows the relation, but is too heavy to take over. **Fidget:** same clip, own blade and hand keys through `wield()`.
- **Risks:** right plate against helmet and horn at frames 9 to 14; blade against left knee and scabbard at 19 to 26; skirt with the 30 cm step; wrist gate (27 sideways); more head sway: the user disliked bobbing on 2026-12-23, so stay under half of the gate's limits. `impact` .63 -> .57 in three rows; the regression case knows the clip length.
## 4. Limits for the new version
1. At the hit: blade at most 40 degrees off the victim, at most 20 sideways, tip at least 1.20 m ahead (today 77, 76, 0.85).
2. Tip speed peaks within 2 frames of the hit; there at least 10 m/s, 5 of it forwards or down (today 3 frames early, 6.3).
3. Chest and hips do at least 70 % of their turn and forward travel by hit + 2 frames (today about 20 %); no stretch over 5 frames with the tip under 3 m/s between hit and recovery.
4. Walk: hips 2 to 4 cm sideways and 8 to 12 degrees yaw in all; sword hand 15 to 25 cm fore and aft; mean lean +3 to +6; `gait_gate.py` still ok with head side under 3 %.
5. From the front the blade never lies level across the trunk (within 20 degrees of level and over 60 off ahead) in attack frames 5 to 19 or in the fidget.
## 5. Not checked
- No new pose was built or rendered: the hand positions are designed from today's reach and the donors' numbers; the gates must judge them. No game run.
- `mercenary_fidget.png` shows the walk; I judged the real fidget. Every sheet used was checked: my own films of fidget, run, hit, stand, sprint and death show the clip name in the viewer, and run, hit and fidget agree with `trace.py`. They are in `/tmp/claude-1000/s/396160499640/scratchpad/merc_animator/`.
- Donors seen on their small sheets and measured, not tried on his body; the dwarf's short arms may need the hand path scaled. Mixamo and the RPG set not looked at.
