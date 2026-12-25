# Elf warrior (mm7_m218), Attack: the animator's view

Axes as in the brief (x his left, y to the victim, z up). My spear numbers come from `work/clips.npz` (left grip + 1.005 m along the shaft).
**The tip column of `trace.py` reads about 14 cm too far out** (it shows the tip 7 cm under the floor at f37; it is 7 cm above, and the film agrees). Its angles are right.

## 1. Verdict: the user is right. It is a sideways swing at the end of a lunge that is already over, not a stab
- **The point aims past the victim.** f11-f19: 77-82 deg off, the blade out at his right side (x -.6). Best aim is 21 deg, for one frame (f24); f25 26, f26 34. The user's frame (f22) is 40 deg off.
- **The spear is turned, not pushed.** f20 to f23: tip .47 m forward and .46 m sideways, shaft turning up to 559 deg/s, while the left hand on the butt half goes **.11 m back**. It is a lever round the right hand.
- **Body and spear are out of step.** The foot lands at f18, head and hips are lowest at f18-f20 (head z 1.28). The spear only starts then, and during the blow the body already rises and backs off (lean 29 to 21 deg, hips y .14 to .12). No weight is behind the point.
- **No coil.** Shoulder line only +8 to -12 deg over the whole clip. The high knee (ankle .51 m, f12) takes that place and reads from the front as a march step or a kick.
- **Arms cross in front of the chest.** At f22-f26 both hands are on his left side (right x +.14 to +.21, left +.36), the right forearm 51-69 deg off forward: a bar across the chest in the victim's view, with the blade in front of the belly. f17-f22 is one flat X of shaft and forearm.
- **No hold.** The tip is furthest out at f23 and .19 m back by f26. The shaft then droops across the shin (f28-f33).
- From the side f22-f25 looks like a decent thrust, because the sideways error is hidden there. That is how it passed. Front and quarter show the fault.
- **Why the tools let it pass:** `tune_attack.py` asks for a straight and fast *tip path* only, with no term for shaft direction; a diagonal sweep satisfies it. `gate.py` tests tip speed in any direction.
- **Keep:** gaze (head within 11 deg of the victim, 6-9 down), planted left foot, right foot stepping, left hand at the butt and right hand towards the blade, start and end pose, closed grips, and the blow on the hit: the game stretches the clip so that `impact` (.767 = f23) plays exactly when the hit applies (.875 s, `WorldFxSystem.cpp`).
- Sprite: `ad` and `ae` do show the shaft across the body, but `af` (the blow) is a two-handed low stab from the left hip over the leading right leg. The new version is nearer to `af` than the present one.

## 2. Key pose plan, 30 fps. One idea: aim, load, drive along one line
G = left grip, s = right hand ahead of it on the shaft, "off" = shaft against straight ahead. Contact at **f26 (.867 s), impact .867**, so the wind-up plays at its true speed.

| Frame | Pose | Spear | Hands, trunk | Hips, feet |
|---|---|---|---|---|
| 0 | stand | as now | as now | as now |
| 4-5 | swing under | upright on his **left**, point down, tip x over .30 and z over .06 | G (.40, .05, 1.10); right hand starts across | hips y -.05, weight to the left foot |
| 9 | comes up | 20 deg below level, off 22 | right hand closes f8-f10, s .44 | hips y -.08, knees softening |
| 13 | **aim** (the warning) | point at the victim's chest, off 13, rising 5; never leaves him again | elbows either side of the shaft, face free above it | hips z .88 |
| 16-19 | **load**, moving hold | drawn back along its own line; G (.26,-.32,1.02), tip (.05,.66,1.12) | chest turned 40 deg to his left, left elbow behind the ribs | hips y -.12, z .86; right heel leaves f18 |
| 19-23 | step | still aimed, trails the hips | chest still 35 deg turned at f22 | right foot low (ankle to .25), .45-.50 m ahead, **lands f23**; hips to y +.12 |
| 23-26 | **drive** | G y: f22 -.24, f23 -.08, f24 .18, f25 .42, f26 .52 | hips, chest, left hand, in that order | left leg pushes straight |
| **26** | **contact** | G (.17,.52,1.03), tip (0, 1.50, 1.15), off 12, rising 7 | s .27; right hand x .12 and arm nearly straight; chest still 20-25 deg to his left | hips y .24, z .80, lean 20; knee over ankle; one line from left heel to crown; head z 1.35, eyes on the victim |
| 27-30 | hold | 2-3 cm further, then still | small settling of chest and head | planted |
| 31-34 | pull out | .35 m back **on the same line**, off under 15 | elbow leads back | hips back first, right foot lifts f32 |
| 35-46 | recover | point sinks and passes beside the **left** calf | right hand lets go f36-f38 | foot home f39; stand at f46 |

- Front view: the point comes up, stops on the player, draws back, then grows straight at him from under the chin. The 12 deg off and 7 deg rise are deliberate: at 0 the shaft shrinks to a dot. Side view: coil, long line, stop.
- Length 46 frames (1.53 s) instead of 42: at 1.40 s the return to the hip has to whip. If 1.40 must stay, cut the hold to 2 frames.
- Reach checked with his arm lengths (.50 m): right arm .46-.48 at contact with the chest 15-25 deg turned and s .27; with a square chest or s .32 it does **not** reach.

## 3. How to get there
- **Donor for legs, hips, trunk and timing: `humanoid_set/2Hand Spear/RPG-Character@2Hand-Spear-Attack9.FBX`, mirrored.** I measured all eleven `2Hand-Spear-Attack` clips and the seven `Spear-Attack-R` clips, and drew them as stick figures. Mirrored, its left hand is on the butt, right hand ahead and right foot leads, as we need. Shaft 4-10 deg off from f7 to the end of the hold, hips drive .74 m, foot lands f17, hand arrives f18, holds to f28.
- To correct in it: hands at shoulder height (1.25-1.4), lower to 1.03; stance side-on by 65 deg, take 40 at the load and 20 at contact; rear hand jumps .62 m in one frame (f15-f16), so take the hand spacing from section 2, not from the clip.
- Others: Attack2 (18-24 deg off after the hit, hands slide together) is second choice. Attack1 and Attack7 end 29-43 deg off: the fault we have now. Attack3, 8 and 10 come from overhead. The R clips are one-handed.
- The present donor `mm9/YANMIR/HAttack1*` is a giant's two-handed chop; its early fold is the timing fault. Drop it; spear keys alone will not cure this.
- `work/donor_clips.json`: role `attack` to the new clip (`clips.py` reads `work/ext_<name>.npz`; I found no FBX sampler in `scripts/`, a short Blender one is needed). `legs.py` line 69: length, warp (donor f7 at .53 s, f17 at .77, f18-19 at .87, f28 at 1.0), foot plan f19 / f23-f31 / f39.
- `solve.py`: new `ATT` keys (its G is relative to the chest and its forward is -y), and replace `attack_keys.json`, which overrides them. `on` .25-.33, `off` 1.20-1.30. `tune_attack.py`: add shaft direction f13-f34, left-hand travel along the shaft and right hand x; its time windows (.62-.84) and small search range belong to the old path.
- `actors.yml`: `impact: .867` in all three rows, melee and ranged entries.
- Risks: right wrist (try both `sign` values, elbow below the shaft); butt and left forearm against ribs and stick on his back at the load; blade against the left calf at f4-f6 and f38-f42; loincloth over the right thigh, though a lower knee makes that easier than now.

## 4. Limits for the new version
1. Shaft at most 15 deg off straight ahead from f13 to f34, 8-15 at contact; tip within .10 m of the middle line at contact.
2. Load to contact: left grip at least .75 m forward along the shaft, tip sideways at most .10 m, shaft turning at most 60 deg/s.
3. Foot lands 2-4 frames before contact; hips move forward until contact and do not rise before f30; tip stays within .03 m for at least 3 frames after contact.
4. At contact right hand x at most .15, right forearm at most 40 deg off forward, face not covered by shaft or arm from the front at any frame after f9.
5. Chest turned at least 35 deg at the load; right ankle never above .28 m; tip never below z .05. Accept on front, quarter **and** side film of f13-f34.

## 5. Not checked
No new clip was built: poses are checked for arm reach only, not for wrists, body contact or cloth. Donors were seen as stick figures, not on his body. I did not run the game or see the clip from the player's eye height, and did not measure Mixamo, Meshy or MM9 clips.
