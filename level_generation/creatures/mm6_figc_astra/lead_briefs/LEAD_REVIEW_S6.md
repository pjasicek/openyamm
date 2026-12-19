# Stage 6: captured motion for Attack, Death and Hit, and a plate that belongs to the arm

The user played the installed model and rejects two things: the shoulder plate "floats, isn't synced" (`review/shoulder_fault/user_plate_after_blow.png`), and the attack and the death "have no energy".
Both are right. Everything else stays: mesh of body and mail, paint, UVs, gear, faces, clip names, durations, impact 0.85 s, the 58 names, bindings.

## A. Motion from MM9, not from typed poses

Attack, Death and Hit are typed keys in `scripts/motion.py` (`action`, `arms`, `fall`). My brief named only Mixamo and the humanoid set; that was my mistake. The donor is the **MM9 clan soldier**, who carries a
one-handed weapon and a tall shield exactly like this man: `assets_source/worlds/mm9/models/mm9_clansoldier.glb` (read only; joints `Bip01 *`, `Ybasesword`, `Ybaseshield`).
Strips: `review/motion_fault/attack_donors.png` (row clansoldier), `death_donors_2.png` (rows d2_clansoldier and h_clansoldier). The guard project (`../mm6_gua_astra/NOTES.md`) has the MM9 retarget at 60 Hz.

| Measured with `review/motion_fault/mm9swing.py` (run from the repository root) | ours | clan soldier |
|---|---|---|
| peak speed of the weapon hand | 6.6 m/s | 14.0 m/s |
| shoulders turn | 39° | 66° |
| feet | nailed down | nearly still, the trunk does the work |

1. **Attack from `AttackMelee`** (0.8 s, blow at 0.32 s). Take trunk, neck, clavicles, both arms, pelvis and legs, not only the arm. Time: gather and wind up from Standing, a short hang at the top, then the **blow
   itself at the donor's own speed or faster** so that it lands at 0.85 s; follow-through at the donor's speed, weight still forward, then a calm recovery to Standing at 1.5 s. Never spread the blow to fill time.
   Our axe is heavier than his sword: put 80–120 mm of weight onto the front leg with a bending knee; `mm9_skelwar` `AttackMelee` shows such a shift. Feet do not slide.
   Targets: hand ≥ 12 m/s in the same measure, shoulders ≥ 60°, trunk bend ≥ 80 % of the donor's, the cutting edge leads, the shield stays beside him as the donor's does.
2. **Death from `Death2`** (1.2 s): he doubles over, is thrown back with both arms flung wide, drops and bounces once. Play it at 0.8–1.0 of its speed, then he lies still until 3.633 s, with at most a small settle.
   `Dead` is its last pose. Axe and shield leave the hands at the fling, fly with the hands' speed, fall and come to rest on the floor, not through him. Corpse on the floor, no plank, no view into clothes.
3. **Hit from `Hit`** in 0.5 s: the shield arm is knocked up and back and the trunk with it. Scale it if 0.5 s looks frantic.
4. Wrists: `scripts/lead_wrist_gate.py` ≤ 25° sideways, 30° for up to 0.1 s around the blow. Start and end of Attack and Hit equal Standing frame 0. Low-pass jitter, not energy.
5. Say in the report where **every** clip's motion comes from (donor and clip, or typed).

## B. The shoulder plate

`python3 review/shoulder_fault/plate_sync.py` (run in this folder), installed model: in Attack the right plate is most tilted at 0.83 s, the arm at 0.67 s, and the plate keeps its tilt while the arm goes down.
Its outer rim is 79 mm (right) and 90 mm (left) away from the arm even in Standing, 104 and 112 mm at worst. The arm hangs under a roof.

1. **Same frame:** the plate's turn is a function of the upper arm's pose against the chest at that moment, nothing else. Remove the `follow`, `landing` and time-window terms in `scripts/steel.py`. Lag 0.00 ± 0.02 s, follow ≥ 0.97
   wherever the arm moves more than 10°. Enough share of the arm's angle that the rim stays over the arm, up and down again.
2. **It sits on the arm:** the mail shoulder and a padding layer fill the space below; the outer rim comes down and wraps round the arm, front and back corners too. Shape within 10 % of the 4c size, still wide, sloping and rigid (`plate.py`, bend ≤ 1 mm).
   Middle third of the outer rim ≤ 35 mm from the sleeve in Standing and ≤ 45 mm in every pose of every clip; the whole rim never more than 15 mm further than in Standing. Add these two to `plate_sync.py`.
3. **No open hollow:** from eye height, front and three-quarter, both sides, the visible lining is at most a third of what it is now. Measure pixels before and after, for Standing and for Attack 0.85–1.10 s.
4. Arm and body stay joined: the silhouettes of stage 5 again with the new clips.

## Proof

- Pictures: the user's camera (close, eye height, slightly from his right, 0.90–1.05 s), old beside new; strips of Attack, Death and Hit with 12 frames, front and side, **donor / old / new** in rows; shoulder crops at 12 moments.
- All gates of stages 4 and 5 on the new clips (props against body and each other, floor, stretch, topology, reimport, gait, LOD chain with ladder 0.25/0.20, viewer). Where a gate fights the energy of the motion, the motion wins: say which.
- Export to `export/mm6_figc_astra.glb`. **No Meshy, no install, nothing written outside this folder.** Report `review/STAGE6_REPORT.md`, then stop.
