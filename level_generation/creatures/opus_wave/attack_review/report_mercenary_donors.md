# Mercenary (mm8_m656), donors: attack first, then walk and run

## 1. Verdict
The donor is right; the blade was lost on the way. **The attack is a good overhead chop with the sword turned about 71 degrees in the fist.** The user's picture (arm ahead, blade across the body) is that error.
- Cause: `motion.py load()` copies the hand by its difference from the bind pose and lines up only the forearm's direction, not its roll. BANDIT's bind pose is his stand, with the fist rolled differently from ours. `clips.py once()` then sets `R[:, SWD] = R[:, HR] @ K_SW`, and `sword_dir()` calls that "the donor's own blade". Error, constant in every frame: BANDIT 71 degrees, SOLDIER 27 (Hit, Fidget, Death).
- True donor blade = +Y of `Bip01 R Hand` (thumb side; checked on seven Legends rigs). BANDIT's `RHand1` socket is the only one of the seven mounted the other way round, so "+Y" in `BANDIT.yml` is wrong for him: his blade is -Y of the socket.
- Installed, frames 15-20 (.50-.67 s): blade 75-81 degrees to his left, never nearer than 48 degrees to straight ahead in the whole clip; tip at most .85 m ahead; the **flat** leads (68-81 degrees off the edge); top tip speed 9.9 m/s.
- Same donor clip, true blade: straight ahead (4 degrees) at source .57 s, tip 1.17 m ahead, edge leading (6 degrees at top speed), 16.9 m/s.
- Smaller losses: the downswing is stretched (donor .40 to .55 s became .50 to .68 s); at .97 s `turn(B_Spine .16)` on top of the donor's bend leaves him hunched, head .44 m forward. The wrist limits and the planted feet are not the problem.
- Keep: wind-up, trunk, thrown-out left arm, planted right foot, left step, length 1.8 s, all gates.
- Walk and run: legs are fine, the upper body is frozen. Walk: hips turn 0 degrees and shift 0 cm sideways (SOLDIER has neither), sword hand moves 4 cm against the shoulder (donor 27), free hand 48 cm. Run: sword hand 9 cm (donor 65), chest and hips turn together as one block (correlation .99).

## 2. What it should be (measured on my prototype, see 3)
| Time | Blade | Hand, body |
|---|---|---|
| 0-.32 | from the carry up and back over the right shoulder | hand to 1.6 m, chest turns 50 degrees to his right, head stays on the victim |
| .32-.40 | behind the head, tip slightly down | weight back, left foot lifts |
| .47-.53 | upright over the hand, moving forwards at 15-18 m/s | left foot lands .27 m ahead, hips follow .15 m |
| **.57-.63 hit** | 12 degrees right to 8 left of straight ahead, 59 falling to 29 degrees above level; tip 1.04 to 1.34 m ahead, height 1.96 to 1.45 m | hand 1.27 to 1.06 m high, .65 m ahead; trunk starts to bend |
| .67-.80 | runs out low to his left, level | knees give, left arm swings back |
| 1.15-1.8 | back to the carry | foot and hips back |

## 3. How to get there
I ran the project's own `clips.py` and `gates.py` in a scratch copy with these changes; nothing in the project was touched. Gates passed, with one LOOK: 40 degrees per frame at f14 (installed 34).
1. `clips.py`: read the blade from the donor: `d = np.load(work/donors/<src>.npz)`, column 1 of `R` of `Bip01 R Hand`, interpolated at the source times `s`. Use it in `sword_dir()` instead of `R[:, SWD][:, :, 1]`. **This alone repairs the cut** (blow then at .67-.73 s). It also affects Hit, Fidget and Death: rerun and look at them.
2. Attack warp `[(0,0),(.32,.20),(.40,.33),(.60,.55),(.80,.72),(1.15,1.04),(1.80,1.70)]`. `impact` can stay .63; .60 fits as well.
3. `swing_arm` .45 and .16, both centred at .74; drop the `rot_ex` line; spine turn .16 to .06 (from .45 s); root -.085 to -.15 (`ss(.32,.56)`); left footprint -.165 to -.27, contact from frame 16.
4. To lower the 40 degrees: start the downswing one frame earlier (`(.37,.33)`), but keep `(.32,.20)`; with `(.28,.20)` the jump moves to frame 3.

Best three attacks (raw clips on this rig, true blade, his wrist limits; about 80 clips measured):
| | Tip ahead, side angle at reach | Edge off at top speed | Top speed | Remarks |
|---|---|---|---|---|
| 1. BANDIT Wattack1 (Legends) | 1.17 m, 4 | 6 | 16.9 | closest to the sprite's first half; pipeline already fits |
| 2. LIZARDWARRIOR WAttack1 (Legends) | 1.21 m, 14 | 22 | 15.9 (at the start; blow 14.8) | compact chop, feet planted, tip in front for 9 frames; .7 s, needs stretching and hip shift |
| 3. Mixamo Standing Melee Attack Downward | 1.52 m, 6 | 12 | 22.6 | most weight and reach; 2.3 s, starts in a wide crouch, bends deep (skirt), blow must move from .90 to .60 s |

Not advised: DWARFKING WAttack1 (good chop, but feet slide .4-.5 m); ORC WAttack1 (blade ahead for one frame only); MM9 GUARD Hattack1 (side cut, tip low); SOLDIER wattack1 (hips move 2 cm); 1Hand Sword R1-R7 (chest turns 148-258 degrees, blade ahead for 0-6 frames); Armed-Shield (shield blows); Mixamo Sword And Shield Slash (near kneeling), Stable Sword slashes (side cuts).

Gaits: keep the SOLDIER legs (gait gate passed) and repair `gait()`: hips turn 10-15 degrees against the chest, 2-3 cm sideways over the standing foot, sword hand 10-15 cm fore and aft with the blade still upright (`bob`, `share`). If that is not enough:
- Walk: humanoid set `ArmedWalk` (hips 25 against chest 18 degrees, sword hand 30 cm), second BANDIT walk (hips 9 cm sideways).
- Run: Mixamo Standard Run (hips 37, chest 54 degrees, clear forward lean; the user's usual choice), second MM9 GUARD run. New legs mean new strides, footprints and head limits.

Risks: Mixamo files here have a bind pose with knees bent 41 degrees; `load()` turns that into a crouch, so legs must be mapped from a straight T-pose. The cut passes close to the helmet's right horn at .47 s: film it. The blade's run-out to the left turns the flat forward again (.67-.73 s, up to 44 degrees); acceptable after the hit.

## 4. Limits for a new version
1. From .57 to .63 s: blade within 15 degrees of straight ahead sideways; tip at least 1.2 m ahead and within .15 m of the middle by .60-.63 s.
2. Edge within 20 degrees of the tip's path from .43 to .63 s (installed 68-81).
3. Tip at least 14 m/s before the hit and still 9 m/s at .60 s; no joint above 40 degrees per frame.
4. Blade in the clip within 35 degrees of the donor's hand +Y between .30 and .60 s (prototype at most 32, from the wrist limits and the raised arm); this catches the fault for every donor.
5. Walk: hips turn at least 10 degrees against the chest, sword hand at least 10 cm; head limits as now.

## 5. Not checked
No textured or in-game pictures of the prototype (plain shaded sheets only); Hit, Fidget and Death with the corrected blade; the left hand's roll from BANDIT; candidates 2 and 3 and all gait changes only as raw clips, not through the gates; `mercenary_fidget.png` shows the walk and was not used.
Scratch: `/tmp/claude-1000/s/396160499640/scratchpad/mercenary_donors/` (`proto3/scripts/clips.py` = the changed script; `p4.png` = installed above, prototype below, made before the last change of the warp; `meas.txt`, `mix.txt` = all candidates).
