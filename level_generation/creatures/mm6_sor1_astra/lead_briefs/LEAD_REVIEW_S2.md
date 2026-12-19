# Lead review of stages 1b and 2 (Claude, 2026-12-19) — do round 2b, then stage 3a (UVs, no Meshy), then stop

A big step. **Accepted, do not change:** the face (eyes, brows, nose, mouth, jaw width), collar and its curve, wings, narrow V with insert, sleeves and armholes, the right fist, shoes, proportions, the rig, **Attack** (this is the sprite's
gesture with the Lich King's body), Hit, Standing's pose, the head-look. Keep today's pictures in `review/before_2b/`. Below is the last shape and motion round before the UV freeze.

## A. Motion

1. **Gaits are twice too fast.** 0.467 s for a walk cycle and 0.400 s for a run is a wind-up toy; you reached the speed by shrinking the time instead of lengthening the step. Walking: **0.80–0.87 s, stride 1.50–1.62 m** (1.80–1.95 m/s). Jog: **0.56–0.62 s, stride 2.15–2.35 m** (3.7–3.95 m/s), with a real flight
   phase. Lengthen the step by hip extension, pelvis turn and push-off, keep the King's shoulder turn and lean. Knees stay under the robe. Report the house tool's stride; surface and joint measurement must agree within 8 %, so plant the feet properly (heel, flat, toe).
   The staff swings 6–10° with the arm, the free arm swings from the shoulder.
2. **The robe swells like an onion.** In Attack from 0.75 s, Cast, Hit and early Death the back bulges at calf height and the hem tucks in under it; in the gaits the front makes a sharp box corner over the knee (`Attack` left row, `Jog` left row). Cloth hangs from where it last touches and its hem is free. Gates, per half frame, in every upright clip, side and front outline:
   the width never decreases by more than 1 cm from the knee down to the hem; no bend of the outline over 35° at one height; hem never drawn in below the calf. Over the knee use a rounded drape (spread the bend over two links and more rows; 4 links per chain are allowed if the joint count stays ≤ 110: drop joints
   that never move). The bulge gate at the hips stays. Cloth lags and follows through after the blow: in the sprite the robe flies out to the side in `sor1ata0` and `sor1atf0`. Do that in Attack, hem 0.15–0.30 m to the side and back, then settling.
3. **Cast.** The arm is bent like a chicken wing and the staff lies level like a billiard cue. My "points at the target" misled you. Do the King's pose: the arm **stretched forward and up** at shoulder height, the staff standing in the fist, tilted 25–35° towards the enemy, the gem the highest and foremost point, deep lunge, chest over the front
   knee, free arm back for balance. Gather (0–0.45 s) low and back with a turn of the trunk, thrust up to 0.85 s, hold 0.15 s with a tremble of the follow-through, recover.
4. **Strike.** The King lifts the staff **over and behind his head** and brings it down with the whole trunk. Yours holds it before his eyes, still for 0.2 s. Both hands above the crown at the top, elbows open, gem behind and above, face visible from the front, no hold longer than 0.07 s, then down and forward: gem at chest height in front at
   0.60 s, going on down to hip height before the recovery.
5. **Attack:** only one addition: the staff is nailed in the air. It leans 8–14° with the trunk (outwards in the wind-up, back in the throw), foot end leaving the ground, as the sprite.
6. **Death.** He kneels motionless for 0.6 s, then falls in 0.3 s. Total 1.7–1.85 s: jolt 0–0.2, knees give way by 0.55, at most 0.25 s on the knees while the head sinks and the trunk sways on the staff, the hand slides down the shaft, then over forward and to his right side. **Dead** is a stiff tube with an open end: from four of nine views one looks into the robe like into a
   lampshade. The robe collapses: lies on both legs and between them, the hem flat on the floor at both sides, its opening ≤ 6 cm high anywhere, the front edges fallen apart. One knee drawn up more than the other, body turned 25–40° onto the side, cheek on the floor, arms uneven. He must look like a dead man in a heavy robe.
7. **Fidget.** The hand spreads in front of the throat like a rake. Thumb and bent index finger hold the point of the beard (touching, ≤ 4 mm, not inside), the other fingers curled loosely below; wrist straight, elbow close to the body, right forearm unaffected. He strokes down once or twice.

## B. Shape

1. **Robe folds.** The skirt lost its folds: it is a smooth cone, in front and at the sides nearly flat. 9–12 folds that start at the belt gathers, uneven, 15–30 mm deep in the lower half, some merging, two or three running diagonally, the front panels too. Look at 01, 02 and `sor1sta3/4`. They must survive skinning.
2. **Hair.** At 1.3 m a flat-topped block with vertical sides and a plain slab behind (`head_game`, `look_Standing`, `09`). Round the crown as 06 shows, raise the swept-back front wave, taper the sides above the ears, give it 8–10 broad locks running back (2–4 mm relief) and 5–7 uneven soft tips at the nape.
3. **Beard under the jaw** ends in a step against the neck, like a strap. Let it thin out into the throat.
4. **Fingertips** are pinched into points and the joints are beads (`hands_open`, Attack and Fidget in `s2/hands`). Round full tips, even fingers, nails flush.
5. **Staff head.** A closed pin with the stone hidden inside. The sprite: the stone sits **on** the claw like in a ring, more than half of it free, top and sides visible, four short thick claws reaching to just above its equator and curving outwards; under it the carved swelling. Stone 70 mm, smooth outline.
6. **Belt.** Pearls on a string. Low rosettes (8 mm high, 36 mm wide), 15–16 of them nearly touching, the middle one 50 mm, flat-backed, with a raised centre and rim.
7. A pale strip of insert material runs round the neck behind the collar's foot to the shoulders (`head_game`): that is robe cloth.
8. LOD0 ≤ 12,000: the gold takes 1,077 triangles and the hands 1,716, the skirt only 848. Move some to skirt, hair and hem.

Re-run all gates of both stages on the result. New strips for every clip you touched, `donors.png`, `head_pairs`, `head_game`, `hands`, `floor_Dead`, turntable, `standing`. Add `review/s2/side_outline.png`: the side silhouette of the skirt, all frames of each clip laid over each other.
**Before you go on, look at each strip at full size and ask: would the player laugh?** Report in `review/STAGE2B_REPORT.md`.

## C. Stage 3a: UVs and paint inputs (no Meshy, no credits)

Only when A and B hold to your own eye. Freeze geometry, weights and clips.
- UVs with `claude_shared/uv_atlas.py`, seams on the back of sleeves, inside of legs, under the belt; head set (face, ears, hair, beard, throat down to the collar) apart from the body set, hands in the body set at 1.5× density. The brocade bands are straight strips along one atlas axis, so the pattern runs true. Targets in `TEXTURE_QUALITY_PASS.md`; `texture_quality.py` and overlap check.
- Flattened upload views from the masters, request JSONs for one body and one head retexture (template in `mm6_cle_astra/requests/`), prompts with: fine heavy wool; red brocade with gold leaves, crisp; engraved antique gold; one calm skin; hair and beard in strands, dark brown; **soft hair edges that do not follow the polygon borders of your region colours**; brown eyes; no frown, no wrinkles.
- Region map, checker renders, the clay close-up of head and hands from the frozen mesh, and the plan of the staff's local paint. Report in `review/STAGE3A_REPORT.md`.

No Meshy submit, no workspace claim, no install, nothing outside the project folder. Stop.
