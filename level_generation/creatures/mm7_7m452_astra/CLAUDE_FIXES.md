# mm7_7m452 (goblin man with the billhook): what the Claude worker found and fixed

State: STOP A2 of the Claude round (attack, all clips, grey shape, the lead's eleven corrections = F22 to F33; where they give newer numbers than F1 to F21, they are right). Texture faults follow at STOP B. Pictures: `review/claude/fixes/<name>_before.jpg` and `_after.jpg`; films: `review/claude/films/`; scripts: `scripts/claude/`.
Units: H/s = body heights per second; frames at 30 per second; "native" = the raw bitmaps in `../mm7_7m452/native/`, 0.917 cm per pixel. "Probably" marks a cause that I did not prove.

## The attack

### F1. The blow has a weak wind-up: the shaft stays steep above the head
- Seen: Attack 0.30–0.68 s, front, side, above; `attack_windup_before.jpg`      Severity: high
- Cause: `scripts/motion.py` places the weapon by hand-set keys. Pelvis and chest turn only 27° and 51° away; the shaft stays 42–69° above level, so the hook does pass 0.31 m behind the middle of the body, but at 2.2 m height, over the crown. From the front that reads as a raised pole.
- Fix: new blow from a library donor (two-handed axe hew, motion capture), solved on the own body by `scripts/claude/attack.py ax1`. The shaft lies fixed in the donor's upper hand, both hands are solved onto the wood, time warp, step, lean and shift are in `attack.json`. Clip 1.60 s and hit 0.80 s unchanged. Three donors were filmed on this body side by side (`attack_three_donors.mp4`): axe hew, second axe blow, long sword.
- Proof: pelvis turns 54° and chest 85° away before the blow (0.60 s, before: 27° and 51°); the hook drops behind the back to 1.08 m height and 0.49 m behind the middle of the body (0.47 s; before 0.31 m at 2.2 m height). Peaks in turn: pelvis 565°/s frame 21, chest 995 f22, upper arms 802 and 821 f24, blade 1,891 f24 = hit (before: 343 f18, 507 f21, upper arms 508 and 852 f22, blade 825 f23; fastest tip 10.0 H/s, now 15.8). `attack_before_after.mp4`, `attack_windup_after.jpg`
- Rule: in the wind-up the tip is behind the back AND below the crown, and pelvis, chest, arm and blade peak in that order.
- Catch it earlier: STOP A; draw the way of the tip from the side and from above, not only from the front.

### F2. Arms and shaft hide his face when he strikes
- Seen: victim's eye 0.62–0.77 s; `face_in_blow_before.jpg`      Severity: high
- Cause: upright shaft and both forearms are led straight down in front of the head.
- Fix: the hands pass beside the face: shift of the shaft at 0.68 and 0.74 s (`attack.json`, "shift").
- Proof: share of the face the victim sees at 0.70, 0.73, 0.77, 0.80 s: 98, 97, 100, 96 % (my own first version: 36, 51, 100, 58 %). In the wind-up his left arm still hides much of the face: 23 % is visible at 0.43 s, 58 % at 0.57 s, 69 % at 0.63 s.
- Rule: from 0.10 s before the hit until the hit at least 80 % of the face is visible at the victim's eye.
- Catch it earlier: count the visible pixels of the face per frame from the victim's eye; "8 cm from the head" does not see it.

### F3. Nothing moves after the hit
- Seen: Attack 0.90–1.00 s, all views; `attack_recover_before.jpg`      Severity: medium
- Cause: hold keys after the contact in `scripts/motion.py`.
- Fix: the blade runs on past the middle line, down and to his left, the body sinks into the front leg, then draws the weapon back past the hip.
- Proof: tip from height 1.29 m, x -0.01 at the hit to 0.63 m, x 0.63 at 0.97 s; slowest tip 0.6 H/s (before 0.2, with pelvis and chest at 0°/s from 0.83 to 1.03 s). It is still a slow part of the clip: the blade does most of its run-on within 0.07 s. Last pose equals Standing. `attack_recover_after.jpg`
- Rule: between hit and recovery the tip never falls below 0.5 H/s.
- Catch it earlier: speed of the tip per frame as a list.

### F4. The hands cross on the shaft
- Seen: Attack 0.84–1.00 s, front      Severity: high
- Cause: the right hand slides below the left one (seen by the lead in the film; I did not trace the curve).
- Fix: one function (`grips` in `solve.py`) puts both palms on the wood at given places; the distance between them only runs from 313 to 210 mm and back.
- Proof: both hands 0 mm off the wood in every frame of Attack, Standing and Fidget (`holds.py`); order never changes. From the front the forearms still overlap from 0.87 to 1.0 s, because both hands follow the blade to his left.
- Rule: print the place of each hand along the shaft per frame; the order never changes, the distance stays above one hand width (100 mm).
- Catch it earlier: STOP A, the same list.

### F5. Wood, upper arm and blade go through him in single frames
- Seen: upper arm up to 27.4 mm in the doublet (Attack 1.50 s), left elbow 10 cm and right elbow 5 cm inward of the shoulder at frames 13 and 28 (Codex worker's own report, review/STOP_B.md)      Severity: medium
- Cause: poses checked at joints, not at meshes.
- Fix: `clash.py`, `scan3.py`, `turns.py` test every frame against the mesh and steer shift and elbows.
- Proof: shaft at most 4.1 mm in the scalp (Attack 0.40 s), arms at most 0.8 mm, 0 mm in all other clips (`clash.py`, game mesh). With the game's full 45° head turn during the wind-up arms and head still overlap up to 35 mm (`turns.py`); the attacker faces his victim then. Elbows stay below the shoulder from 0.70 s on. Not better: the elbow still goes above the shoulder in the wind-up (19 cm right, 17 cm left), as a blow over the shoulder needs.
- Rule: test the mesh of forearm, hand and weapon against the body in every frame; over 5 mm is a fault. Decide "inside" with the winding number, not with the side of the nearest face: that gave false readings up to 50 mm at open rims.
- Catch it earlier: run it on every clip before the films.

## The other clips

### F6. The free hand is a stiff ring, the free arm a level bar
- Seen: Walking, Jog, Hit; `free_hand_before.jpg`, `jog_before.jpg`, `hit_before.jpg`      Severity: high
- Cause: the free hand kept the closed grip of the weapon hand; the forearm comes up level in front.
- Fix: `openhand` and `natural` in `remap.py`: 42 % open, relaxed fingers; wrist at most 12° (walk), 14° (jog), 25° (Hit); the forearm swings lower.
- Proof: `free_hand_after.jpg`, `walking_before_after.mp4`, `jog_before_after.mp4`; gait gate passed (trunk and legs are the first model's).
- Rule: an empty hand never keeps the pose of the grip.
- Catch it earlier: film the free hand at 0.35 m in every clip.

### F7. Fidget folds his arms into each other round a shaft in front of his face
- Seen: Fidget 1.8 s; `fidget_before.jpg`      Severity: high
- Cause: "arms folded" idea on a body that holds a 1.2 m shaft; no room for both.
- Fix: new pose: both hands stay on the wood, the left slides up 170 mm, the billhook leans on his shoulder, he looks round.
- Proof: `fidget_after.jpg`, `fidget_before_after.mp4`; 0 mm contact; with the game's full head turn at most 4 mm of the head in the right fleece.
- Rule: a waiting pose uses the grip he has; the weapon never stands before the eyes.
- Catch it earlier: Fidget at 0.8 m from the front.

### F8. In Death the billhook floats out of the hand, the left hand is a hook, the shin stretches
- Seen: Death 0.30–0.60 s; `death_before.jpg`      Severity: high
- Cause: the weapon jumps to its own path in one frame; the left foot is fixed to the floor, so the shin grows from 400 to 427 mm.
- Fix: `fall()` in `remap.py`: the left hand holds until the arm is thrown up (frame 9), then the weapon turns over in an arc and lands; bone lengths are fixed; `ground()` keeps every part above the floor.
- Proof: `death_after.jpg`, `death_before_after.mp4`; lowest point of the body 2.5 mm, on the corpse 3.0 mm; arm spin 32° (limit 35).
- Rule: the distance hand to grip is 0 until the release and grows without a jump; bone lengths are constant in every frame.
- Catch it earlier: list of bone lengths per frame.

### F9. The topknot is a bent wire that ignores gravity
- Seen: Hit, Death, Dead; `lock_before.jpg`, `corpse_before.jpg`      Severity: medium
- Cause: one tube on rigid keys.
- Fix: strands on two joints with a pendulum (`tail()` in `solve.py`), gravity in Hit and Death, on the floor in Dead.
- Proof: `lock_after.jpg`, `corpse_after.jpg`; wobble and cloth gates passed. When the head is thrown back only the stiff root (6 cm) is level.
- Rule: nothing long stands out level while the body falls.
- Catch it earlier: STOP A, side view of Hit and Death.

### F10. The thigh comes through the front of the tunic in the lunge
- Seen: Attack 0.80–1.20 s, three-quarter front (my own version until the last day of this round)      Severity: high
- Cause: my cloth check left out thigh points raised more than 74° against the pelvis and reported 0.7 mm; the cloth took its turn over 15 cm, so the hem over-turned before the part at the belt was clear.
- Fix: `panels.py` measures up to 137°, the cloth hinges within 5 cm below the belt, the waist floor of F10b is left out of the measurement (with it every clip read 110 to 340 mm), the trousers have a crease at the hip under the skirt (`wear.py`), and the pelvis tips less forward after the hit (`attack.json`, "hips").
- Proof: thigh in front of the cloth 0 mm in all clips, at most 5.7 mm at Attack 0.47 s (measured without the old limit: up to 156 mm at the hit); `cloth_lunge_after.jpg` (its "before" is the first model, which had no deep lunge and not this fault)
- Rule: a check may not leave out the extreme pose; look at the hip in the deepest lunge from 40° before believing the number.
- Catch it earlier: one picture of the hip at the hit frame.

### F10b. I opened holes that the first model did not have
- Seen: from below, between trousers and lining into the back of the doublet; not visible at eye height      Severity: medium
- Cause: mine. The first model measures 0 open rays; my new parts opened up to 6,766 in between. I first noted that figure as the state before me, which is wrong.
- Fix: lining as exact inner copy of the skirt, closed boot tops, tight bracer mouths, a floor that fills the lower edge of the doublet itself, and the belt's lower lip set back to its height after the reduction (`low.py`). A first floor at a guessed height did not help, and moving the upper lip as well opened new gaps.
- Proof: 95 open rays when I compared with the first model, 7 of 3.47 million now, single rays at the left elbow and bracer. Still not 0. `belt_after.jpg`
- Rule: run `opus_wave/see_through.py` on the model you take over first and write that number down; never hand back more.
- Catch it earlier: the first grey export.

## Shape

### F11. Arms too long: hanging hand 9 cm, wrist 12 cm too low
- Seen: Walking, side, against native `wc2`; `arm_length_before.jpg`      Severity: high
- Cause: rig of the first round: upper arm 295 mm, forearm 273 mm. I took it over unmeasured; the lead's word brought it up.
- Fix: `skel.py`: 272 and 222 mm, hand 6 % smaller; grip solved again (`hand.py`), all clips and the blow solved again on the new arm.
- Proof: table "Lengths" in README.md: elbow, wrist, fingertips below the crown 60.7, 81.9, 99.7 cm against 60, 81, 97.7 in the sprite (before: 66.8, 92.5, 106.5, the last with a closed fist).
- Rule: heights of elbow, wrist, fingertips, knee and ankle against the native bitmap within 1.5 % of body height (25 mm), on a frame where the arm hangs, before anything is modelled on the rig.
- Catch it earlier: the first day, `heights.py`.

### F12. Hands are flat ribbons
- Seen: Standing, 0.3 m; `hands_before.jpg`      Severity: high
- Cause: `scripts/knuckles.py` builds the hand from closed strips without joints.
- Fix: anatomical hand of the own cage, every finger joint bent until its segment touches the shaft, thumb solved over the first two fingers (`hand.py`).
- Proof: `hands_after.jpg`, `review/claude/grey/hands_dense_mesh.png`: knuckles, nails, finger joints
- Rule: fingers touch the wood within 1 mm and have three visible joints.
- Catch it earlier: hands at 0.3 m in grey from four sides.

### F13. The face is a mask: ear without inner form and too far back, mouth a slot, brows stickers
- Seen: `head_before.jpg`, `ear_before.jpg`      Severity: high
- Cause: relief brushed onto a round skull (`detail.py`), form left to the paint.
- Fix: head shaped by cross-sections and a face table (`limb.py`, `face.json`): broad cheekbones, hard jaw, brow ridge, lids, lips, ear with rim, bowl and lobe set over the corner of the jaw; back of the skull taken in.
- Proof: `head_after.jpg`, `ear_after.jpg`; head depth 21.6 cm against 21.5 in the sprite.
- Rule: the face must be recognisable in grey, without paint.
- Catch it earlier: grey head from eight sides beside the sprite.

### F14. The topknot is one bent tube, and its root breaks into spikes in the game mesh
- Seen: `head_before.jpg`; the spikes were mine      Severity: medium
- Cause: one tube; later my reduction thinned the bundle below the ring.
- Fix: bundle with strands and nine loose ends; the root is a smooth tube, protected in the reduction and sunk 26 mm into the scalp (`wear_b.py`, `low.py`); before that its flat end showed on the back of the head.
- Proof: `head_after.jpg`; see-through rays at the root 76 -> 0.
- Rule: look at small parts in the game mesh, not only in the dense one.
- Catch it earlier: head sheet of the game mesh.

### F15. Fleece is a sausage beside the shoulder, with a gap at the armhole
- Seen: `fleece_before.jpg`      Severity: high
- Cause: a tube of even width along the armhole; the opening between tube and arm was left.
- Fix: uneven broad pelt that lies on shoulder and chest, broken edge, weights taken from the surface below it; the same for the hem (`wear.py`).
- Proof: `fleece_after.jpg`.
- Rule: fur has an uneven width  and touches what it lies on.
- Catch it earlier: `opus_wave/see_through.py` on the grey mesh.

### F16. The belt stands off, the buckle is a bundle of loose sticks
- Seen: `belt_before.jpg`      Severity: medium
- Cause: ring of fixed shape round a waist of another shape.
- Fix: the belt follows the sections of the doublet, with thickness and folds; closed frame, thorn, strap end, loop and holes.
- Proof: `belt_after.jpg`
- Rule: gap between belt and cloth at most 5 mm all round.
- Catch it earlier: view from above with the head hidden.

### F17. Studs lie like pearls on plain tubes
- Seen: `bracer_before.jpg`      Severity: medium
- Cause: spheres set on the surface.
- Fix: bracers flare at the elbow and have rims, 28 flat rivets (14 per bracer) with a sunk base in two rows, as in the sprite; the wrist bends in front of the rim.
- Proof: `bracer_after.jpg`
- Rule: a stud is a flat cap that is partly in the leather.
- Catch it earlier: bracer at 0.26 m.

### F18. Boots are fur boots with gaping tops
- Seen: `boots_before.jpg`      Severity: medium
- Cause: clump relief on the boot; the opening wider than the leg.
- Fix: smooth leather with drawn creases at ankle and shaft, soft pointed top edge in front, welt sole; the turned-in top closes on the trousers (`wear_b.py`).
- Proof: `boots_after.jpg`
- Rule: material and shape come from the native bitmap, not from the name of the part.
- Catch it earlier: boots beside the native bitmap at equal height.

### F19. The slits of the tunic are painted notches
- Seen: `skirt_back_before.jpg`      Severity: medium
- Cause: short cuts that open only at the hem.
- Fix: two slits in front and two behind up to the belt, trousers visible, lining as an exact inner copy of the cloth.
- Proof: `skirt_back_after.jpg`
- Rule: count the slits in the front and back bitmap.
- Catch it earlier: five views beside the sprite.

### F20. The billhook is one bar with sleeves; the rear tip of the blade stabs the right cuff
- Seen: Standing; `billhook_before.jpg`      Severity: high
- Cause: blade set in line with the shaft behind a ring.
- Fix: broad forged blade beside the shaft in a wide iron sleeve with two rivets and a collar, hook and rear point as in the sprite; hands placed so that the point stays free.
- Proof: `billhook_after.jpg`; point clear of the cuff in all clips.
- Rule: compare the fastening of a weapon with the largest native picture of it (here the walk frames).
- Catch it earlier: billhook at 0.75 m beside the sprite.

### F21. Boot shafts too thin, thighs slightly full, elbows waisted
- Seen: limb widths against the native bitmap, front and side; I judged by eye first and read the arms wrongly once      Severity: medium
- Cause: no measurement of single limbs in the first rounds (probably). The waisted elbow was mine: the profile of the new arm dipped there after the shortening.
- Fix: profiles of thigh, calf and arm in `base.py`, boots in `wear_b.py`.
- Proof: boot shaft at 0.20 m 9.8 -> 12.0 cm (sprite 12.0), at 0.26 m 13.4 -> 14.6 (15.0); thigh at 0.62 m 19.7 -> 18.2 (17.8); elbow 8.9 (mine) -> 10.5 (11.2). All rows within 10 %: table in README.md.
- Rule: measure on the native bitmap at equal height, front and side, limit 10 %, across the limb and not along the pixel row when it hangs at an angle.
- Catch it earlier: STOP A, `runs.py` and `heights.py`.

## STOP A2: the lead's eleven corrections (27 December 2026)

Pictures of the state after them: `review/claude/stop_a2/`. "Before" is STOP A.

### F22. Both wrists snap in one frame before the hit
- Seen: Attack 0.77 s, both hands, 49° and 48° in one frame      Severity: high
- Cause: the donor whips the blade there; the solve put the whole turn into the wrists.
- Fix: search over hand path, elbows, chest and time (`search.py`) with the largest wrist turn, the wrist bend, the turn of the upper arm in one frame and in a tenth of a second, the height of the tip and the hit place as costs; result in `attack.json`.
- Proof: at most 29° left (frame 2), 30° right (frame 10); 28° and 21° at 0.77 s (`holds.py`). Hand speed 6.4 and 5.9 H/s, tip 12.3 H/s at the hit.
- Rule: give a search every limit of the gates as a cost, also the ones that hold at the start; it breaks those first.
- Catch it earlier: `holds.py` before the first film.

### F23. The tip zigzags behind the back
- Seen: Attack 0.57-0.67 s, side and above      Severity: medium
- Cause: keys of shift and chest turned against each other for three frames.
- Fix: cost on corners of the tip's way ("loop", "corner", "round") in `search.py`.
- Proof: one loop in `attack_large.mp4`, way of the tip drawn in yellow.
- Rule: draw the way of the tip, not only its place.
- Catch it earlier: film with `--path`.

### F24. The blade stands still after the hit
- Seen: Attack 0.87-1.03 s      Severity: medium
- Cause: end of the donor's blow, stretched.
- Fix: the blade sinks on to 0.38 m while chest and pelvis turn on (chest -1° at the hit, 19° at 1.00 s).
- Proof: slowest tip between 0.80 and 1.20 s 1.5 H/s (before 0.6).
- Rule: after the hit something heavy always still moves: blade, then chest, then pelvis.
- Catch it earlier: list of tip speeds per frame.

### F25. The game's head turn drives the head into arms and fleece
- Seen: `turns.py`, Attack 0.33 s: 47 mm at 45° left and 25° down (topknot in the right arm)      Severity: medium
- Cause: in the wind-up the right arm lies beside the head; the turn is added by the game.
- Fix: half by the path of the arms, half by smaller limits for this model: **30° sideways and 15° up and down instead of 45°/25°**. That is a value of the model's row at install, not of the clips.
- Proof: see the table in README.md.
- Rule: check the head turn with the final arms and final fur; every change of either moves it.
- Catch it earlier: `turns.py` with four corners of the limits on the blow.

### F26. Fingers thin, hands do not grip
- Seen: hands at 0.3 m      Severity: high
- Cause: finger girth of a slim hand on a shaft of 4 cm.
- Fix: `GIRTH` in `hand.py` 1.2 to 1.6, closer spacing, thumb over the first two fingers.
- Proof: `hand_left.png`, `hand_right.png`; beside two accepted models `hands_beside_dwa1_m456.png` (without the wood).
- Rule: judge a hand beside the hands of an accepted model at equal body height.
- Catch it earlier: STOP A.

### F27. The bent wrist cuts through the rim of the bracer
- Seen: right wrist from below, left elbow, pink specks      Severity: medium
- Cause: rim as narrow as the wrist, bracer open inside.
- Fix: rim wider and with thickness, a floor across the arm inside the elbow mouth (`wear.py`), less flare at the elbow.
- Proof: rims free at 0.40, 0.77 and 0.80 s in both hand boards.
- Rule: a stiff cuff needs room for the largest bend of the clips, and a floor.
- Catch it earlier: `backs.py` (area of back faces seen from 24 sides over all clips).

### F28. Arms are smooth tubes in the game mesh
- Seen: `arms_game_mesh.png` against the bitmap      Severity: high
- Cause: the sculpted body had the muscles; the reduction spent its triangles on skull and fingers, and the lower border of the deltoid was too soft.
- Fix: deeper border and a dip in the outline where the deltoid ends (`man.py`), arms weigh 2.6 times in the reduction (`low.py`); chest, belly and back stronger under the tunic.
- Proof: `arms_game_mesh.png`, `muscles_front_back.png`; limb table within 10 %. My first version made the arm 12 % too deep from the side; the table showed it, not the eye.
- Rule: look at the game mesh, not at the sculpt, and measure again after every muscle.
- Catch it earlier: arms alone, four sides, game mesh.

### F29. Fleece and hem are sausages
- Seen: shoulders and hem      Severity: high
- Cause: a displaced roll, reduced afterwards. Single tufts on a roll were no better: thick ones looked like stones, flat ones like leaves, sparse ones like claws.
- Fix: `fur.py`: two closed layers of strips with uneven tufts, built directly as game mesh; width, length and lean of the tufts vary, every third stays short.
- Proof: `fleece_hem.png`.
- Two slips of my own on the way: a short tuft that ended behind its own valleys turned the strip inside out, and the one-sided upper hem strip was open at its root (53 see-through rays; 9 after both fixes).
- Rule: wool = overlapping strips whose roots are hidden; build the game mesh first and cover the same strips with locks for the bake.
- Catch it earlier: magenta back faces at 0.4 m.

### F30. Soles stand off, no heel
- Seen: `soles_topknot_bracers.png`      Severity: medium
- Cause: sole outline from the dense boot, boot reduced afterwards.
- Fix: outline from the reduced boot plus 2.2 mm, heel and arch of 9.5 mm.
- Proof: `soles_topknot_bracers.png`
- Rule: parts that touch are fitted after the reduction.
- Catch it earlier: boots from behind and below.

### F31. The topknot grows out of a flat oval
- Seen: back of the head      Severity: low
- Cause: the root was a disc.
- Fix: cone of strands from the scalp into the ring, its rim sunk 4.5 mm in the game mesh. Two thin strands had come out of the reduction folded through themselves; strands of up to 14 triangles are now rebuilt as their hull (`low.py`).
- Proof: back faces of the topknot in Hit 1.18 -> 0.10 cm² per picture (`backs.py`).
- Rule: never trust a reduction on parts of ten triangles.
- Catch it earlier: `backs.py`.

### F32. The shaft goes through the belly after the hit; the free hand through the tunic in Hit
- Seen: Attack 0.90-1.07 s 66 mm, Hit 0.73 s 26 mm. Both were my own, made in this round; STOP A has 0 there (measured again with the corrected test)      Severity: high
- Cause: the new blow draws the butt of the shaft to the hip; the hand, now thicker, swings back too close. The old test used the nearest face, gave false alarms and misread points deep inside.
- Fix: winding-number test in `clash.py`; body as a cost in the search; hands 2 to 4 cm further forward after the hit; hand 5 cm further out in `remap.py`.
- Proof: `clash.py`: shaft 4 mm in the skirt, hand 2 mm in Hit.
- Rule: run the contact test on every new blow, not only at the end; a contact test must be tried once on a case that is known to be bad.
- Catch it earlier: put the shaft through the belly on purpose and see whether the gate says so.

### F33. Fingers too long on the hanging hand
- Seen: Walking frame 17: fingertips 3.0 cm lower than in the sprite after the hands had become stronger (limit 2.5)      Severity: low
- Cause: nearly straight fingers.
- Fix: free hand 20 % open instead of 42 % in Walking and Jog.
- Proof: `lengths.py`: +1.6 cm.
- Rule: repeat the table of lengths after a change of the hands.
- Catch it earlier: `lengths.py` in the build.

### F34. Fleece and hem end in rows of equal saw teeth
- Seen: lead's review of STOP A2 (must). Severity: high, the first thing one sees on the shoulder and on the corpse.
- Cause: the wool was a coat of separate cones on a thin band, and the game mesh kept only the cones' tips.
- Fix: `roll.py`: one closed, rounded roll along the band with a slow uneven swelling; curls live only in the dense mesh for the normal map. The rim of the skirt ends inside the roll (`low.py`).
- Proof: `review/claude/stop_a3/fleece_hem.png`, `corpse.png`; open edges 0; no lining through the rear hem.
- Rule: wool on a game mesh is a volume with a quiet outline; its curls belong into normal map and paint.
- Catch it earlier: look at the trim from below and on the corpse in grey before the review.

### F35. Trapezius as a level line between the shoulders
- Seen: lead's review. Severity: medium. Cause: the bundle's axis lay above the surface and changed nothing.
- Fix: `man.py`, `face.json` "trapezius": lower axis, larger radius, from the neck down to the shoulder.
- Proof: `stop_a3/head_eight_sides.png`, front and back. Rule: after a change of a muscle, compare the outline, not the number.
- Catch it earlier: `overlay.py` in the back view.

### F36. Lower lip as a shelf, pocket behind the lips
- Seen: lead's review. Severity: medium. Cause: an open slit with a pocket behind it threw a shadow under the lip.
- Fix: `mouth.py` removes the pocket and zips the slit; corners droop less. Proof: `stop_a3/head_eight_sides.png`.
- Rule: a mouth that no clip opens is closed in the mesh. Catch it earlier: head from the side at 400 px.

### F37. Paper ears, topknot root standing off
- Seen: lead's review. Severity: medium. Cause: one sheet per ear; the root met the skull at a steep angle.
- Fix: ears with rim and shell (`man.py`), root tangent to the skull in five rings (`wear_b.py`). Proof: `stop_a3/head_eight_sides.png`.
- Rule: an ear needs a rim, a shell and a back. Catch it earlier: head from behind at three quarters.

### F38. Chest and belt "too wide"
- Seen: lead's overlay. Severity: low. Cause: only the fleece at the armpit was too wide (+14 %); the edges were read against its outline.
- Fix: fleece ring moved in, back edge of the tunic higher, more depth in back and belly. Proof: `trunk.py`: chest front +1 %, back +6 %, belt -8 %, waist 0 %.
- Rule: measure each band of the trunk by itself on the native bitmap. Catch it earlier: `trunk.py` in the build.

### F39. Pattern of the tunic smeared on his flank
- Seen: own look at the first textured model. Severity: high. Cause: hidden faces get a small scale in the atlas, and they shared charts with visible ones, so whole charts shrank.
- Fix: `tex/uv.py` cuts hidden and seldom seen faces into charts of their own. Proof: `review/claude/stop_b/materials_one_metre.png`, "back".
- Rule: scale down only faces that form a chart of their own. Catch it earlier: density per part, not only the median.

### F40. Step of tone at the neck and patches on the shoulder
- Seen: own look at 1 m. Severity: medium. Cause: head, chest and arms come from different painted pictures; where one ended the tone jumped along triangles.
- Fix: `tex/merge.py` and `tex/compose.py` give both sides of a border the common mean colour at three radii. Proof: `fixes/shoulder_before.jpg`, `shoulder_after.jpg`; `stop_b/head_eight_sides.png`.
- Rule: level sets of one material in space, not in the atlas. Catch it earlier: shoulder and neck from three sides as soon as two sets meet.

### F41. Torso muscles painted on the skirt, sparse pattern on the back
- Seen: own check of the pictures. Severity: medium. Cause: the painter took the reference of the chest too literally.
- Fix: skirt painted again from a swatch of the hide only; back with the finished front as reference. Proof: `fixes/skirt_paint_*.jpg`, `fixes/tunic_back_paint_*.jpg`.
- Rule: give a part without anatomy a swatch, not a picture of the body. Catch it earlier: open every picture before projecting.

### F42. Too light by day
- Seen: game beside the original sprite. Severity: medium. Cause: tones judged in the viewer; hide and knit were about 15 % lighter than on the installed model.
- Fix: ramps gain 1.22 to 1.06, skin, wool, boots and belt darker (`tex/tune.json`). Proof: `fixes/tone_before.jpg`, `tone_after.jpg`; `tex/tones.py`.
- Rule: measure in the game against sprite and installed model, by day and in the dungeon. Catch it earlier: game run right after the first export.

### F43. Iron studs where the sprite has pale spikes
- Seen: STOP B beside the native bracers. Severity: medium. Cause: 2 px white points of the bitmap were read as studs.
- Fix: `tex/spikes.py`: apex of each six-triangle stud drawn out to a cone 16.5 mm high and about 22 mm wide, painted horn swatch round it, no metal, same triangles and UVs. Proof: `review/claude/stop_b2/bracer_close_up.png`; `gates/spikes.txt`: 0 mm in body, arms or billhook in every clip.
- Rule: white pixels standing out of an outline are spikes, not studs. Catch it earlier: enlarge every part of the sprite that breaks the outline.

### F44. Six-pack on the tunic
- Seen: lead's review of STOP B. Severity: medium. Cause: paint, baked normals and occlusion each carried the belly muscles, so the shade counted three times.
- Fix: `tex/compose.py`, `tune.json` "belly": broad shade of all three taken back, everything finer than 8 mm kept. Proof: `tex/belly.py`: belly x0.47, chest fold x0.41, pattern x0.95; `review/claude/stop_b2/front_beside_sprite.png`.
- Rule: cloth over muscles gets its form once. Catch it earlier: front beside the sprite at 200 px height.

### F45. Head turn in Death never measured
- Seen: lead's question. Severity: low. Cause: `turns.py` skips Death without a word, so its empty log looked like a pass.
- Fix: `turns_death.py`; `gates/turns_death.txt`: at +30/+15 the topknot goes 16 mm into the skin (frame 26) and the head 7 mm (frame 36), other three corners 0. Not repaired.
- Rule: a check that skips a clip must say so. Catch it earlier: one line per clip in every gate log, or the gate fails.

### F46. Arms too wide from the front
- Seen: final review R1/R2, High. Cause: limb widths were compared from the side only; the first round set round limbs, the native arm is flat and tapers to a wide wrist.
- Fix: `last_shape.py` (`WANT`, `CUFF`): width across tables along the bone, side depth untouched, same for game mesh and dense mesh.
- Proof: `last_width.py`: forearm above the cuff 62 to 49 display px (native 47 to 49), upper arm 57 to 60 now 50 to 55, wrist 18 to 20 now 27 to 32; `review/claude/final/walk_front.png`.
- Rule: measure every limb from two sides at three places. Catch it earlier: `last_width.py` beside the native walk frame before the first texture.

### F47. Skin through the bracers
- Seen: final review, Medium. Cause: the bracer hung on the forearm bone alone while the skin below turned with the hand.
- Fix: bracer and spikes take the same share of the forearm's turn as the skin (half at the upper rim, all at the wrist); covered skin lies deeper; `last_tuck.py` pushes in what still comes out in any frame.
- Proof: `gates/spike.txt` 0 mm; Walking, Jog and Attack .33 to .80 clean.
- Rule: a ring on a limb has the weights of the skin below it. Catch it earlier: clay close-up of each cuff in the frame with the most forearm turn.

### F48. Ledge and ridge at the elbows
- Seen: final review, Medium. Cause: the change of weight from upper arm to forearm took 30 mm.
- Fix: `last_shape.py`: 112 mm long, 30 mm more on the inside, inside slightly set in.
- Proof: `work/tmp` clay strips of Walking 8 and Attack 18.
- Rule: bend zones as long as the limb is thick. Catch it earlier: film strip of both elbows at the largest bend.

### F49. Notch between shoulder and wool
- Seen: final review, Medium. Cause: wool stayed on the chest while the arm went forward.
- Fix: wool follows the shoulder by .6, shoulder weights smoothed; full share folded the wool.
- Proof: `last_fur.py`; Attack .73 closed.
- Rule: trim on a shoulder needs a share of the arm. Catch it earlier: the frame with the arm furthest forward, from above.

### F50. Six-pack on the tunic at 5 m (second time)
- Seen: final review, High. Cause: F44 took back half of the shade, but muscles were still in mesh, normal map and paint; the first re-bake alone did not help either, because shades of 8 to 15 mm counted as pattern.
- Fix: belly .95 and chest .72 of the form out of both meshes, body baked again, `tune.json` belly paint and form .95, everything finer than 5 mm stays.
- Proof: `review/claude/final/belly_at_5m.png`, `work/tmp/belly_look.png`.
- Rule: form, normal map and paint are corrected together. Catch it earlier: picture at 132 px height, enlarged without smoothing.

### F51. Front hem folds up to the buckle
- Seen: final review, Medium. Cause: the front panels hung on the thighs; the trousers have few corners at the hip, so the thigh came out above the cloth.
- Fix: upper rows on the pelvis, hip crease weights spread (`HIP` .60), panels only as far as the thigh really pushes.
- Proof: `last_skirt.py`: largest lift Attack 101 to 67 degrees, Jog 93 to 66, Walking 63 to 40, no thigh over the cloth.
- Rule: a skirt that climbs is a hip that is too stiff. Catch it earlier: angle of the front panel against the thigh, all clips.

### F52. Second blow on the way back
- Seen: final review, High. Cause: the hook came back on the same arc on which it had struck.
- Fix: `attack.py` options `aim`, `aimin`, `grip`: after the hit the head goes out to his left and low, then up behind the hands; hit frame untouched.
- Proof: `last_path.py`: after the hit no blade point within .20 m of the middle, .70 to 1.60 m high, 1.10 to 1.60 m ahead; `review/claude/final/recovery_before_now.png`.
- Rule: the way back needs its own gate. Catch it earlier: box in front of the figure checked for all frames after the hit.

### F53. Closed hands turn and slide on the shaft
- Seen: final review, Medium. Cause: the solver let the left hand roll by 261 degrees, the right slide with closed fingers.
- Fix: `hold`: left hand fixed on the wood, the shaft rolls with it, new hold only in two windows; `last_clips.py` opens the fingers of a sliding hand, never both hands at once.
- Proof: `holds.py`: 0 mm off the wood in Attack and Fidget.
- Rule: a closed hand has a fixed place and a fixed roll. Catch it earlier: slide and roll per frame against the finger angle.

### F54. Shaft end through buckle, tunic and wool
- Seen: final review, Medium. Cause: way back too close to the trunk, right arm at its reach.
- Fix: trunk bows 24 degrees and turns 16 away, grips further out.
- Proof: `gates/clash.txt`: 0 mm in all clips.
- Rule: free the trunk before moving the hand. Catch it earlier: `clash.py` with the shaft end as its own line.

### F55. Rear boot folds at .47
- Seen: final review, Medium. Cause: the foot stayed flat while the knee went forward.
- Fix: `heelR`: heel lifts up to 30 degrees, toes stay.
- Proof: floor gate: Attack 0.0 mm.
- Rule: a knee in front of the toes lifts the heel. Catch it earlier: angle between shin and foot above 35 degrees.

### F56. Corpse and billhook floated
- Seen: final review, Low. Cause: both were put down by their lowest corner of all frames.
- Fix: billhook 17.6 mm lower, last frame of Death is Dead.
- Proof: `gates/all.txt`: body 3.9 mm, billhook 3.0 mm over the floor.
- Rule: lay down the last frame, not the clip. Catch it earlier: height of Dead in the floor gate.

### F57. Head in the raised arm when he looks to the right
- Seen: own gate `turns.py`, Medium; new through the way back of the blow. Cause: elbow and right hand went up in front of the chin at 1.13 to 1.27 s while he was still bowed.
- Fix: bow ends earlier, grip lower, elbow pole down.
- Proof: `gates/turns.txt`: Attack -30/+15 from 49 to 2 mm at frame 34; the other corners at most 14 mm in the wool.
- Rule: every change of a blow needs the head turn again. Catch it earlier: `turns.py` on `try_ax1.npz` before the long chain.

### F58. Skirt in pieces on LOD2 and LOD3
- Seen: own level board, High. Cause: the collapse by equal error left the skirt 31 and 17 triangles; its dark inner layer came through.
- Fix: `far/far_mesh.py`: skirt and hem get a larger share, the inner layer goes, `far_line.py` turns copies of the skirt faces round instead.
- Proof: `review/claude/final/levels.png`; `gates/see_LOD*.txt`: 34, 77 and 146 rays on LOD1 to LOD3 (targets 300, 400, 800; LOD0 34).
- Rule: thin cloth needs its own share on far levels. Catch it earlier: level board before the level gate.

### F59. Skin through the back of the tunic on LOD3
- Seen: own level board, Low. Cause: coarse skin triangles span the shoulder blade above the cloth.
- Fix: trunk skin under the tunic at least 10 mm below it on LOD2 and LOD3 (19 and 10 corners). Proof: `review/claude/final/levels.png`, back view.
- Rule: hidden skin lies deeper, the coarser the level. Catch it earlier: back view of every level.

### F60. Level gate took every core of the PC
- Seen: load average 314, own fault. Cause: `far_ray.c` starts threads on all cores in each of eight processes.
- Fix: `far/far.sh` sets `OMP_NUM_THREADS=1`; the gate takes two minutes instead of more than ten.
- Rule: threads or processes, not both. Catch it earlier: `uptime` in the first minute of a new job.

## Kept

- Stance, broad build and the weapon in his left hand with the right hand in front: right against the native gait and hit.
- The idea of a two-handed hew, its length (1.60 s) and hit moment (0.80 s).
- Walking, Jog, Hit and Death as movements of trunk and legs; only arms, hands, weapon, cloth and hair were solved again.
- Names of the rig (Goblin, Sword, B_Spine, B_Neck, B_Head), scale, head turn 45°/25°, strides 1.49 and 2.10.
- The nine looks, the table from row to palette and the nine calibrated ramps, for STOP B.
