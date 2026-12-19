# Lead review of stage 2 (Claude, 2026-12-19) — do stage 2b (motion, cloth, three small shape fixes), then stop

Good, keep: the skeleton and names, the coil and the overhead whip of Attack (the Lich King is recognisable), the gather and lunge of Cast, the blended walk (57 % Ebora, 43 % Evil Sorcerer), both gait gates, the face on the target, Standing, the planted bare feet, the collar's lower line, the hair's back line, the bodice edge under the arm.
No UVs, no Meshy yet. The lead measured the exported GLB with `review/inputs/lead_pose_probe.py <glb>` (result `review/inputs/s2_pose.txt`, crops `review/inputs/s2_lead_crops.png`). **Run the same script on your new GLB and put old and new values side by side in the report.** Keep today's pictures and GLB in `review/before_2b/`.

## A. Clips

1. **Attack, the strike.** From 0.6 to 0.93 s the elbow stands **14–19 cm above the shoulder, bent 97–108°**, the forearm hangs straight down and the wand sticks out level from a dangling hand: a broken wing, held for a third of a second. A strike ends in a **long arm**. At the release: elbow bend 15–35°, elbow at or below shoulder height, hand 0–10 cm below the shoulder,
   forearm and wand within 35° of one line, crystal ≥ 95 cm in front of the shoulder (now 60), pointing at the target within 10°. Sequence of the whip: shoulder, elbow, hand, crystal peak one after the other. Follow-through: the arm swings on **down and across** to the right hip as the Lich King's does, then returns low; no second pose with the elbow up at 0.93.
   The whip from overhead to release takes four frames (crystal 25.8 m/s, hand 19). Reach the top at 0.43–0.47 s, peak crystal 14–20 m/s, release stays 0.667.
   If the two-handed donor cannot give the arm, keep its trunk, hips and timing and take the whole striking arm from another MM9 one-handed overhead clip (look through the donors in `review/mm9_donors/` and the MM9 creatures for one); say which. No typed arm.
2. **Cast** is limp: the crystal never exceeds 5.1 m/s (the old model: 16.8), and at the release the elbow is again 16 cm above the shoulder. Gather slower and deeper until 0.60 s, then thrust within 0.2 s: crystal peak 8–12 m/s, elbow bend ≤ 30° and elbow not above the shoulder by more than 5 cm at the release, hold 0.10–0.15 s with a small recoil, then lower.
3. **Fidget is a military salute**: flat hand at the brow, elbow 15 cm above the shoulder, hand down at 14 m/s. The sprite (`m426fa0`–`fe0`) strokes her hair: the hand rises **beside the cheek** with the elbow low and forward (at least 10 cm below the shoulder), loose curled fingers go behind the ear and **down along the hair to the collar** for about 0.8 s while the head tilts 8–12° towards
   the hand, then the hand opens outward at chest height and sinks. Hand speed ≤ 2.5 m/s at all times; the movement fills 2.4 of the 3.3 s.
4. **Death and Dead.** She does not lie on the floor: pelvis 22 cm up (a lying body: 10–13), knees 26 cm, feet 8–10 cm. The gown stands open like a pipe, its upper hem **42 cm** above the floor, and everyone looking from her feet sees up inside.
   After the impact the weight settles: pelvis 10–13 cm, calves and heels on cloak or floor (≤ 3 cm clearance), knees slightly bent and fallen apart **or** one leg drawn up as in `m426db0`, never parallel like a doll. The gown **falls onto the legs** within 0.3 s after the hips land: cloth 1–3 cm over the thighs and shins, its upper hem no more than 4 cm above the
   shin below it, spread on the floor at the sides. From 0°, ±40° at 1.5 m eye height no lining above the knee is visible (check at 3, 4, 5 m from the end of the fall on). Cloak: the two stiff triangles become a spread with curved, uneven edges. The neck lies, the head turned 15–25° to one side.
5. **Jog.** At 0.267 and 0.600 s the gown is a table: level from hip to knee, then a vertical wall, and the trunk looks upright while she runs. Trunk lean 10–13° including the neck line; thigh lift to at most 45° (now 54), a longer push-off behind instead; flight stays. Wand hand: the wand no longer swings up in front of the face at 0.467–0.533 s.
6. **Hit.** Good first frames, but she sits down on an invisible chair (knees 65°). Knees ≤ 40°, weight thrown onto the back foot, trunk and head further back (lean 20–25°), one short step or a heel dragged back; the cloak swings to her right and forward as in `m426nb0` and `nc0`. Wand arm low and wide from 0.15 s on.

## B. Cloth

7. **Gown.** Gown joints bend by up to **82°** in Attack and 72° in Cast, 53° in Walking, 60° in Jog: knees punch corners into the cloth and you measure 2.4× stretch. A hanging skirt swings **from the waist**: the front panels tilt forward from the hip, the hem comes along, the knee only touches. Gate: bend between two neighbouring cloth joints ≤ 30° in the gaits,
   ≤ 40° in Attack, Cast and Hit; stretch ≤ 1.25 everywhere, ≤ 1.15 in Standing and Fidget; the front outline from belt to hem is one convex curve without a corner over 25°. The lower knee lift (point 5), shallower crouches (Attack thigh 55° → ≤ 45°) and cloth that moves *with* the leg instead of being pushed all help. Vertices may be weighted to the thigh by up to 35 % at the front.
   If the liner is the obstacle, remove it in LOD0 above the knee and close the gown with one inward fold of 12–15 cm at the hem; that saves triangles too.
8. **Cloak.** The front border has a sharp corner at knee height in Walking and Jog (joint bends 30–37°): spread the bend over the chain, ≤ 18° per joint, so that the border is a curve. The back flutes should sway with the step, now the cone is rigid from behind.

## C. Shape (small)

9. **Collar at the neck**: beside the neck a bright strip of border curls up with a black hole in it, left and right (`s2_lead_crops.png`, top right). The collar's inner edge lies on the neck and shoulder all the way round; nothing curls up, no hole.
10. **Line around the head**: from behind a sharp ring runs round the head at ear height (turntable 180°, Standing strip) where the cap meets the fall. Continuous normals and weights there; the lock ridges run through.
11. **Hairline**: the middle looks like torn paper. The same soft arch with the small peak, ragged by at most 2 mm; the paint will break it up. The wand's wing edges: round the spikes a little (radius 2–3 mm), they read as broken glass.

Joints ≤ 116, triangles ≤ 12,000, every gate of stage 2 again (contacts at half frames, wrists, look, gait, floor, grip).

**Deliver**: `review/STAGE2B_REPORT.md`; new strips for all nine clips as before in `review/s2b/`; `review/s2b/fixes.png`: for each of the eleven points before / after (clips at the worst frame named above, from the side that shows it), at least 480 px per cell; `sprite_rows.png`, `Death_floor.png`, `Dead_floor.png`; the new preview GLB in `work/`.
Look at the strips at full size and ask of each clip: would a player at 4 m call this a woman striking, casting, running, dying? Fix what does not hold, then report honestly what is still weak, and stop.
