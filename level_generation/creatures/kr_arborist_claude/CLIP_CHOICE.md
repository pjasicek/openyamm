# C-07 Arborist: clip choice (humanoid playbook gate G1), started ahead in wave 0

Status 2026-12-05: shortlist from `anim_library/index.json` (`claude_shared/anim_library/build_anim_index.py find`).
**Not yet gated:** G1 passes only after the previews below are rendered on the set's mannequin with a pole-saw
stand-in and read right from the front, side and three-quarter (`mm6_natm_claude/scripts/rpg_preview.py`,
`spear_probe.py` adapted to the saw head). Choose by the weapon's geometry (lanes/C.md 6.6: Hesper's two-handed slam
took three agents).

## The body and its weapon (b01, `source/concept_crop.png`)

A tall thin biped (row 64 x 320; C x 1.08): egg-shaped head shell with one cyan eye, hunched shoulders, long
digitigrade legs. Its right hand holds a long pole upright at chest height; the pole ends in a hinged arm with a
circular saw blade high over its head. Its left hand hangs with a sickle hook. Attack 1: the saw (melee). Attack 2:
a thrown saw disc (`KRSawDisc`, `attack2: [Phys, curve, KRSawDisc, 25-35]`, bends round cover): a release event and a
hand socket. The saw head is an attachment on the pole (C_WORKLIST C-07). True aim: `true_aim` 90 degrees a second.

## Shortlist (all humanoid set, 30 fps)

| Role | First choice | Why | Alternative |
| --- | --- | --- | --- |
| standing | `2Hand Staff/Staff-Idle` (2.0 s) | the staff set holds a long pole upright in one hand, as the painting | `Staff-Idle-Alert1` |
| walking | `2Hand Staff/Staff-Walk-Slow-WithStaff` (1.6 s, root motion) | walks with the pole like a staff; a tall slow gait (speed 230) | `Staff-Walk-WithStaff` (0.8 s) |
| attack_melee | `2Hand Axe/2Hand-Axe-Attack1` or `-Attack3` (1.67 s, in place) | an overhead chop brings the far end of a long haft (the saw) down on the target: the pole saw is a long axe | `2Hand Staff/Staff-Attack1`, `-Attack6` (1.2 s) if the axe grip (two hands near the end) cannot hold the one-handed pole |
| attack_ranged (the disc throw) | `2Hand Staff/Staff-Cast-L-Attack3` (1.0 s, left-hand cast while the right keeps the staff) | the disc leaves the LEFT hand, the pole stays in the right: release socket on the left palm | Mixamo `Throw` (2.2 s, unarmed: drops the pole, so the staff set first) |
| hit | `2Hand Staff/Staff-GetHit-F1` (0.5 s) | same grip as idle | `Staff-Block-GetHit1` |
| dying | `2Hand Staff/Staff-Death1` (1.67 s, drift) | the staff set's own fall; aim at 1.3 s with `death_rate` | `2Hand-Axe-Death1` (1.6 s) |
| fidget | `2Hand Staff/Staff-Stunned` (2.0 s) checked, or the idle | | |

Open questions for the previews: whether the axe chop's two-hand grip works with a pole held one-handed (else the
staff strikes); the hook in the left hand during the left-hand throw (the hook is an attachment that may hide for the
throw, or the disc leaves from the hook's hand); the pole's length against a 320 body under the Rind's ceilings
(lane D's rooms are built to `BODIES.md`).

## G1 result (2026-12-05, stint 2): passed, with the route for each role

Previews: `scripts/pole_preview.py` on the set's own mannequin (2.4 m) with a pole-saw stand-in on the set's
right-hand grip (`scripts/grip_from_source.py` from StaffIdle frame 1: finger circles 3.4 to 4.2 cm, centre span
12.3 cm, written to `work/grip_source.json`). The stand-in follows b01: the top 0.5 H above the hand with a hinged arm
and a saw disc (radius 0.08 H) forward of it, a hook 0.4 H below the hand. A target marker at the party's chest at
melee reach (2.0 m ahead, 1.2 m up at the Arborist's size). Sheets `work/g1/{staff,axe}_{front,left,three_quarter}.png`,
per-frame saw numbers `work/g1/{staff,axe}/probe.json`. Engine fact used: a monster strikes from up to 307 units edge
to edge (`GameplayActorAiSystem.cpp` `ActorMeleeRange`), so with radius 64 the party stands 100 to about 400 units
from the Arborist's centre when it swings.

| Role | Chosen | Numbers and why |
| --- | --- | --- |
| walking | `2Hand Staff` **StaffWalkSlowWithStaff** (1.3 s here, root motion) | the pole stays upright in the right hand at the chest, its top over the head: b01's carry. Pole pitch 65-87 degrees through the cycle, saw 2.7-3.0 m up on the mannequin |
| standing | **authored carry** on an upright idle (Mixamo Standard Idle), the walk's grip and pole direction (`mm6_natm_claude/scripts/author_carry.py`, wrist in the chest frame, pole fixed in the pelvis frame) | every set idle is a low guard with the pole down behind the back (StaffIdle: pitch 26-30, saw 1.9 m, the head at the shoulder): not b01 |
| attack_melee | `2Hand Axe` **2HandAxeAttack1** (overhead chop, 1.33 s) | the saw rises straight over the head (2.77 m at f17.5) and comes down in front: from the party's camera the strongest read. It passes chest height 2.6 m ahead on the mannequin at f19.5 (3.4 m, about 340 units at the Arborist's size: inside the 100-400 band) and lands at f20.1, resting on the ground to f26. Impact about 0.62 s (f19.5). Both hands on the haft through the chop (the set's two-handed axe grip): the left hand takes the pole for the blow, which b01 leaves free. The clip starts with the pole across the hips: blend from the upright carry into its wind-up (f9, pole raised back), and back |
| attack_melee, rejected | 2HandAxeAttack2 (horizontal sweep through the target at f17.5, 0.9 m off, 77 m/s: a blur, reads as a scythe, not a saw); StaffAttack1 and 4 (staff spins: the saw sweeps 0.9-1.3 m from the target, head height, spinning a pole saw reads wrong); StaffAttack6 (a low sweep from a crouch) | |
| attack_ranged (disc) | `2Hand Staff` **StaffCastLAttack3** (1.0 s) | the left arm thrusts forward (f6-15) while the right keeps the pole: release socket on the left palm at the thrust, about f10 (0.3 s); the disc leaves the free hand |
| hit | `2Hand Staff` **StaffGetHitF1** (0.5 s) | short, the pole rocks with the body (saw 1.8-2.1 m); keep the carry grip blended in if the pole swings too far |
| dying | `2Hand Staff` **StaffDeath1** (1.67 s, drift) | crouches and falls back; `death_rate` to about 1.3 s, halve the drift so the corpse lies near the actor |
| fidget | the standing carry | |

Next on the humanoid route: Smart Topology from `references_hd/00_three_quarter.png` (5 credits), Meshy auto-rig
joints (5), the source-frame rig and gates G2 to G7 (the `mm6_natm_claude` chain: `author_carry.py` for standing,
an authored blend into the chop, `grip_solve.py` around the real pole).
