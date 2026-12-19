# Arms and wrists: the user's finding (Claude, 2026-12-18)

The **user** looked at Cast and said: the right hand "seems crooked or like bent in places it shouldn't be bent, maybe also the hand holding the staff". They are right, and it is in more clips than Cast. No gate of ours measured it; I accepted it wrongly.
Look at `review/s5/before/cast_right.png` (rows outer, inner) and `cast_left.png`. Measured with `scripts/lead_wrist_gate.py` (read-only, 60 Hz, every clip; table in `review/s5/before/wrist.csv`):

| | sideways wrist bend, worst | cuff off the forearm line | elbow |
|---|---|---|---|
| Cast, right | **72.9° at 0.17 s**, again 59° at 0.97 s; 49° backwards at the release | **28.5°** | locked, 3.3° |
| Attack, left | **74.1° at 0.57 s** | **30.6°** | locked, 4.6° at 0.38 s |
| Jog / Walking, left | **68.0° / 47.6°**, the whole clip | 28.8° / 20.0° | |
| Death / Dead, left | 63.9° / 53.9° | 28.8° / 24.6° | |
| Cast, left | 37.8° | 16.2° | |
| Death, Dead, Hit, right | 33° / 19° / 32° | 25° / 25° / 20° | |

A human wrist bends about 35° towards the little finger, 20° towards the thumb, 60–70° forwards or backwards, and much less sideways while it is bent back.

## Two causes in `scripts/poses.py`

1. **Cuff and forearm end swing with the hand.** `twist=blend(final,orient,.403)` gives the Twist joint 40 % of the wrist's bend, and the cuff is skinned to it, so the arm gets a second bend above the wrist. A metal cuff sits on the forearm: Twist may only **roll** about the elbow–wrist line.
   All flexion and sideways bend happens at the wrist, below the lower cuff rim. The forearm roll is spread over ForeArm and Twist, so that the sleeve does not wring.
2. **The hand's direction is blended on its own clock** (`relaxed=blend(relaxed,target,power)`, the staff fist from the staff's axis alone) while the elbow takes another path. Derive the hand from the forearm: forearm direction × limited wrist bend × roll of the forearm.
   Then choose the elbow (swivel about the shoulder–wrist line), the hand's path and the staff's path so that the limits hold.

## What it should look like

- **Cast:** hand rises close to the body with a bent elbow (about 90°), palm turning forward as the forearm rolls, then the push with the heel of the hand first, fingers following; at the release the elbow keeps **12–25°** bend, wrist bent back 35–50° with next to no sideways bend. Back down the same natural way: the hand trails a little, loose.
  In the side view upper arm, forearm and cuff are two straight, full shapes with one clear elbow; today the sleeve has a hump in front of the elbow and sags behind it. Compare the shape with the Mixamo source's arm at the same times.
- **Attack (staff thrust):** the staff levels because the **whole arm** turns: elbow out and up, forearm rolled, staff lying diagonally through the palm. The fist may regrip by letting the staff tilt up to 25° in the closed hand, same fist at start and end; if the staff's 62° tilt cannot be reached with a sound wrist, tilt it less. Elbow ≥ 12°.
- **Jog and Walking:** staff carried with a straight wrist; move the staff's angle and the elbow, not the wrist. Jog may carry it tilted forward.
- **Hit, Death, Dead:** same limits. In Dead the hand lies on the floor without a folded wrist.

## Gates (extend the house checks, at 60 Hz in all nine clips, both arms)

- Sideways bend −18…+25° (staff hand −20…+32°); backwards/forwards ≤ 55°; sideways ≤ 15° while bent back more than 35°.
- Cuff off the forearm line ≤ 4°. Elbow bend 12–140° in every clip except where the arm hangs at rest.
- Wrist bend changes ≤ 12° and forearm roll ≤ 20° per 1/60 s; no reversal of the roll within a movement.
- `lead_wrist_gate.py` run on your export says ok for every clip (limits as above; the speed limits are yours to add in your own gate). Do not change that script.
- All former gates stay: grip, contact, zero intersections, stretch, finger corners (100°), floor, gait (1.224 / 2.128 m), impact peaks **0.5333 / 0.5500 s**, loops and returns to Standing, socket positions, LOD chain. Clip names and durations stay.

Stage 4b is accepted: gold, skin, hair, face, belt and legs are final. The new export must carry exactly those materials and textures (the packed Blender file still has the older ones); compare the image bytes with the installed pair
(`mm6_cle.glb` 09df5289…, staff f77bac23…).
Frozen: shape, UVs, textures and the colours of stage 4b. Weights around cuff, wrist and elbow may change where the new joint rule needs it.

## Deliver

`review/s5/`: for Cast and Attack both arms at 12 times in front, outer, inner, top and three-quarter view **before and after one above the other**; the same for Jog, Walking, Hit, Death and Dead at 6 times; full-body strips; `wrist.csv` and a small plot of the angles over time; `review/STAGE5_REPORT.md`. Rebuild export and viewer.
Look at the arms in motion, not only at the numbers. You may reinstall the same two files as in stage 4b and take `lead_ingame.py ... after5_fight --fight`. No Meshy, nothing else outside the project folder. Stop.
