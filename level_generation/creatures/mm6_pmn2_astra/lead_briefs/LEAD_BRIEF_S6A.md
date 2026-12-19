# Round 6a: new movement from captured clips (motion only, no export yet)

The user played the installed mage and says the walk and the attack are "ultra weak". They are right, and I should not have
accepted them: my gates measured contact, floor and timing, not force. Colour, geometry, UVs, weights, staff: accepted, frozen.

`python3 review/inputs/motion_strength.py <glb>...` (range x/y/z in cm, peak speed, shoulder-line twist):

| | old mage | yours | new guard |
|---|---|---|---|
| Walking: shoulder twist / free-hand swing fore-aft | 27° / 54 cm | 11° / 31 cm | 41° / 50 cm |
| Jog: shoulder twist / staff hand fore-aft | 21° / 32 cm | 12° / 4 cm | 58° / 57 cm |
| Attack: hip travel, chest fore-aft, staff-head peak | 16/10/8 cm, 19 cm, 10.3 m/s | chest fore-aft 0 cm, 5.1 m/s | chest 17 cm, hand 7.6 m/s, twist 84° |
| Attack, Cast: shoulder twist; feet | 3°; planted | 4°; planted | 84°; foot moves |

(The chest joints differ between rigs; read that row as orders of magnitude.) The gaits were composed from poses and sine-like keys,
so the pelvis and chest hardly work. Attack and Cast are one arm gesture on a statue, and nearly the same clip twice.

## Do this

Stop composing these clips. **Retarget real captured motion** for Walking, Jog, Running, Attack, Cast, Hit and Death from `/home/pjasicek/github/OpenYAMM/anim_library/` (read its
`README.md`; query with `level_generation/creatures/claude_shared/anim_library/build_anim_index.py find ...`; the `humanoid_set`
in-place GLBs are easiest). Transfer pelvis translation and rotation, whole spine, clavicles, neck, legs and feet, with foot
locking, and solve the arms on the staff afterwards. Do not damp the source to pass a contact gate: move the conflicting limb or
the cloth instead. Audition at least these, as rough retargets side by side, then choose:

- **Walking:** `Staff-Walk-WithStaff`, `Staff-Walk-Slow-WithStaff`, `Staff-Walk`, plus two good Mixamo walks with the staff arm solved.
  Wanted: a grown man walking with purpose. Pelvis sway, drop and turn, chest counter-turn, heel strike and toe-off, free arm
  swinging from the shoulder, staff planted or carried with the stride, head steady. Shoulder twist ≥ 25°, free hand ≥ 45 cm.
- **Jog, Running:** `Staff-Run-Forward` and Mixamo runs. Forward lean 6–12°, clear push-off, staff carried level or slanted in the
  hand and swinging with the arm, not frozen. Shoulder twist ≥ 25°, staff hand ≥ 25 cm.
- **Attack** (also his melee strike): `Staff-Attack1…6`. A real strike with body weight: coil, a step or clear weight shift onto
  the front foot, hips lead, then chest, arms, staff. Peak staff-head speed ≥ 10 m/s, chest fore-aft ≥ 20 cm, shoulder twist
  ≥ 45°. The staff head must end pointing at the enemy, as ranged bolts leave there too.
- **Cast:** clearly a **different** action: `Staff-Cast-L-Attack*`, `-AOE*`, `-Summon*`, `-Buff*`. Gather (knees bend, staff and open hand
  draw in or rise, body coils), then release with the whole body, free hand thrown out. Chest fore-aft ≥ 15 cm, twist ≥ 30°.
- **Hit:** `Staff-GetHit-F1/F2`: a sharp jolt in the first 0.12 s, a step or knee give, recovery.
- **Death, Dead (added by the user: the death is weak too):** now he tips over like a plank: shoulder twist 3° through the whole
  fall, against 15° on the old mage and 32° on the new guard. Retarget a captured death. Audition `Staff-Death1`,
  `Staff-Knockdown1`, Mixamo `Standing React Death Backward`, `Standing Death Backward 01`, `Falling Back Death`, `Two Handed Sword Death`,
  `Sword And Shield Death`, `Standing Death Right 02`. Wanted: a blow that jolts him and twists the trunk, knees giving way one after
  the other, a fall with weight (hips, then back or side, then arms and head landing at different times), a small settle,
  limbs sprawled unevenly. Shoulder twist ≥ 25°, no stiff straight body at any moment. The staff may leave his hand and fall beside
  him (it is on its own `Staff` node) or stay in a loosening hand; it must come to rest on the floor, not float, spin or
  stand. Death stays 1.4167 s ±0.01: trim the source's slow parts instead of speeding the whole clip. `Dead` is its last pose. No
  view into empty clothes from the nine lying views, nothing below the floor.
- **Standing, Fidget:** keep, unless a transition into the new clips pops; then fit their start pose.

The sprite's brow-level staff may appear as the coil; it need not be held. The face may be covered for moments.

Contract: names, loops and joints as now. Durations: Walking 1.0417, Jog 0.74, Running 0.6667, Hit 0.75, Attack and Cast
1.2083, all ±0.01 s. Retime sources non-uniformly (slower gather, fast release). The impact may move anywhere within 0.65–0.98 s so
that a visible follow-through remains; give me the exact time per clip. In Attack and Cast keep the staff head within 150 world units
horizontally of the actor, and between 0.25 s and the impact keep it visible from the front. Authored speeds must still fit
`gait_gate.py`: walk about 1.32 m/s, run about 2.64 m/s; give the strides. Floor ±2 cm, planted feet do not slide, Walking and Jog
loops seamless. Contact gates at half frames: no wood or hand through head, neck or torso, no body through the mantle or jerkin; brief
cloth-on-cloth touches of ≤ 5 mm are acceptable. Wrists, elbows and armholes as accepted in round 2b.

**The death in the game:** measured about 1.6 s after the blow the body is already fading into the loot sack (my shots every 0.55 s
in `review/ingame/after_fight/death_0*.png`). So the action must read at once: jolt within 0.1 s, down on the floor by about 1.0 s,
settled by 1.3 s.

This round was stopped after five minutes only to add the death. Reuse what you already made in `work/s6a/` and `review/s6a/`.

## Deliver, then stop for my review (no runtime GLB, no Meshy, no install, write only in this project folder)

1. `work/s6a/motion.blend` and a light preview `review/s6a/preview.glb` (LOD0, all clips, staff attached).
2. `review/s6a/`: for each new clip a strip of 12 even frames, front and side rows, at readable size, with old-installed /
   current / new underneath each other on the same times; `auditions.png` with the sources tried and why each lost; and one mp4 per
   clip (front and side, real speed, played three times).
3. `review/STAGE6A_REPORT.md`, short: source per clip, the strength table before and after, gates, strides, impact times.
   Look at the strips and say honestly whether each action reads as strong at 4–6 m.
