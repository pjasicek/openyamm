# Lead review of stage 1b and stage 2 (2026-12-18) — do round 2b, then stop

**Accepted, do not change:** height and proportions, face planes and eyes, hands and the staff grip, boots, trousers, pouches, staff
shape, the Standing pose, Walking, Jog, Running, the `lift_staff` beat and the release pose at 0.98 s, the contact and look tests.
The new lineup is clearly better than the installed mage.

**Not accepted.** I rendered close-ups of your rig: `review/lead_s2/arms.png`, `review/lead_s2/shoulders.png`
(script `review/lead_s2/closeups.py`, reads `work/stage2.blend`, never saves). Your numbers pass but these faults are plain to see.

## A. Model

1. **Armholes (worst fault).** A dark leather panel runs from the chest out over the upper arm: a short sleeve with a flat triangular
   web between torso and arm, with hard facets. It shows in Standing, Running, the raised arms and Dead. Masters 00–04 have a
   **sleeveless** jerkin: below the mantle hem there is bare deltoid and biceps, the jerkin edge goes over the shoulder under the
   mantle and down round the armpit, and air separates arm and ribs. Build it so: skin continues up under the mantle to the shoulder,
   the jerkin's armhole is a closed edge close to the torso, a real armpit. No face spans torso and arm. Your direct connection of
   the mantle's inner edge to jerkin and arm caused the web: make the mantle its own layer with its lining turned far enough under that
   nothing opens. A soft shadow below the hem is right; a web is not.
2. **Inner elbows.** The right elbow crumples into a stepped, broken shape beside the bracer (Standing, Running, Dead 0°, and the left
   arm in Dead). It needs a clean joint: at least three loops through the bend, more on the outside than the inside, a smooth crease
   inside, a rounded olecranon outside, biceps and forearm volume kept. The bracer's top edge lies flush on the forearm. The long chain
   of forearm twist joints must not bend the arm; only the elbow does. Your 2.68× edge stretch sits here: target ≤ 1.6×.
3. **Back of the hair.** From behind and from three-quarter back it is a plain slab with a straight cut. The party sees him from behind
   in the walk. Give it 5–7 broad locks with depth between them (8–15 mm), a slight wave in the outline and ends of different length
   turning under at the nape, as master 09. The lower corners beside the neck may not flare out like a bell.
4. **Mouth.** The corners turn up into a smirk at 2 m (`head_game.png`). Masters 06 and 07: closed, level, corners a touch down.
5. **Brows** a little thicker and nearer the eyes, as 06. **Beard**: the lower edge slightly uneven, less like a smooth balloon.
6. **Collar.** It stands off the neck like a hoop, most at the back and sides. In the masters it is soft cloth folding over and resting
   on the neck and trapezius. Bring it in (gap ≤ 15 mm at the back, ≤ 20 mm at the sides in Standing), rounded edge, two or three
   soft folds toward the V. It must still pass the look tests; let it follow the neck a little.
7. Budget stays ≤ 12,000 with the same method. Take triangles from flat boot shafts, skirt and nails if you need them.

## B. Clips

1. **Attack and Cast recovery.** After 0.98 s the staff sweeps back **across his face** (frame 32) and covers the whole arc in seven
   frames. Take the short way: from pointing forward, the head end rises in the plane beside his right shoulder to upright, the butt
   comes down outside his right foot, while the hand lowers to the carry. It never crosses the body or the face. Durations and the
   0.98 s stay. Ease in and out; target ≤ 22° per half-frame for any arm or staff joint. If you need time, the last frame may
   stop within 5° of Standing (the engine blends into the next clip).
2. **Death.** He tips over as a rigid plank (frames 9–21). The sprite (`review/inputs/native_actions.png`, bottom row) staggers back on
   one leg, the **knees buckle**, the chest and head go back, the staff arm flies up, then hip, back and shoulders land one after
   the other, with a small settle. Do that: knees bent ≥ 50° on the way down, hips ahead of the shoulders at the landing.
3. **Dead** follows the new Death: one knee slightly bent and turned out, the arms uneven, elbows natural, staff on the floor in
   the hand or just beside it. The head rests on the floor.
4. **Hit.** It is too mild beside the sprite (third row): more recoil in chest and head, one foot giving a step or heel lift, the
   free arm coming up. Staff stays planted or lifts briefly. 0.75 s as now.
5. **Fidget.** Nearly invisible. In 3 s: he shifts his weight onto the staff (hips 3–5 cm), looks to one side about 35° with the
   shoulders following, lifts the staff 5–8 cm and sets it down with a small knock, returns. Calm and readable at 6 m.

## C. Deliver

- `review/STAGE2B_REPORT.md`, the old pictures in `review/s2_old/`, all tests of stage 1b and 2 repeated on the new rig.
- The same pictures as before, plus `review/s2/arms.png`: right and left elbow and armpit at full size in Standing, Walking, Running,
  Attack 18 / 29.5 / 32, Hit, Death mid-fall and Dead, from the front and the side. **Look at every one of them yourself at full size
  and repair what you see before you report**, whatever the numbers say.
- `review/head_back.png`: head from 135°, 180° and 225° at 2 m, beside master 09.
- `review/s2/Attack_front.png` and `Cast_front.png` with **every** frame from 0.93 s to the end, and a side view of the same frames.

No UVs, no Meshy, no install, nothing outside the project folder. Stop.
