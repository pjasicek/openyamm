# mm6_natf: what the Claude round fixed (STOP A and STOP A2)

Pictures: `review/claude/fixes/F<nn>_*_before.jpg` and `_after.jpg`, same camera, made by `scripts/fix_pics.py` from Astra's
clay (`work/before_export/`) and the present `export/`; `G<nn>_*`: the lead's corrections, before = the model of STOP A
(`work/stop_a_keep/export/`). Films and boards of now: `review/claude/stop_a2/`; those of STOP A: `review/claude/stop_a/`. Rebuild after any change:
`form.py`, `rig_mesh.py`, `motion.py`, `export_clay.py`, in this order (`head.py` and `skin_low.py` first if face or body change).
Magenta in a picture is the inner side of a surface that faces the camera: in the game you would look through it.

Texturing was done after STOP A3: faults P1 to P9 below. The text that follows describes the state before it. Paint sources of the old candidate: one Codex picture of the
head, projected; everything else computed in `paint.py`. So one painted sheet and no painted view per material.

### F1. After the hit she is almost back on guard in one jump
- Seen: Attack .567 to .80 s, from the side; `F01_attack_return_before.jpg`      Severity: high
- Cause: `motion.py` keys behind the hit: hips up and both feet home between frames 21 and 24, the arm at rest on frames 18 to 21; the hips were moved bodily so that the blade tip kept its path.
- Fix: `motion.py`, Attack: `shift`, `sink`, `step`, `air` keep the lunge to frame 23 and return one foot; after frame 16 `way` lets the hips go home on their own curve and `swing_arm` solves all arm keys behind the hit together (path of the tip + even turning). `strike.txt` rewritten behind the hit.
- Proof: tip speed frames 13 to 21 is 13.4, 14.4, 15.5, 9.2, 6.0, 3.7, 4.0, 2.3, 1.5 m/s with no second peak; hit .543 s and length 28/30 s unchanged; `F01_attack_return_after.jpg`, `stop_a/film_attack_left.jpg`.
- Rule: behind the hit the blade runs out and slows down over at least 5 frames, and only one foot leaves the floor at a time.
- Catch it earlier: STOP A, speed of the blade tip per frame and the frame strip from the side, not only up to the hit.

### F2. The shield hides head and body for a quarter of a second
- Replaced by G8: this fix covered the face instead.
- Seen: Attack frames 5 to 11 from the victim; `F02_attack_shield_hides_before.jpg`      Severity: medium
- Cause: the shield-hand keys carried it in front of the face from frame 5 to 11; the sprite does so in one picture only.
- Fix: `motion.py`, Attack, keys `l` (hand of the shield): lower and further left on frames 6 to 9.
- Proof: face partly covered on frames 7 to 10, free again on 11; `F02_attack_shield_hides_after.jpg`, `stop_a/film_attack_eye.jpg`.
- Rule: from the victim's eye the face is hidden for at most 4 frames of a 28-frame blow.
- Catch it earlier: STOP A, film from the victim's eye height.

### F3. The shield's corner stands at her hair and leans the wrong way
- Seen: Attack frames 18 to 21; `F03_shield_corner_hair_before.jpg`      Severity: medium
- Cause: shield roll `sr` of -47 degrees on frame 19, opposite to the sprite's tilt.
- Fix: `motion.py`, Attack: `sr` -12 at the hit, +8 on frame 19, +6 on 23.5; `l` holds it out to the left.
- Proof: no crossing of shield with hair, body or floor on any frame; lowest point 5.6 mm above the floor; `F03_shield_corner_hair_after.jpg`.
- Rule: compare the tilt of a held shield with the sprite on the hit picture and the one after it.
- Catch it earlier: STOP A, contact table shield against hair, thigh and floor for every frame.

### F4. The loin cloth snaps in the sprint
- Seen: Sprint around .467 s; `F04_sprint_cloth_before.jpg`      Severity: high
- Cause: `gather()` pressed the cloth onto the nearer thigh frame by frame, so it changed legs in one frame.
- Fix: `motion.py`, `gather()`, moving clips: only the slow part of the movement (`calm`, 4 to 5 harmonics), then 18 rounds of a push off the legs that is itself smooth over the cycle, cloth length kept (`lengths`).
- Proof: fastest cloth point 106 -> 78 mm per frame, wobble (95 %) Sprint 33.6 -> 24.8, Jog 18.9 -> 14.6, Walk2 19.1 -> 16.5 mm; `F04_sprint_cloth_after.jpg`, `stop_a/film_Sprint_left.jpg`.
- Rule: a cloth panel in a gait has one swing per step; correct it over the whole cycle, never frame by frame.
- Catch it earlier: STOP A, cloth trace of every gait clip.

### F5. The face is small, flat and tired
- Seen: head from 1 m; `F05_face_before.jpg`      Severity: high
- Cause: Astra narrowed the reference head to pixel widths and smoothed it twice; no brow, cheekbone or lip volume was left in the low mesh.
- Fix: new face on the same body: `face_data.py` (all numbers; it writes `face.json`) and `head.py`; reduced apart from the body in `skin_low.py`, so that the body does not take its triangles. `skin_low.py`, `loops`: the lip loops keep the depth of the sculpt and end 2 mm past the corner of the mouth. `face_normals.py`: the game face carries the sculpt's normals.
- My own faults on the way: my first game mesh had lips like a beak, a frown and a mouth .99 eye distances wide (reference .84); the fold at the mouth's corners did it, not the sculpt.
- Proof: `F05_face_after.jpg`, `stop_a/02_head_1m.png`; sculpt in `stop_a/03_head_sculpt_1m.png`.
- Rule: a head seen from 1 m needs its own triangle budget; brow, cheekbone, nose wings and both lip edges must exist in the mesh, before any normal map.
- Catch it earlier: STOP A, grey head from 1 m from all sides beside an accepted woman.

### F6. The hair is a ball
- Replaced by G7.
- Seen: `F06_hair_before.jpg`      Severity: high
- Cause: one smooth shell of revolution.
- Fix: `form.py`, hair section: outline tables `HZ/HX/HB/HF` (flat top, straight sides, widest at the jaw, full nape), surface split into 118 uneven clumps with furrows, rim turned in onto the skin.
- Proof: `F06_hair_after.jpg`; 720 triangles.
- Rule: draw the outline from the sprite's front, side and back first; the outline must show single curls, not a smooth line.
- Catch it earlier: STOP A, silhouette beside the sprite at equal height.

### F7. The headband is a patch on the forehead
- Seen: `F07_headband_before.jpg`      Severity: medium
- Cause: the band ended at the hair with cut corners.
- Fix: `form.py`, `Band`: closed ribbon of 21 sections right round the skull, 31 mm high, 4 mm off the skin.
- Proof: `F07_headband_after.jpg`.
- Rule: anything tied round a body part is a closed loop, also where hair or cloth hides it.
- Catch it earlier: STOP A, the head once without its hair.

### F8. The torc is a plastic ring, its bones are single matches
- Seen: `F08_torc_and_bones_before.jpg`      Severity: medium
- Cause: a round tube standing off the neck; few thick sticks.
- Fix: `form.py`, `Collar`: flat plate of 20 sections fitted to collar bones and shoulders, 4.5 to 7 mm off the skin; `Necklace`: 57 thin rods in three rows, laid on what is below them.
- Proof: `F08_torc_and_bones_after.jpg`. The hammering and wear are for the paint.
- Rule: metal worn on skin follows it with a gap under 8 mm all round.
- Catch it earlier: STOP A, close-up from the side and from above.

### F9, F10, F11. Feathers are big flat leaves (shoulder, forearm, hip)
- Replaced by G1, G2 and G6.
- Seen: `F09_shoulder_feathers_before.jpg`, `F10_forearm_feathers_before.jpg`, `F11_hip_pelt_before.jpg`      Severity: high
- Cause: few wide vanes of one shape in one layer.
- Fix: `form.py`, `strand()`: three-sided narrow plumes with random length, width, sway and lift, in layers over a dark under layer. Upper rows of the cape have closed roots (`root=True`); the forearm plumes stop before the bone knob.
- Proof: `F09_..._after.jpg`, `F10_..._after.jpg`, `F11_..._after.jpg`; all three in `stop_a/05_details.png`.
- Rule: at least two layers, no two neighbours of the same length, dark gaps visible from 3 m.
- Catch it earlier: STOP A, grey feathers beside the accepted model of the same family.

### F12. The thigh cords hang in the air, the side cloth is a flat sheet
- Replaced by G5 (side cloth only).
- Seen: `F12_thigh_cords_and_side_cloth_before.jpg`      Severity: medium
- Cause: thin loops not laid on the thigh; one sheet without a hem.
- Fix: `form.py`, `thighcord` and `wrapcord`: four round cords projected on the thigh, both edges sunk into the skin, ends hidden behind loin cloth and pelt; `Panel.L`: rounded flap with folds and a rolled hem (`Edging.L`).
- Proof: `F12_thigh_cords_and_side_cloth_after.jpg`.
- Rule: a cord on skin is placed by projection, and is looked at from behind too.
- Catch it earlier: STOP A, hip from four sides.

### F13. The loin cloth is a narrow board
- Seen: `F13_loin_cloth_before.jpg`      Severity: medium
- Cause: narrower than on the sprite and almost without folds.
- Fix: `form.py`, `Loin`: wider, folds that deepen towards a torn hem, 5.5 mm thick with a turned edge.
- Proof: `F13_loin_cloth_after.jpg`.
- Rule: a hanging cloth needs visible folds in grey and a thickness of at least 5 mm at the hem.
- Catch it earlier: STOP A, width of every cloth against the sprite.

### F14. The legs do not have the sprite's thickness
- Seen: `F14_legs_before.jpg`      Severity: medium
- Cause: limbs were never measured against the native bitmap.
- Fix: `anatomy.py`, `limb_fit()`; check: `limbs.py` with `sprite_limbs.json` (native bitmaps natfsta0 and natfsta2, 253 px tall, .70 cm per px).
- Proof: thigh +26 -> +8 to +9 %, knee +13 -> +4 %, calf -15 -> -2 to +6 %, ankle -16 to -19 -> -2 %, neck -29 -> -13 % (its edges are hidden by hair, torc and feathers on the sprite), left upper arm -11 % (one pixel is 8 %); `F14_legs_after.jpg`, `review/claude/gates/limbs.txt`.
- Rule: every limb within 10 % of the native bitmap, front and side; one pixel is .7 cm, so give the reading error with it.
- Catch it earlier: STOP A, the limb table.

### F15. The shield's tips are cut from a few corners
- Seen: `F15_shield_tips_before.jpg`      Severity: low
- Cause: too few points in the outline at both ends.
- Fix: `form.py`, shield outline: more points at the tips, fewer along the straight part; 2,302 triangles as before.
- Proof: `F15_shield_tips_after.jpg`. Size .42 x 1.47 m, sprite about .39 x 1.5 m: it looked narrow because it was held edge on.
- Rule: spend outline points where the curve is tightest.
- Catch it earlier: STOP A, the shield alone, seen square on.

### F16. The wrist ring is a wheel, the fingers are blunt
- Replaced by G2 and G9.
- Seen: `F16_wrist_and_fingers_before.jpg`      Severity: low
- Cause: ring wider than the wrist; fingertips with one flat end.
- Fix: `form.py` (ring, cuff), `skin_low.py` (fingertips).
- Proof: `F16_wrist_and_fingers_after.jpg`.
- Rule: hands and what they wear are looked at from 40 cm on both sides.
- Catch it earlier: STOP A, hand boards.

### F17. The waist cords sit too low
- Seen: `F17_waist_cords_before.jpg`      Severity: low
- Cause: height guessed; 5 to 7 cm below the sprite's.
- Fix: `form.py`, `Waist`: four cords from z .984 m in steps of 24.5 mm, 11.8 mm thick.
- Proof: `F17_waist_cords_after.jpg`.
- Rule: read the height of every belt off the native bitmap.
- Catch it earlier: STOP A, model beside the sprite at equal height.

### F18. Standing still, her arm twitches every three seconds
- Seen: Standing .0 to .3 s and 2.7 to 3.0 s; `F18_idle_arm_tic_before.jpg`      Severity: high
- Cause: every clip had to start in the raised guard, so Standing lowered the blade and raised it again in each loop.
- Fix: `motion.py`: the lowered blade is the common first and last pose; Attack, Cast, Hit and Death leave it and return to it (`go`, `back`).
- Proof: travel of the hand over the seam 9 -> .7 cm, speed .41 -> .01 m/s; `F18_idle_arm_tic_after.jpg`, `stop_a/film_Standing_front.jpg`.
- Rule: a stand clip has no gesture at its seam; the actions carry the way in and out.
- Catch it earlier: STOP A, the stand clip played twice in a row.

### F19. On the corpse the pelt and the cloth stand level in the air
- Seen: Death from .53 s and Dead; `F19_corpse_pelt_and_cloth_before.jpg`      Severity: high
- Cause: the front point of the pelt followed the first bones of the loin cloth, and their resting curve lay above the thighs. When I first bent it further, the under layer turned inside out: its two walls split the same quad along opposite diagonals.
- Fix: `motion.py`, `SINK=.080` lowers the resting curve and `settle()` stops it on the skin; `rig_mesh.py`, `pelt()`: the roots move with skin and belt, cloth share fades from the middle outwards, inner wall and outer wall share weights; `form.py`: the same diagonal on both walls of pelt and loin cloth.
- Proof: cloth over the groin, upper three of six bands, height above what is below it in the last frame 82, 99, 71 -> 56, 51, 56 mm; no open side in the pictures of Death 10 to 39; `F19_corpse_pelt_and_cloth_after.jpg`, `stop_a/film_Death_wide.jpg`.
- Rule: look at the corpse from the feet, both sides and above; no cloth, cord or feather may be level without something under it. Both walls of a sheet use the same diagonal.
- Catch it earlier: STOP A, Death and Dead in close-up at the hip.

### F20. Skin tears through the rear breast band at the armpit
- Replaced by G3: the cut-out described here is taken back.
- Seen: Death from frame 8 and Dead, left side; `F20_band_armpit_before.jpg`      Severity: medium
- Cause: the band ignored the arm bones (`noarms`), the skin below it did not; and the band ran through the fold where the arm begins.
- Fix: `rig_mesh.py`: skin below the band takes the band's weights; `form.py`, `Plate.Back`: the upper edge is cut out by 45 mm below the armpit.
- Proof: `F20_band_armpit_after.jpg`.
- Rule: skin under a stiff garment gets the garment's weights; test with the arm at its highest.
- Catch it earlier: STOP A, every garment edge in the clip that raises the arm most.

### F21. Skin pokes through the torc when she turns her head
- Seen: my own model, Attack .2 to .3 s and Hit; Astra's narrower ring stood clear of the neck      Severity: medium
- Cause: mine. The new torc lies close to the skin, and the skin under it still turned with the neck.
- Fix: `rig_mesh.py`: skin within 12 mm of the torc follows the chest like the torc, fading out at 36 mm.
- Proof: `F21_skin_through_torc_after.jpg`.
- Rule: after making a piece fit closer, run it through every clip again.
- Catch it earlier: close-up of the neck in Attack, Hit, Cast and Death.

## Second part: the lead's corrections after STOP A

"Before" in the G pictures is the model of STOP A, so most of these faults are mine.

### G1. The feathers read as folded metal spikes (shoulder)
- Seen: `G01_shoulder_plumes_before.jpg`      Severity: high
- Cause: mine, F9 to F11. Three-sided narrow strands with a hard ridge; many thin ones instead of few broad ones.
- Fix: `plumes.py`, `vane()`: broad plume with a round tip and a soft bulge; `form.py`, `Cap`: five rows laid like shingles, each root under the row above, places staggered by half a plume.
- Proof: `G01_shoulder_plumes_after.jpg`, `stop_a2/07_beside_mm6_natm.png`.
- Rule: a feather is a surface, not a blade. Put the piece beside the accepted model of the same family before going on.
- Catch it earlier: the first grey picture of the piece, beside `mm6_natm`.

### G2. Forearm feathers are spikes, the wrist ring floats
- Seen: `G02_forearm_plumes_and_ring_before.jpg`      Severity: high
- Cause: the same strands; the ring was centred on the bone and not on the wrist's skin.
- Fix: `form.py`: plumes from the wrist upwards, ending before the elbow (u at most .198); ring fitted round the real cross-section of the wrist.
- Proof: `G02_forearm_plumes_and_ring_after.jpg`.
- Rule: a ring is centred on the skin it lies on.
- Catch it earlier: hand close-up from six sides.

### G3. The breast band is cut open at the armpit
- Seen: `G03_band_at_the_armpit_before.jpg`      Severity: high
- Cause: mine, F20. I cured skin tearing through the band by cutting the band away. That traded coverage for a cleaner mesh.
- Fix: `form.py`, `Plate.Back`: band closed all round at the old height, cups on the ribs and running into the band; `rig_mesh.py`: the skin below it carries the band's weights, so nothing tears through.
- Proof: `G03_band_at_the_armpit_after.jpg`; `gates/bare_skin.txt`.
- Rule: coverage is never the price of a repair. `bare.py` counts the uncovered skin before and after in every clip.
- Catch it earlier: run `bare.py` after every change of a garment.

### G4. The hip lining has a jagged edge
- Seen: `G04_hip_lining_before.jpg`      Severity: high
- Cause: the lining was chosen by whole triangles of the skin; I left the edge for the paint.
- Fix: `rig_mesh.py`: the skin is cut along a smooth line (`shorts_edge`), higher behind than in front.
- Proof: `G04_hip_lining_after.jpg`, `stop_a2/08_corpse.png`.
- Rule: a border between skin and cloth is an edge in the mesh.
- Catch it earlier: hip from below and behind in grey, corpse included.

### G5. The side cloth is a flat sheet with a drawn outline
- Seen: `G05_side_cloth_before.jpg`      Severity: medium
- Cause: mine, F12. One layer with a separate hem laid on its edge.
- Fix: `form.py`, `Panel.L`: draped cloth with folds, a back of its own and a rolled lower edge that hangs free; the separate hem is gone.
- Proof: `G05_side_cloth_after.jpg`.
- Rule: cloth gets its thickness from two walls, not from a rim.
- Catch it earlier: view along the edge of every cloth.

### G6. The pelt is an even fringe
- Seen: `G06_pelt_before.jpg`      Severity: medium
- Cause: mine, F11.
- Fix: `form.py`, `HipFur`: 15 + 15 large tufts, longest in the middle behind; `rig_mesh.py`: neighbouring tufts share part of their weights, which also closes the see-through specks at their roots.
- Proof: `G06_pelt_after.jpg`; see-through 10 -> 2 rays per million.
- Rule: few large shapes first, small ones belong to the paint.
- Catch it earlier: the sprite from behind at equal height.

### G7. Narrow face, hair like a hood with a saw-tooth edge
- Seen: `G07_face_outline_and_hair_before.jpg`      Severity: high
- Cause: mine, F6. The rim of the hair stood in front of the temples; clumps of one size gave regular teeth.
- Fix: `face_data.py`, `head.py`: outline wider, sculpt kept; `form.py`, `reduce_hair.py`: hair begins further back at the temples, one mass with uneven curls, ears below it, no bare strip above the headband.
- Proof: `G07_face_outline_and_hair_after.jpg`, `stop_a2/02_head_1m.png`.
- Rule: judge a face by its outline at play size too, not only by its features.
- Catch it earlier: head from the front beside the native bitmap, both 300 px high.

### G8. The shield hides the face in the wind-up
- Seen: `G08_shield_clear_of_the_face_before.jpg`; frames 6 to 11 of Attack hid 71, 99, 68, 62, 96 and 25 % of the face, Hit up to 7 %      Severity: high
- Cause: mine, F2. I judged the film from the front, not the victim's eye.
- Fix: `motion.py`, keys of the shield hand in Attack and Hit: it goes out to the left and lower.
- Proof: `face_free.py`: hidden in no frame of either clip; `stop_a2/film_attack_eye.jpg`, `film_Hit_front.jpg`.
- Rule: measure what the victim sees, frame by frame.
- Catch it earlier: `face_free.py` after every change of the shield arm.

### G9. Pointed fingertips
- Seen: `G09_fingers_before.jpg`      Severity: low
- Cause: the last ring of each finger closed in one point and followed the wrong joint.
- Fix: `skin_low.py`: round ends; `rig_mesh.py`: weights placed at the real joints; the left little finger bends less, which closes a fold at its knuckle.
- Proof: `G09_fingers_after.jpg`, `stop_a2/04_hands.png`.
- Rule: hands get their own close-up, open and closed.
- Catch it earlier: hands board from six sides.

### G10. Shoulders, arms, fists and bust stand too low
- Seen: `G10_shoulder_arm_and_bust_height_before.jpg`, `stop_a2/09_heights_beside_original.png`      Severity: high
- Cause: old, but missed by me at STOP A; found only after the coordinator asked for lengths. `lengthen()` pressed the zone between waist and neck down by 2 to 3 % of body height. The arm as a whole was not too long; the upper arm was too short and the forearm too long.
- Fix: `anatomy.py`, `lengthen()`: shoulders, arms and bust +4 cm, elbow lower between shoulder and wrist; all garments go through the same function.
- Proof (sprite / STOP A / now, % of body height): wrist 54.0 / 51.6 / 53.7; fingertips 43.6 / 40.8 / 42.7; lower edge of the cups 70 / 67.5 / 69.7; shoulder top 82.5 / 80 / 82.5. All heights within 1.2, tolerance 1.5; `gates/limbs.txt`. The accepted blow stays: blade tip within 3.2 cm of STOP A on every frame, frames 13 to 21 now 13.8, 14.8, 16.0, 9.4, 6.2, 3.8, 4.1, 2.4, 1.6 m/s, hit .543 s.
- Rule: a limb table holds thickness and height. Thickness alone passed this fault.
- Catch it earlier: heights of all joints against the native bitmap before the first garment.

### G11. Bone rods stick out, cups stand off the body
- Seen: `G11_bone_rods_and_cups_before.jpg`      Severity: medium
- Cause: rods laid out before the bust was raised; cups with one offset all over.
- Fix: `form.py`: short strung rods in three rows laid on the finished body, closed at both ends; cups .95 cm off the ribs at the rim.
- Proof: `G11_bone_rods_and_cups_after.jpg`.
- Rule: hanging pieces are laid out last, on the final body.
- Catch it earlier: chest in profile.

### G12. The shield runs through the floor in the sprint
- Seen: Sprint, lowest point 11 mm below the floor (`gates/contact_summary.txt`)      Severity: medium
- Cause: mine. The leaf was hung 3.8 cm lower on the arm (G10) and only Attack was checked for it. My first repair, a higher hand, did nothing: the leaf stands across the forearm, so a higher hand makes it steeper and its foot goes down again.
- Fix: `motion.py`: in Sprint the hand is 4.5 cm lower and 4 cm further forward, so that the leaf lies flatter.
- Proof: lowest point of the shield 62 mm above the floor; Attack 40, Jog 87, Walk2 116 mm; `stop_a2/film_Sprint_left.jpg`.
- Rule: after changing a prop, read its lowest point in every clip, not in the one being worked on.
- Catch it earlier: the line `floor body blade shield` that motion.py prints for each clip.

## STOP A3 (grey, 26 December 2026): six corrections of the lead and what the longer gear broke

### H1. Bone blade too short
- Seen: `H01_blade_length_before.jpg`; tip at 29 % of body height, sprite 23 %      Severity: medium
- Cause: the length was taken from the old model, not from the native bitmap.
- Fix: `form.py`, `skel.py` (BladeTip), `motion.py` (`STRIKE`, `edge()`): the added length lies beyond the accepted point of contact, so the cut stays the same.
- Proof: tip 22.9 %; hit .543 s of .933 s, clip lengths unchanged; `H01_blade_length_after.jpg`.
- Rule: measure hand-held things against the bitmap in the first limb table.
- Catch it earlier: `09_heights_beside_original.png`.

### H2. Shield too short, and the full length ran into floor and foot
- Seen: `H02_shield_length_before.jpg`; after lengthening 86 mm under the floor in Attack, 57 Sprint, 44 Death, 40 Jog, 15 Walk2; then the lower point went through the left foot on Attack frame 26 and through a leg on two Sprint frames      Severity: high
- Cause: mine. My first solver only knew the floor. I had already counted the gates as passed from their exit code; the table of contacts (425 crossings on one frame) showed the foot.
- Fix: `motion.py`, `shield_clear()`: smallest smooth change of the hand that keeps the leaf 34 mm off the floor and 16 mm off legs and side cloth; new hand keys in Attack and Death, wrist turned 13 degrees in Sprint. The shield itself is as on the sprite.
- Proof: 10.9 to 84.4 % of body height in Standing; `gates/contact.csv`; `film_attack_left.jpg`, `film_Sprint_left.jpg`; face hidden in no frame (`gates/face_free.txt`).
- Rule: a prop that grows is checked against floor AND own body, frame by frame; read the numbers, not the exit code.
- Catch it earlier: columns `shield_x` and `blade_x` of `contact.csv` must be 0.

### H3. Hair closes round the face like a hood, crown angular
- Seen: `H03_hair_before.jpg`      Severity: high
- Cause: the rim was one smooth ring; the crown was reduced to a few flat faces.
- Fix: `form.py`: curl clumps of different size over headband and temples, rounder crown profile, 939 triangles.
- Proof: `H03_hair_after.jpg`, `stop_a3/02_head_1m.png`.
- Rule: an edge of hair is never one line.
- Catch it earlier: head from the front and 35 degrees, grey, at one metre.

### H4. Hip pelt like rows of petals, dark hole under the belt
- Seen: `H04_hip_pelt_before.jpg`      Severity: high
- Cause: I used the vane of the shoulder feathers for fur as well.
- Fix: `plumes.py`, `lock()`: bent pointed strand of 17 triangles; `form.py`: 86 strands of unequal length in three layers that run together, longest at the front middle; layers under them in the colour of the fur.
- Proof: `H04_hip_pelt_after.jpg`.
- Rule: fur and feathers need different basic shapes, not only different paint.
- Catch it earlier: the two materials side by side in grey.

### H5. Forearm feathers are a narrow sleeve
- Seen: `H05_forearm_feathers_before.jpg`      Severity: medium
- Fix: `form.py`: 40 vanes in four rows, 52 to 67 % of body height, some standing off.
- Proof: `H05_forearm_feathers_after.jpg`.
- Rule: width of a bunch is read off the sprite like a limb.
- Catch it earlier: limb table with the garment on.

### H6. Cloth and pelt of the corpse hang in the air
- Seen: `H06_corpse_before.jpg`      Severity: high
- Cause: the cloth bones were posed by hand; the pelt was stiff on the pelvis.
- Fix: `fallen.py` (new): the front cloth falls in a small cloth simulation with body, floor and shield from .50 s on; the pelt has ten joints of its own (`B_Pelt1` to `B_Pelt10`, 86 joints in all) that lay the strands on body and floor.
- Proof: cloth 5 to 22 mm above what it lies on, last speed 2 mm/s; hip skin visible in Dead 2,699 -> 1,324 pixels on average; `H06_corpse_after.jpg`, `stop_a3/08_corpse.png`.
- Rule: whatever hangs is dropped, not posed.
- Catch it earlier: the corpse from nine sides.

### H7. Triangles nobody can see
- Seen: 953 of 12,841 triangles are hidden in every frame of every clip      Severity: low
- Fix: `hidden.py`, `drop_hidden.py`: removed after rigging, so that the new strands fit the budget (11,888).
- Proof: see-through check and holes on all frames unchanged.
- Rule: count what is hidden before thinning what is seen.
- Catch it earlier: `hidden.py` once before the budget is discussed.

## Painting round, 27 December (P = paint)

Before = the painted state of 26 December, 17:39 (`work/chain_before/`), except P5 (before = 14:24 on the 27th). Pictures:
`review/claude/fixes/P0<n>_*`. Rebuild: `scripts/chain.sh bake`; after a change of `paint_tune.json` only `compose.py`, `export.py`, `candidate.sh`.

### P1. Black blotches between the feathers, fur like carved leaves
- Seen: `P01_feathers_and_fur_blotches_before.jpg`      Severity: high
- Cause: three darkenings on top of each other. The pictures already carry the shade in the gaps; `compose.py` multiplied the baked occlusion over it, and the baked relief of the sculpt shaded it a third time. Where sculpt and game mesh do not lie on each other, the occlusion is black on an open face.
- Fix: `compose.py`: occlusion is taken back where a picture saw the texel (`ao_seen`, `ao_max` per material), baked relief of fur .25 and feathers .5 (`bump`).
- Proof: `P01_feathers_and_fur_blotches_after.jpg`.
- Rule: where a painted picture covers a texel, baked occlusion counts at most 35 % on overlapping pieces.
- Catch it earlier: base colour without light beside the painted picture, before the first grade.

### P2. Bumps are lit from below
- Seen: every normal map; numbers, not a picture      Severity: high
- Cause: `bake.py`, `frame()`: bitangent along +v, so green ran down the image. The offline renderer had the same sign, so nothing looked wrong.
- Fix: sign turned in `bake.py` and in `other.py`, all three atlases baked again.
- Proof: the game's shader (`game/shaders/fs_model.sc`) builds the bitangent for green = up; game pictures `stop_b/13b_game_day_close.png`.
- Rule: compare the sign with the shader of the game, never with the own renderer (lesson 13).
- Catch it earlier: one known bump in the game before the first bake.

### P3. The knob of the blade is grey-green and lit from the wrong side
- Seen: `P03_knob_and_cuff_before.jpg`      Severity: medium
- Cause: `uv.py` and `export_clay.py` made its round normals from a fixed centre (0, .206, .067); the knob had since moved to (0, .169, .067). Normals up to 70.7 degrees off.
- Fix: centre taken from the vertices of the knob.
- Proof: `P03_knob_and_cuff_after.jpg`.
- Rule: no fixed coordinates of a part that another script may move.
- Catch it earlier: angle between vertex normal and face normal per part, limit 40 degrees.

### P4. Parts that no picture saw are smeared
- Seen: red areas of `scripts/seen.py`; cape, cuff, pelt, cord tops, breast piece      Severity: high
- Cause: `psets.py` painted these parts from four sides at eye height only. Overlapping pieces show their flanks and tops from between and above.
- Fix: 21 oblique views (`EXTRA` in `psets.py`, `codex_more.sh`) and two new sets for the soft layers under fur and feathers (`under`, `down`, 8 pictures). A part takes its colour only from its own set (`OWN` in `merge.py`).
- Proof: 100 painted pictures (71 before). Share of the texels seen well: cords .36 -> .63, breast piece .55 -> .70, side cloth .92 -> .98; what is still unseen lies almost only on faces that others cover.
- Rule: overlapping pieces need the four corner views and one from above in addition to front, sides and back.
- Catch it earlier: `seen.py` directly after the first projection.

### P5. One feather, the ends of the fur and half of the side cloth are blurred although a picture saw them
- Seen: `P05_low_density_before.jpg`      Severity: high
- Cause: `uv_atlas.py` (this project's copy) gave a chart full density only if 30 % of it was open, and 40 % of the density otherwise. The openness was a mean over six frames without fall and corpse. So 1,149 cm2 of clearly open surface lay on about 300 px per metre. The median hid it.
- Fix: `exposure_uv.py` (the most open pose counts, fall and corpse included); full density from 30 % open surface on (cloth and skin from 8 %), feathers and tufts open on 8 to 30 % three quarters, really hidden charts a fifth; `Lining`, `Armour` and `Back` no longer pull down the skin of the same chart; margin 1.6 px.
- Proof: open surface below 450 px per metre 1,149 -> 210 cm2 (mostly the soft layers, on purpose), side cloth 412 -> about 1,000 px per metre, body median (open surface without plumes) 1,014 -> 1,012; `P05_low_density_after.jpg`.
- Rule: besides the median give the open surface below half of the median, in cm2.
- Catch it earlier: this number in `freeze.py`, before anything is painted.

### P6. Bone rods look like silver, breast piece flat without its stitched rim
- Seen: `P02_breast_piece_and_rods_before.jpg`      Severity: medium
- Cause: rods: grey target and too much shine; hide and rim, probably: the step `even` flattened the paint, and the contrast of the pictures was lost when they were taken down to the atlas.
- Fix: `paint_tune.json`: own targets, shine .12, `even` 0, fine marks of the picture brought back (`sharp`).
- Proof: `P02_breast_piece_and_rods_after.jpg`.
- Rule: `even` only for skin; never for a material that lives from its marks.
- Catch it earlier: board of each painted picture beside the finished part.

### P7. In the game everything pale is too pale
- Seen: first game pictures of 15:30, numbers below      Severity: high
- Cause: graded in the own renderer. In the game feathers were 3.3 times, straps 2.8, hair 1.9, pelt 1.9, belly 2.5 times as bright as the original sprite in the same light. The plumes were all of one grey.
- Fix: targets in `paint_tune.json` for skin, hair, feathers, fur, straps, cords, cloth, bone and eyes; one tone per feather and tuft (`vary`, `compose.py`).
- Proof: by day feathers 2.2, straps 1.7, hair 1.4, pelt 1.5, belly 2.1, face 1.1; in the dungeon 1.7, 1.2, 1.1, 1.2, 2.0, .9. Skin of thigh and belly against mm6_natm, base colour: 1.63 and 1.38 -> 1.36 and 1.15.
- Rule: grade against the original sprite in the game, day and dungeon, before the first board is made (lesson 8).
- Catch it earlier: `game.py looks_day sprite_day looks_dark sprite_dark` and `game_colour.py` right after the first chain.

### P8. Light, staring eyes
- Seen: `P04_eyes_and_hair_before.jpg`      Severity: medium
- Cause: iris grey-brown and white too light for the dark skin.
- Fix: `paint_tune.json`, `eye`.
- Proof: `P04_eyes_and_hair_after.jpg`, face picture in `stop_b/13b_game_day_close.png`.
- Rule: judge the white of the eye in the game against the skin beside it, not against white (no limit measured).
- Catch it earlier: head at 62 units in the game.

### P9. A wrinkled scar on top of the smooth left shoulder, and two greys of feathers
- Seen: `stop_b/01`, first version of 15:38, back view      Severity: medium
- Cause: `merge.py` fills what no picture saw with fine marks of the sharpest patch of the same material; for skin that patch was a wrinkled joint. The pictures of the forearm feathers are darker than those of the shoulder, and one grade for both kept the difference.
- Fix: `merge.py`: these marks at a fifth of their strength on skin; `compose.py`: forearm feathers brought to the median of the shoulder feathers.
- Proof: `stop_b/01_head_eight_sides_1m.png`, `stop_b/05_materials_1m_beside_mm6_dwa1.png`.
- Rule: never fill skin from a joint.
- Catch it earlier: look at the shoulders from behind and above.

## After STOP B, 27 December (Q): the lead's seven corrections

Before = STOP B (`work/stop_b_keep/`). Pictures `review/claude/fixes/Q0<n>_*_{before,after}.jpg`, all on one board: `review/claude/stop_b2/00_before_after.png`.

### Q1. Feathers brown-grey with black dots along the edges
- Seen: `Q01_feathers_before.jpg`      Severity: high (requirement of the user: like mm6_natm)
- Cause: the feathers were painted from views of the whole cape. In the gaps the projection had nothing and filled in dark ground colour. Two materials of picture and two shadows on top gave shoulder and forearm different greys.
- Fix: `plumes.py`, `form.py`: narrower flat vanes with their own coordinates (86 on the shoulder, 69 on the forearm); `plume_sheets.py`, `codex_plumes.sh`: single feathers painted flat; `plume_paint.py`: every texel takes the colour of its own place on such a feather. Nothing is projected, so nothing can be missing.
- Proof: base colour 146 142 152 (side) and 144 140 150 (back), forearm 150 145 154, cape of mm6_natm 140 136 145 (`feather_tone.py`); `Q01_feathers_after.jpg`.
- Rule: small overlapping pieces get their paint by their own coordinates, never by projection of the whole.
- Catch it earlier: base colour without light, 1 m, right after the first chain.

### Q2. Hip pelt like carved leaves under a cloudy layer
- Seen: `Q02_hip_pelt_before.jpg`      Severity: medium
- Cause: as Q1; wide locks with one end.
- Fix: 94 narrower locks with split ends, painted single locks, fine hairs along the lock (`hairs()` in `plume_paint.py`), greyer grade.
- Proof: `Q02_hip_pelt_after.jpg`.
- Rule: added hairs are one to two texels wide. At four texels they look like satin.
- Catch it earlier: width of a hair in texels = density times its width in metres, before the first render.

### Q3. Hair with two lumps at the cheek
- Seen: `Q03_hair_before.jpg`      Severity: low
- Cause: side curls of the same height as the bumps of the mass, down to the jaw.
- Fix: `form.py`: lower, broader bumps, side curls only above the ear.
- Proof: `Q03_hair_after.jpg`. The crown is still a little flat.
- Rule: a curl at the outline of the face is seen as a lump.
- Catch it earlier: grey head from -35 and 35 degrees.

### Q4. The blade floats beside the forearm, root cut square, near white
- Seen: `Q04_blade_before.jpg`      Severity: high
- Cause: blade and feathers were built independently of each other; the ring only touched the arm.
- Fix: `form.py`: middle line of the blade follows the feathers, `press()` lays them flat under it, the ring is a hull round arm and blade, the root runs round into a pear-shaped knob; ivory in `paint_tune.json`.
- Proof: `Q04_blade_after.jpg`. Against native 0 (`sprite_fit.py`): length 55.1 cm (sprite 54.7), tip at 22.9 % of the height (22.9), bow 2.4 cm (3.0); side view against native 2: bow 1.0 cm (0.9), widths 5.1 to 0.7 cm (5.1 to 1.9).
- Rule: what is held is built from the surface that holds it.
- Catch it earlier: smallest distance between blade and feathers in Standing.

### Q5. Side cloth leaves the outer half of the left thigh bare
- Seen: `Q05_side_cloth_before.jpg`      Severity: medium
- Cause: hem read from the side view only.
- Fix: `form.py`: hem from native 0, cloth reaches further round to the front.
- Proof: seen from the front the cloth starts 8.4 cm from the middle at half of the body height (13.3 before), 15.2 at 44 % (19.8 before). Bare skin of the hip is lower in every clip on average (`stop_b2/gates/bare_skin.txt`).
- Rule: measure a hem in the front view too.
- Catch it earlier: `sprite_fit.py`.

### Q6. Wide eyes, olive collar, smooth upper part of the grip
- Seen: `Q06_eyes_collar_grip_before.jpg`      Severity: low
- Cause: upper lid above the iris; gold graded too green; the grip had no picture from above.
- Fix: `anatomy.py` `lid_move`, `paint_tune.json` gold, four more pictures of the straps with the winding all the way round.
- Proof: `Q06_eyes_collar_grip_after.jpg`.
- Rule: the lid covers the top of the iris.
- Catch it earlier: face at 1 m.

### Q7. contact.py ends with 1 although nothing is wrong
- Seen: `stop_b/gates/contact_log.txt`      Severity: medium
- Cause: it forbade the side cloth to touch the pelt it is sewn under.
- Fix: exactly the points of the two upper rows of `Panel.L` are exempt, by name; the rest of the cloth is still tested. Depth in mm for grip, right upper arm, side cloth and loin cloth.
- Proof: 0 faults in 460 frames. The first run with the rule for the rest found 39 real crossings of the pelt in Jog, Sprint and Death; they are cured by more air under the pelt.
- Rule: exempt points by name, never a whole part.
- Catch it earlier: run the gate on the grey model.

### Q8. Vanes and locks can be looked through from below (my own fault of this round)
- Seen: `see_through.txt`: 4,958 of 4.31 million rays against 14 at STOP B, although every gate ended with 0      Severity: medium
- Cause: to save triangles the underside of a feather ran from the root straight to the third section and left out the widest one; the points of a lock had their split at another place below than above.
- Fix: `plumes.py`: the underside starts at the widest section, the split lies on the ridge. `undersides_fix.py` carried this once into the frozen files, without new faces or UVs.
- Proof: 1,301 rays (0.03 %), about half of them at the waist where the roots of the pelt begin.
- Rule: `see_through.py` reports, it does not fail. Compare its number with the last stop.
- Catch it earlier: run it on the grey model, before the UVs are frozen.

## Last round, 27 December (Q9 on): `review/final/merged_1.md` and the lead's four points

Pictures: `review/claude/final/`, before and after of the High points in `00_before_after.png`. Gates: `review/claude/final/gates/`.

### Q9. Calf inside the thigh in the gaits and in the fall
- Seen: merged_1, 1 and 4      Severity: high
- Cause: the legs of the gaits were set by hand; the knee closed to 30 degrees, and the toes hung in the swing.
- Fix: `motion.py`, class `Legs`: turns of hips, legs and trunk of `mm6_bar1` on her own bone lengths (walk, run, sprint); `apart()` keeps heel and thigh apart in Death.
- Proof: smallest knee angle 113 (walk), 85 (run), 86 (sprint), 56 (fall) degrees; toes at least 29 mm up in the swing, sole never under the floor. New strides 1.48, 2.65, 3.41 in the rows patch.
- Rule: a gait comes from an accepted model of the same build. Below about 50 degrees calf and thigh share one place.
- Catch it earlier: print the knee angle of every frame before the first film.

### Q10. Attack: no guard in the lift, jerky lunge, hurried shield at the end
- Seen: merged_1, 2, 5, 6      Severity: high
- Cause: the shield hung at the side until the cut; the hips had three separate pushes; the shield arm came back in four frames.
- Fix: shield before the body at keys 4 to 12 as in `natfatb0`, opening at 13; hips on one curve through three places up to key 14 and on the accepted way from key 15; shield arm out of the stand and back in one eased turn (`SHIELDARM`).
- Proof: blade point 4 mm from its accepted path at the hit (.543 s) and at most 14 mm in keys 3 to 20; the hips never deeper than before; shield clear of the body in all frames, 18 mm above the floor or more.
- Rule: solve the arm after the hips, and let the hips keep the accepted way around the hit.
- Catch it earlier: print the step of hips and shield hand per frame.

### Q11. Hit: second half did not show the blow
- Seen: merged_1, 3      Severity: high
- Fix: recoil, duck, blade across the brow, then down, after `natfwid0`.
- Proof: `03_hit_beside_native.png`.
- Rule: lay the clip beside the native frames at the same moments.
- Catch it earlier: the same board in grey.

### Q12. Sword arm through the breast piece after the cut (up to 44 mm)
- Seen: `contact.py`, Rupper, Attack 19 to 23      Severity: medium
- Cause: the arm crosses the chest; turning chest or arm moves the blade.
- Fix: `chest_joint.py`: a helper joint `B_ChestPlate.R` presses the outer corner of the cup, with skin and lining, in by up to 34 mm in keys 18 to 24. The band goes no further in than the skin under it.
- Proof: 0 crossings in all frames, 3 mm of air at the closest key. Blade, arm and hit unchanged.
- Rule: move the soft part, not the weapon arm. Weights at most .49, or the cover check counts the skin for another joint.
- Catch it earlier: run `contact.py` with depths on the first grey attack.

### Q13. Feathers and pelt seen through from behind and below
- Seen: `see_through.py`, 1,301 rays at STOP B2      Severity: medium
- Cause: undersides at the roots had been taken off as never seen; root ends and the split of a lock were open.
- Fix: all of them put back on trial, then chosen by the pixels they cover over all frames and 38 directions (`finish_faces.py`): 689 added, 640 that never show taken off, 12,000 in all. Paint and UVs untouched (`work/frozen/edit.npz`, read by `export.py`). 655 hidden backs of the shield and 36 of the blade off (`gear_faces.py`).
- Proof: numbers in the table of HANDOFF.md.
- Rule: hidden is what has no pixel in any frame. A ray test from the outside alone is not enough.
- Catch it earlier: ray count after every change of the triangle list.

### Q14. Slit at the rear edge of the hip lining, seen from below in the fall
- Seen: reviewer 3, R3-1, Death key 17      Severity: high
- Fix: `last_shape.py`: rear edge raised under the belt, with the weights of the belt, and drawn in 9 mm behind it (raised only, it stood in front of the belt from inside and let 46 rays through).
- Proof: `work/tmp/slit3.py`, three directions around the reviewer's camera: no ray through the edge at Death key 17; one ray at key 16.
- Rule: a lining ends under the next garment and moves with it.
- Catch it earlier: look from below in the fall.

### Q15. Cover grew by the closer pelt and the new armpit (my own fault of this round)
- Seen: `cover.py` (new: old and new shape in the same clips, 16 directions, six from below)      Severity: high (requirement)
- Cause: closer and shorter locks and the deeper waist showed more belly between belt and pelt; the back band was raised with its lower edge; after the armpit weights were spread, skin came through the upper edge of the band (Sprint 4, Cast 25), and in the Attack the hidden skin under the cup stood out through the pressed cup, because the helper joint of Q12 left out the pieces named `Armour` and `Back`.
- Fix: `last_shape.py`: roots of the front locks up by 13 mm, upper edge of the band up by 11 mm on her right, lower edges of band and cups down by 5 mm, covered skin on her right drawn in by up to 12 mm (`under_in`; done on her left too it opened a gap between band and armpit, seen only in the picture). `chest_joint.py`: the skin under the cup moves with it.
- Proof: `gates/cover.txt`: less bare hip and breast than at STOP B2 in every clip, from above and from below; largest growth of a single frame 15 pixels of about 550 (Death 14, before the last repair 314).
- Rule: compare cover on the same poses; a new clip hides or feigns a change of the garment. A number that grows is a place: paint the pixels red and look, the first two guesses were wrong.
- Catch it earlier: run it after every change of the shape file or of the weights.

### Q16. Pelt like folded strips
- Seen: merged_1, 13, reviewer 3 R3-2      Severity: medium
- Cause: broad light and dark of the painted lock, hairs as long as the lock.
- Fix: `plume_paint.py`, `pelt()`: hairs 2 to 3 texels wide and 12 to 20 long, bent, dark gaps, darker roots; only the hue comes from the picture. Normals of the pelt follow the hip.
- Proof: `04_game_day.png`, `mm6_natm` stands at the right edge.
- Rule: think in texels. A lock is 25 texels wide, so more than ten hairs across it turn into grey.
- Catch it earlier: the flat atlas at four times beside the render.

### Q17. Smaller points of the review
- Feet and ankles wider, cords laid round the new ankle and closed at the back (measured from outside in, because of the heel bone), upper arms slimmer, cuff fanned to the ring, waist deeper, armpit weights spread (longest stretched edge 4.2 to 2.65 times), blunt finger ends, 19 top rods of the necklace carried into the collar. All in `last_shape.py` and `last_shape.json`.
- Rule: moves of points keep the paint. Prefer them to a new layout.

### Q18. Holes, lost belt and broken cords in the far levels
- Seen: lead; first run here 23,570 rays on LOD1      Severity: high
- Cause: feathers without undersides, garments collapsed together, thin bands collapsed to spikes, triangles laid across two paint islands, skin of the coarse body standing through the garment above it.
- Fix: `levels.py`, `levels.json`: every piece has its own share with its hidden faces; feathers are laid new on their own points (`plumes`), belt and cords as closed bands (`rings`); skin goes in and garments go out by a little per level (`Air`); a triangle that crosses a paint seam is laid new inside one island (`Atlas.fit`); undersides and linings have the outline of the top and lie .4 mm behind it, chosen by ray count.
- Proof: `gates/see_through_LOD0.txt` to `LOD3.txt`, board `05_levels.png`.
- Rule: count rays per level before looking at pictures. An underside wider than its top shows its own back; one exactly on it makes the ray tool miss the front.
- Catch it earlier: as the rule says. The script sets one OpenMP thread before it forks its workers, or they wait for each other for ever.

### Q19. Back band half gone on LOD3, belt cut by the skin (my own fault of this round)
- Seen: far levels painted by part (`work/tmp/lodpic.py`)      Severity: high (requirement)
- Cause: 16 triangles were too few for the band, the reduction dropped its lower half; garments shrink to the inside of their outline; a flat triangle of skin cuts through the belt.
- Fix: `levels.py`, `levels.json`: 34 triangles for the band, garments and locks a few percent larger per level (`taller`, `longer`), `clear()` pushes band, cups and belt out of the skin of the same level.
- Proof: `gates/cover_lods.txt`: visible cloth against skin, per frame and per single picture.
- Rule: a sum over all directions hides a lost piece, gains on the other side pay for it. Judge every direction, and look at the levels painted by part.
- Catch it earlier: that picture straight after the first reduction.

### Q20. Blade through the hair in Hit when the head is turned (my own fault of this round)
- Seen: `turn.py`, Hit at .37 and .40 s, head 25 degrees to the blade, 64 crossings      Severity: medium
- Cause: the new sweep across the brow (Q11) left 15 mm to the hair with the head straight and none with it turned.
- Fix: `motion.py`, `HITO`: elbow 8 degrees more open while the blade crosses the brow. 38 mm of air at the worst corner.
- Proof: `gates/corners.csv`, 0 crossings.
- Rule: the head turns to the player in every living clip but the fall. Check a new clip with the head at the four corners, not only straight.
- Catch it earlier: run `turn.py` on the grey clip.

### Q21. `chest_joint.py` run twice changed the weights (my own fault of this round)
- Seen: compare of the rig before and after      Severity: low (caught before the build)
- Cause: it said it could be run again; each pass took a weak weight off 30 points.
- Fix: it refuses a rig that has the joint. Order: `last_shape.py`, `motion.py`, `chest_joint.py`, `export_clay.py`.
- Rule: compare the arrays before and after a step that should not change them.
- Catch it earlier: the same compare the first time a step is run again.

## Kept

- Posture, skin tone, proportions of legs, trunk and head, hands with separate fingers and nails.
- The outfit read off the sprite and the three verified palettes.
- The cut around the hit, the hit moment and the reach (the wind-up, the gaits and their step lengths changed in the last round, Q9 and Q10).
- The plain breast piece as one shell with a rim, and the bone blade.
- Rig of 76 joints (86 with the ten of the pelt, 87 with the helper joint of the breast piece) with three roll joints per forearm, sockets, and the loin cloth on eleven bones.
