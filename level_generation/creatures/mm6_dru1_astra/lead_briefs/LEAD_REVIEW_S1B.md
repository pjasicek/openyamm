# Lead review of stages 1b and 2a (Claude, 2026-12-19), and the order for stages 1c and 2

**Big step forward. Accepted, keep:** face planes, jaw, mouth and neck, the hair mass and its waves from the front, belt, bodice with clean V and armhole, finger widths, hip piece, hanging shoulders, proportions, skeleton and retarget method.
**Donors decided:** Attack = `evilsorcerer` AttackRanged, Cast = `evilsorcerer` AttackRanged2, as you and the user prefer.

Do 1c first, look at it, then stage 2 in the same run, then stop. No UVs, no Meshy, no install. Ceiling 12,000 triangles, 110 bones. The skeleton and the retarget replay over the corrected mesh.

## Stage 1c: what still shows

1. **Boots are hooves** (`boots`, every frame of the audition movies). The sole became a 4 cm galosh round the whole foot, the toe is a wedge, the ankle folds are gone. From 01/03: welt and sole together 10-12 mm, sole touching the floor from ball to toe, block heel 25-30 mm high with a clear arch before it, rounded toe box
   with height at the toe joint, instep with a break at the ankle, two or three soft folds there. Judge it from the player's camera (5 m, eye height 1.6 m): it must read as a boot.
2. **Cloak on the shoulders, second time** (`busts`, `cloak`, `clay_02`, `look_*`). There is still a pointed roof over each shoulder, a black slit under it and a square corner at the back. Do not move points by hand again: **drape it.** Pin the gather under the hood, let a finer cloth sheet fall on the A-pose body (4 mm collision distance) with
   Blender's cloth solver, then take the low mesh from that surface by projecting your columns on it. The front edge then runs from beside the collarbone over the trapezius and behind the deltoid. **Gate:** in `busts` and `clay_02`, at the shoulder, no outline corner over 25° and no visible slit between cloth and body from any of twelve cameras round her
   at eye height and from 30° above.
3. **Hood.** From the front the rim is half an octagon with a flat top (`clay_06`, `close`); 06 is one pointed-round arch. Put 24 or more segments on the visible rim, no corner over 15°. In profile the rim drops straight with a kink at mouth height (`clay_08`); in 08 it is one diagonal line to the shoulder. At the nape small torn tabs hang down (08, 10, `cloak`).
   The bag behind still needs the two or three diagonal drape folds of 08/10 in the mesh. The same cloth drape can supply them.
4. **Hairline.** A dark triangular plate with stepped edges sits on the forehead like a mask (`clay_06`, `close`). In 06 two wings **rise from the skin** left and right of the parting and the widow's peak is only a soft dip of 8-10 mm between them. Remove the plate; the first hair ring follows a smooth M curve and is flush with the skin.
5. **Hair in profile** (`clay_08`, `clay_10`) now hangs in front of eye and cheek, so only a strip of the face is left. In 08/10 temple, eye, whole cheek and jaw corner are free and the hair is swept back. Move that front edge 20-25 mm back above the mouth; in 06 it stays where it is. Landmark gate: brow tail, outer eye corner and jaw corner visible in both profiles.
6. **Knees and calves** (`hips`, `clay_01`): the leg is still a cone into the cuff. Kneecap, narrower below it, calf swelling into the cuff; the bent knee shows a kneecap, not a ball.
7. **Hands:** thumb root has a hard corner on the outside, fingertips are hexagon points. Round both; palm 6-8 % narrower.

Triangles: the gold rims, studs and cloak lining can still give.

## Stage 2: rig and clips

As `BRIEF.md`, with these decisions.

**Weights first** (`audition/` frames, `shoulders` overhead). With raised arms the upper arm grows out of the ribs like a wing and the armpit stretches to the waist. Clavicle takes a third of the lift (up to 30°), deltoid follows the arm, chest and back skin below the armpit stay with the spine; add one corrective joint per shoulder if needed. Upper-arm thickness within 15 %
of rest in every frame. Elbow: clean inside crease, three loops. The armlet is rigid on the upper arm, the bracer on the forearm. **Belt rigid on the pelvis**: it tilts and cuts in at the Cast release now.

**Attack.** Keep the timing (1.40 s, release 0.70). Improve:
- The feet are nailed to the spot, so the lunge reads as a squat. The donor's foot travels 17 cm: let the left foot **step forward 15-25 cm** with the throw and come back in the recovery; it leaves the floor, no sliding. Less sinking then (hips 16-19 cm instead of 24), the gain goes forward. Knees point over the toes, not outward.
- Hands 9.4 m/s against 12.7 installed and 11.9 for the donor: at least **11 m/s** into the release, then hold the palms at the enemy for 0.10-0.13 s.
- At 1.07 s she stands with her hands on her hips. Lower the arms in front of the body and outwards a little instead.
- At the release the hood hides nothing of her face: the head looks at the enemy, chin up (as at 0.70 now).

**Cast.** Keep (1.43 s, release 0.83). Step as the donor does, wide and turned; leading palm at least 10 m/s. In the gather (0.40-0.67 s) forearm and hair must not cut each other. At the release both hands stand open and clear of the hood.

**The others** as the table in the brief: Hit, Fidget and Standing from the Evil Sorcerer, gaits from Ebora, Death and Dead from the Lich. The second choice only where the first fails on her body; say why. In addition:
- **Standing:** upright, knee bend ≤ 8°, hips over the ankles, feet 0.12-0.22 m apart, a little uneven. The clips begin and end there. Breathing seen in chest and shoulders, cloak nearly still.
- **Walking:** about 1.22 m in 0.80 s, pelvis sway and tilt at most 3 cm and 5°, shoulders at most 8° (the user rejected more twice), heel strike and toe-off in flat boots, **not** Ebora's high-heel feet. The cloak hem at most 0.20 m farther back than in Standing.
- **Death:** continuous fall with knees giving way, no held pose; on the floor by 0.9 s. **Dead:** cheek down, ankles stretched and fallen outwards unevenly, cloak sunk between and beside the legs and touching the floor on both sides, no board, no look inside, body covered as in `dru1dyf0`.
- **Fidget** readable at 6 m, 1.0-2.5 s.

**Cloak and panel:** replace the lagging chain by a solved cloth (a fine sheet simulated over the body per clip, joints fitted to it, damped, loops blended). Gate at half frames: no leg, boot, arm or hand through cloth, shoulder seat within 15 mm in every clip including raised arms, no bend over 45° between neighbouring cloak joints, hem speed ≤ 1.5 times the speed of the
nearest body part. Nothing exposed that 01 covers, in any frame, from the front, the sides and from the floor at 5 m.

**Head look:** 45° yaw / 20° pitch must look right in Standing, Walking, Attack and Cast; 60°/35° without hole or tear. Face, jaw, hood rim and hair above the chin 100 % `B_Head`, no length change over 0.1 mm. Run `claude_shared/look_check.py` on the candidate.

**Deliver:** `work/stage2.blend`, a candidate `work/stage2_candidate.glb` with plain region colours (green hood and cloak, dark brown bodice and panel, red-brown leather, gold, skin, hair, so that layers can be told apart), strips of every clip with donor / yours / installed, front and side (gaits, Standing and Dead also from behind), an mp4 per clip
from 5 m at the player's eye, `s2/arms.png` (shoulders and elbows at the extremes of Attack and Cast, large), `s2/boots_5m.png`, nine Dead views at 3, 4 and 5 m, `close`, `busts`, `head_pairs`, the strength table, the gait gate, impact times, proposed strides. `review/STAGE2_REPORT.md`, short, with what is still weak.
Open every one of them at full size beside the master and the sprite before you report; repair what you see, whatever the numbers say. Then stop.
