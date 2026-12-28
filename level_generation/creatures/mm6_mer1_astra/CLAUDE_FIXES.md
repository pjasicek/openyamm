# mm6_mer1: what the Claude round fixed, and how to do it again

Started 26 December 2026. Pictures: `review/claude/fixes/F<n>_before.jpg` and `F<n>_after.jpg`. Lengths in mm. "Detailed" is the mesh for the bake, "game" is LOD0. Before = Astra's last shape, kept in `work/astra_last/`.
State: STOP A2, grey shape and clips. No entry is about paint yet; that comes with STOP B. F1 to F21 belong to STOP A (before = Astra; clip pictures show the old clip on the new body), F22 to F38 to STOP A2 (before = STOP A, kept in `work/stopA_state/`).

### F1. The head is a straight column, the face sits on it like a mask on a thumb
- Seen: front and back, any clip, at 1 m. `F1_before.jpg`      Severity: high
- Cause: `fit.py`, the section table (half widths 84, 84, 85, 85, 86, 87, 89, 91, 86 from collar to eyes): cheek, jaw and neck all get almost the same width, and every vertex is pulled onto that ellipse. Outline without ears 171.9 at mouth height, 171.7 at the chin crease, 167.5 at the collar.
- Fix: `sections.py`: widths, front and back of 16 heights measured on the native sprite (.8154 mm per pixel), a superellipse per height (power 2.0 at the throat, 2.22 at the jowls). `head.py` lays the sides of head and neck on them with a weight that is 0 at the features (|x| < 30) and 1 at the side (|x| > 76). `facefit.py` fits only the features (eyes, nose, lips, chin) of the CC0 base head to the HD head masters.
- Proof: width against the sprite: mouth height 171.9 -> 185.9 (sprite 188), chin crease 171.7 -> 180.8 (181), collar 167.5 -> 164.9 (165). `python3 scripts/head_measure.py`. `F1_after.jpg`
- Rule: measure the head's outline on the sprite at five heights at least (eyes, nose, mouth, chin crease, collar) and stay within 3 %. A fat head is a pear, not a column.
- Catch it earlier: first grey stop: outline of the head over the sprite's outline, with the numbers.

### F2. The face is smooth wax: no lids, no folds, no bone, no age
- Seen: front and three-quarter at 1 m. `F2_before.jpg`      Severity: high
- Cause: `sculpt.py`, `detail('Face')`: five soft bumps of at most 1.9 mm for the whole face. Lids, lips and nostrils came unchanged from the shrunk base mesh (width of the nose cut by 27 %, `fit.py`).
- Fix: `head.py`. Lids are laid as loops on the eyeball (ball radius 14.6, margin 2.1 thick, crease 5 above the margin, inner corner lower than the outer one); both lips end on one seam; then lines on the subdivided skin: brow ridge 3.0, crease of the lid -1.3, bag 1.0 with a lower edge of -1.15, crow's feet -.4, fold from nose to mouth -1.0 beside a cheek of +1.5 to 2.2, line from the corner of the mouth to the jowl -1.0, jowl +2.4, chin ball +2.0, crease under the chin -4.2, second chin +2.6, fold of the nape -1.7. `line()` sums blobs along a curve.
- Proof: 567,000 triangles in the detailed skin; the game head has fewer triangles than before: 2,932 -> 2,056. `F2_after.jpg`
- Rule: at 1 m in plain grey one must read age and build. Every fold is a line with a depth from 1 to 4 mm, put in as shape before any paint.
- Catch it earlier: grey head at 1 m beside a finished Claude head (`mm8_m456_opus/review/stopa2/head.png`), before UVs.

### F3. The hair is a painted cap with a hard edge
- Seen: side and back. `F3_before.jpg`      Severity: high
- Cause: `portrait.py`: one closed shell of five rings (`Crop`), .8 to 5 off the skull, that ends in a step; relief of only .5 in `sculpt.py`.
- Fix: `hair.py`: a shell of 6.5 that thins to nothing at its edge, combed strands as relief, a short sideburn before the ear (edge at z 1.627), and 2,600 single tapered hairs of 10 to 19 length whose ends scatter over the edge (part `Locks`, detailed mesh only, for the bake). Straight at the nape at z 1.604, slanted over the free ear, as on the sprite.
- Proof: `F3_after.jpg`. The bake of the hairs into the texture is still to be done (STOP B).
- Rule: the edge of short hair is made of hairs of different length; no shell may end in a step higher than 1 mm.
- Catch it earlier: grey side view of the head at 1 m.

### F4. The eyebrows are two drawn lines
- Seen: front at 1 m. `F4_before.jpg`      Severity: medium
- Cause: `portrait.py`/`skin.py`: a thin strip mesh per brow (76 triangles each) in one colour, on skin without a ridge.
- Fix: ridge of 3.0 in the skin (`BROW` in `head.py`, measured on the HD master), and 210 thin hairs per brow (radius .12 to .24, length 5 to 8.5) that stand up at the inner end and lie down towards the temple (part `Brows`, detailed mesh only). The strip meshes are gone.
- Proof: 152 triangles saved, `F4_after.jpg`.
- Rule: a brow is a ridge plus single hairs for the bake, never a strip of its own. Keep it light: the user had complained about heavy painted brows here.
- Catch it earlier: grey head at 1 m.

### F5. The cap is a plain lozenge: no seam, no edge, too deep
- Seen: all views. `F5_before.jpg`      Severity: medium
- Cause: `portrait.py`: nine smooth rings, 244 deep against about 208 on the sprite, underside closed and flat.
- Fix: `hair.py`: band of 43 with a rolled lower edge (thickness 9) and an inner rim, a groove between band and crown, the crown a little smaller than the band, a joint in the band behind, two rows of stitches, soft dents of 1.3. It follows the skull's own section.
- Proof: 428 -> 456 triangles, depth 244 -> 232 and height 91 -> 72 (sprite 208 and 69; the skull under it is 203 deep, so 208 would cut into the head). `F5_after.jpg`
- Rule: every hat gets a visible thickness at its edge and the seam where its pieces meet.
- Catch it earlier: grey head from a low three-quarter view, where the underside shows.

### F6. The cloth is plastic: the same soft waves on chest, belly and sleeves, as if poured
- Seen: front three-quarter, any clip. `F6_before.jpg`      Severity: high
- Cause: `shape.py` and `folds.py` draw the folds as sine waves over ring and column (`1+.026*sin(3*j*pi/8+t*4)`, `17*sin(4*a+...)`). A sine has no cause: it does not start at a seam and does not end at a load.
- Fix: `plain.py` runs the old construction with every sine taken out; `cloth.py` (Blender cloth, 45 frames) gives the plain garment more cloth than body (shrink -.105 tunic, -.035 skirt), pins it at neck, armholes, belt and cuffs, and lets it fall on the body: mass .35, tension 22, shear 9, bending 1.6 tunic and 2.6 skirt, self collision 2.5. `garment.py` adds wool as uneven noise of .22 to .30, no weave.
- Proof: `F6_after.jpg`: folds hang from the armhole, lie over the belt and gather above the cuff. Same vertex order as before, so weights and clips hold.
- Rule: folds come from a simulation or from a photograph, never from a sine. Test: point at a fold and name the seam or load that makes it.
- Catch it earlier: grey stop, plain material, light from the side.

### F7. Trims and hem are flat stripes, the skirt ends in a clean paper edge
- Seen: front, skirt. `F7_before.jpg`      Severity: high
- Cause: `sculpt.py`: one raised line above the hem; the band itself had no thickness, no weave and no wear.
- Fix: `garment.py`, `braid()`: two cords along the edges (1.7 high) and a plaited middle (1.0, pitch 10.5); ragged, turned lower edge; a lining whose radius never exceeds the narrowest hem radius at its height; its last three rows take their weights from the outer cloth at the same height.
- Proof: `F7_after.jpg`. Game hem width 510 against 507 on the sprite. Holes seen by the ray test: 1 in 3,988,168 rays (`see_through.txt`).
- Rule: every trim is a body with two edges and a pattern in relief. A lining gets the weights of the cloth in front of it, by height, not by row number.
- Catch it earlier: grey hem from 60 cm, camera at knee height.

### F8. Neck trim and collar are two rubber tubes
- Seen: neck, front. `F8_before.jpg`      Severity: medium
- Cause: both were closed rings with a round section, laid on the shoulders.
- Fix: `garment.py`: rolled woven binding (280 triangles) that sits on the tunic's own edge, and a standing collar (224) with a V in front and at the nape and an edge seam. The tunic is pinned by its distance to the neckline, not by height: with a height limit it sagged off its binding at the V.
- Proof: `F8_after.jpg`, `../stopA/head.jpg`.
- Rule: a collar is a sheet that stands up. It has an inside, and the inside shows.
- Catch it earlier: head at 1 m from a low three-quarter view.

### F9. The buckle is a soft block, belt and purse look like soap
- Seen: belt, front. `F9_before.jpg`      Severity: medium
- Cause: cages smoothed twice without creases; the buckle was a box.
- Fix: `gear.py`: buckle as a frame with a prong (84 triangles), three punched holes in the hanging end, creased edges (weight .7), stitches with a pitch of 5.2, flap with a stitched rim.
- Proof: `F9_after.jpg`.
- Rule: made things get crisp edges: a crease at every cut edge, a stitch line beside it, and a working part (prong, hole, stud) that explains how it closes.
- Catch it earlier: grey close-up of the belt.

### F10. The boots are smooth socks and 22 to 27 % too thin
- Seen: front and side, feet. `F10_before.jpg`      Severity: high
- Cause: nobody measured the shafts; the sprite's shafts are 132 and 125 wide at z 210.
- Fix: `plain.py`: shafts +27 % and +22 %, longer toes. `gear.py`: uneven wrinkles on shaft and ankle, a welt, a sole edge and a seam behind.
- Proof: calf -6 and 0 %, ankle -2 %, foot -1 % in front (`../stopA/thickness.txt`). `F10_after.jpg`.
- Rule: measure calves and ankles like the head. After a boot has grown, check skirt and floor in every clip: this fix caused F15 and F17.
- Catch it earlier: `scripts/thickness.py` at the first grey stop.

### F11. The belly is too deep, cuffs too wide
- Seen: side. `F11_before.jpg`      Severity: medium
- Cause: only front widths were compared with the sprite.
- Fix: `plain.py`: belly depth -8.5 %, cuffs -7 %.
- Proof: side view: belly +4 %, chest -2 %, belt +10 %, skirt -3 %. `F11_after.jpg`.
- Rule: 16 widths, front and side, limit 10 % (`scripts/thickness.py` draws and prints them).
- Catch it earlier: the same script before any relief is modelled.

### F12. The back is a flat board
- Seen: back. `F12_before.jpg`      Severity: medium
- Cause: the side of the sprite that nobody compared: it shows two rolls of fat over the belt.
- Fix: `cloth.py`, `fat()`: two rolls across the back and a shallow fold between chest and belly, put into the body before the cloth falls on it.
- Proof: `F12_after.jpg`.
- Rule: compare all five sprite views, the back too, before the cloth is made: fat belongs to the body under the cloth.
- Catch it earlier: grey back view beside the sprite.

### F13. The club is a smooth spoon
- Seen: weapon alone. `F13_before.jpg`      Severity: low
- Cause: no relief on the wood.
- Fix: `gear.py`: grain along the handle, flat cut faces and notches on the knob (detailed mesh only).
- Proof: `F13_after.jpg`. Game mesh unchanged, 380 triangles.
- Rule: wood has a direction. Grain runs along the handle and ends at the cut faces.
- Catch it earlier: weapon alone in grey.

### F14. The attack is a wave with a stick, not a blow
- Seen: Attack, victim's eye. `F14_before.jpg`      Severity: high
- Cause: the donor clip was used at 5 to 16 %, the rest were hand keys. For .2 s only the wrist moves; the tip slows from 10.3 to 5.1 m/s two frames before the hit; after the hit the club stops across the chest; the last .4 s are again only the wrist.
- Fix: `blow.py`: trunk, arm and weapon directions of the donor in full, own keys only for hips, step, wrist snap and the grip at the belt; arms pushed out of the belly against the skinned mesh and smoothed over time. Three donors on the own body (`../stopA/attack_candidates.jpg`); C taken: highest raise over the right shoulder, the heavy trunk bends into the blow, and it matches the sprite. A leans back as if falling, B throws the free arm out.
- Proof (`../stopA/blow_numbers.txt`): tip 13.2 -> 19.3 m/s, fastest on the hit frame, no stall (7.3, 9.6, 11.4, 16.7, 19.3); pelvis fastest at frame 14, chest, arm and tip at 17; hands to head 139 -> 279. Length 2.03 -> 1.47 s, hit .767 -> .567 s. `F14_after.jpg`.
- Rule: if less than half of a donor is left, take another donor. Print the tip speed frame by frame: it may only rise until the hit.
- Catch it earlier: strip of every frame from the victim's eye plus the row of tip speeds.

### F15. The leg shows through the skirt
- Seen: Walk 24 to 28, Attack from the hit on, kneeling in Death. `F15_before.jpg`      Severity: high
- Cause: the skirt's joints followed the old thin boots; 12 columns 30 degrees apart leave the cloth between two joints inside the leg even if both joints are outside.
- Fix: standing legs, `fixclips.py`, `skirt()`: every skirt joint lies outside the convex outline of both legs at its height (radii 112, 102, 80, gap 12; what is missing already in the stand is left alone). Kneeling, `around()`: the points of the cloth, not the joints, keep their distance (gap 20) from the axis of thigh and calf in space and hand the push to their joints, 16 rounds.
- Proof: no boot through the cloth in the strips. In the gaits and Fidget only skirt joints changed (largest other difference .00002). `F15_after.jpg`.
- Rule: test cloth against legs with the cloth's points. Joints alone do not see it.
- Catch it earlier: every gait from behind (145 degrees) in steps of four frames.

### F16. He kneels upright and calm for half a second, looks up, then falls
- Seen: Death, side. `F16_before.jpg`      Severity: medium
- Cause: timing of the donor kept as it was.
- Fix: `fixclips.py`: new time curve (0, 9, 17, 25, 35, 45, 60 plays 0, 11, 24, 38, 51, 55.5, 60), the head sinks 27 degrees before he falls. Length unchanged, 2.0 s.
- Proof: `F16_after.jpg`; he lies at frame 35 instead of 50.
- Rule: a dying man may not stand still above the knees for longer than a third of a second.
- Catch it earlier: Death at normal speed from the side.

### F17. Boots sink into the floor when he lies
- Seen: Dead, found by number. `F17_before.jpg` (red: the floor)      Severity: medium
- Cause: my own F10. Longer toes, old ankle angle: 34.6 under the floor.
- Fix: `fixclips.py`, `boots()`: first the foot is stretched (up to 31 degrees), then the leg is raised by the rest (up to 39), smoothed over time.
- Proof: lowest boot point 0 in all clips, corpse +2.1; `gait_gate --post` FAILED: floor -> PASSED. `F17_after.jpg`.
- Rule: after any change to boots or legs run the floor test on every frame of every clip, the corpse first.
- Catch it earlier: `gaits_claude.sh` right after the mesh has changed.

### F18. He stands like a statue
- Seen: Standing. `F18_before.jpg` (outlines of four moments of the loop over each other)      Severity: medium
- Cause: chest 4.2 and hands 1 to 3 of movement in the whole loop.
- Fix: `fixclips.py`: a breath of 2 s (belly 7.5 forward, chest 5 up) and one shift of the weight of 15 to each side in 4 s, with a small turn of the head. The feet stay. Loop 2.0 -> 4.0 s.
- Proof: belly 30, head 19, hands 16.5 of travel, largest step .9 per frame, loop exact. `F18_after.jpg`.
- Rule: an idle has breath and weight. Under 10 of travel at the chest nobody sees it.
- Catch it earlier: print the travel of pelvis, chest, head and hands per clip.

### F19. Jumps at the ends of the one-shots
- Seen: only in the numbers: Hit ends with the hand at 28 per frame and stops dead (old); in my first Attack the knees jumped 12.7 in the last frame. `F19_before.jpg` (speed of the hand in Hit)      Severity: medium
- Cause: Hit came back at constant speed. In Attack the solved knee is not the knee of the stand, and the last frame was overwritten with the stand.
- Fix: Hit: the way back slows down (`u + u^2 - u^3` from frame 12). Attack: the difference between solved and standing pose is given back over 7 frames at both ends.
- Proof (`../stopA/ends.txt`): Hit hand 28.4 -> 3.9 in the last frame, Attack knees 12.7 -> .8. `F19_after.jpg`.
- Rule: print the step of every joint for the first and last four frames. The last step must be the smallest.
- Catch it earlier: this table for each one-shot, before anybody looks at a film.

### F20. The hand cannot hold the club that way
- Seen: Attack, first and last .15 s: the club lies in line with the forearm, the wrist is bent over. No before picture: that state was never saved; now: `../stopA2/hands.jpg`      Severity: medium
- Cause: the club was drawn straight out of the belt with the direction it hangs in.
- Fix: `blow.py`: he levers it back and out while he grips it; its long axis goes the shortest way (`swing()`), the roll is blended apart. A plain blend of rotations threw the club forward and back within three frames.
- Proof: `scripts/fist.py` (hand, sleeve and club in wrist coordinates on every frame); wrist at most 34 degrees; club in the trunk 28.2 -> 7.5.
- Rule: look at the fist in wrist coordinates on every frame, also at the belt, not only at the hit.
- Catch it earlier: `fist.py <out.jpg> Attack`.

### F21. Under the cap one looks through the head
- Seen: from below at the temples; found by the ray test, 47 rays. `F21_before.jpg`      Severity: low
- Cause: my own F5: the cap is wider than the forehead and was open inside.
- Fix: `hair.py`: closed 6 above the rim with 24 triangles.
- Proof: holes 48 -> 1, the last one was F27. `F21_after.jpg`.
- Rule: a hat that is wider than the head is closed inside its rim.
- Catch it earlier: ray test right after a new hat.

### F22. Head and neck are still one column
- Seen: STOP A, front and back, by the lead. `F22_before.jpg`      Severity: high
- Cause: not the head alone. The collar lay 22 (sides) to 40 (front) too low and the shoulders up to 50 too low, so a long bare neck was in view; and the neck stayed 185 wide where the sprite tapers to 157 to 164. The nape stood 13 too far back.
- Fix: `plain.py`: neckline and shoulders raised 25 to 45 and widened. `sections.py`: egg, widest at the cheeks, narrower towards the collar, nape forward. `head.py`: larger chin, chin crease lower, double chin on the collar, two rolls in the nape. `garment.py`: collar higher at the sides.
- Proof: jaw 186, at the collar 169 (was 185); neckline within a few mm of the sprite. `../stopA2/head_beside_sprite_game_mesh.png`, `F22_after.jpg`.
- Rule: if a head looks like a column, measure where collar and shoulders are before the skull is touched again.
- Catch it earlier: `scripts/headboard.py`: sprite and model head, same scale, four sides, on every head build.

### F23. He looks strict and ten years too old
- Seen: STOP A, front. `F23_before.jpg`      Severity: medium
- Cause: folds beside nose and mouth, brow ridge and bags were cut for a man of fifty; lids nearly closed; nose 15 % too broad.
- Fix: `head.py`: folds and brow ridge about half as deep, lids opened (.0066 up, .0036 down), corners of the mouth 1.4 up, nose 15 % slimmer.
- Proof: `F23_after.jpg`.
- Rule: age sits in the depth of three lines: nose to mouth, under the eye, between the brows. Halve them before anything else.
- Catch it earlier: ask for age and mood of the grey face without showing the sprite.

### F24. Faceted hands, a hole beside the thumb, the thumb closes to a ring
- Seen: both hands open, right hand at the club. `F24_before.jpg`      Severity: high
- Cause: 14-sided tubes without knuckles or nails. In the old rest pose the thumb lay inside palm and index, so its web collapsed as soon as a clip moved it out. In the grip the thumb lay on its edge.
- Fix: `hands.py`: MakeHuman hand (CC0) shaped on the joints of the standing pose, not of the rest pose, plump, with nails, knuckles and creases, then taken back to the rest pose through the inverse of the skin; same joints and names. `handlow.py`: 1,158 triangles per hand. `motion.py`: `THUMB_ROLL` turns the thumb onto its pad, `THUMB_DIR` solved against club and fingers.
- Proof: `grasp.py`: thumb -1.1 in the wood, fingers -.9 to +1.4, thumb 1.0 from the middle finger, 1.6 from the index. `../stopA2/hand_right_open_and_grip.png`, `F24_after.jpg`.
- Rule: model a hand in the pose in which it is seen most, never in a rest pose with crossed parts. A thumb grips with its pad: the nail shows.
- Catch it earlier: hand alone, five sides, open and gripping, before the first clip.

### F25. The belt stands out in a corner at his right hip, the club hangs from nothing
- Seen: side and behind. `F25_before.jpg`      Severity: medium
- Cause: the corner was put there to contain the club's joint at (-279, 11, 858).
- Fix: `gear.py`: belt laid by rays onto tunic and skirt with 6.5 to spare, corner gone; new part `Loop` (strap over the belt and ring, 92 triangles) through which the handle goes. `fixclips.py`, `hang()`: the club turns about the loop.
- Proof: `F25_after.jpg`, `../stopA2/belt_purse_loop_posed.png`.
- Rule: a joint does not decide the shape of the cloth. What hangs needs something to hang from.
- Catch it earlier: belt alone from above.

### F26. The purse floats and tilts under the belt
- Seen: three-quarter. `F26_before.jpg`      Severity: low
- Cause: placed by eye against the old skirt; the straps ended in the air.
- Fix: `gear.py`: back of the purse on the skirt, two straps that lie on the belt and go into the flap; purse as large as on the sprite.
- Proof: `F26_after.jpg`.
- Rule: hang things in the order belt, strap, bag, and measure the gap at each of them.
- Catch it earlier: with the belt picture of F25.

### F27. A dark opening between collar and neck in Attack and in the corpse
- Seen: from behind and above, Attack from frame 18, Dead. `F27_before.jpg`      Severity: medium
- Cause: a real opening, not a shadow. The collar was rigid on the chest, the neck leans away with the head, and the collar had no floor: one looked past the neck into the empty tunic (one hole in the ray test).
- Fix: `garment.py`: the shirt goes on inside the collar down to the neck (one row, 56 triangles). `assemble.py`: collar rows follow the neck by 12 to 62 %.
- Proof: ray test 1 hole -> 0 (3.99 million rays). `F27_after.jpg`.
- Rule: every collar needs a floor of cloth or skin inside, and leans a little with the neck.
- Catch it earlier: look into the collar on the frame with the most bent head.

### F28. The game mesh has no folds left
- Seen: three-quarter and back, LOD0. `F28_before.jpg`      Severity: medium
- Cause: rolls and folds existed only in the detailed mesh; the game mesh was laid over the smooth body.
- Fix: `cloth.py`: rolls go round to the flanks. `plain.py`: folds at elbow and armpit in the sleeve rings, soft vertical pleats in the skirt rings (9 to 26).
- Proof: `F28_after.jpg`. No extra triangles.
- Rule: whatever shows in the outline belongs into the game mesh, the rest into the normal map.
- Catch it earlier: always put game mesh and detailed mesh side by side at the grey stop.

### F29. The club is a spoon
- Seen: beside the sprite. `F29_before.jpg`      Severity: low
- Cause: thick end too short and too thin.
- Fix: `plain.py`, club rows: shoulder at 216 to 262, knob radius 48 at 357 to 400. Handle, grip and reach unchanged, 380 triangles.
- Proof: `F29_after.jpg`.
- Rule: lay the weapon alone over the sprite at the same scale.
- Catch it earlier: with F13.

### F30. The hair ends in a ruled line
- Seen: temples and nape, LOD0. `F30_before.jpg`      Severity: low
- Cause: the uneven edge existed only as single hairs in the detailed mesh.
- Fix: `hair.py`: 45 columns with an uneven lower edge of small tufts, 440 triangles, 5,200 more hairs over the shell.
- Proof: `F30_after.jpg`.
- Rule: the edge of the hair is modelled, not painted.
- Catch it earlier: nape at 1 m, game mesh.

### F31. The left forearm is 13 % too thin
- Seen: `thickness.py`. `F31_before.jpg`      Severity: low
- Fix: `plain.py`: left +10 %, right +2 %.
- Cause: only the right one had been measured.
- Proof: 0 % at the left, -3 % at the right. `F31_after.jpg`.
- Rule: a sprite is not symmetrical: measure both sides.
- Catch it earlier: `thickness.py` prints both.

### F32. The club goes into skirt and belt
- Seen: Death 17 (21 deep), Jog (12), Walk (9), Hit (9). `F32_before.jpg`      Severity: medium
- Cause: the club followed the pelvis with a fixed angle, the skirt swings against it.
- Fix: `fixclips.py`, `hang()`: on every frame the club is turned outwards about the loop until it is 6 clear of cloth, purse and belt, smoothed over time.
- Proof: nearest distance per clip in `../stopA2/club_distance.txt`; `F32_after.jpg`.
- Rule: a hanging thing gets its angle from the cloth, frame by frame. Prove the test itself: push the club 50 into him and see that it reports.
- Catch it earlier: `touch.py <clip>` for all clips.

### F33. The purse sinks into the skirt at every step
- Seen: found by number while checking F26: 70 to 78 deep in Walk, Jog and Hit; no gate looks at it. `F33_before.jpg`      Severity: medium
- Cause: rigid on the pelvis while the skirt is pushed forward by the leg.
- Fix: `fixclips.py`, `ride()`: the purse turns about the belt line until its back lies on the cloth; lying down the floor wins. `assemble.py`: the straps belong to the belt above and to the purse below.
- Proof: as deep as in the stand (8 to 10) in Walk and Jog, 16 in Hit, 18 in Fidget; 24 to 38 for five frames in Attack (25 to 29) so that the club passes; 54 in the corpse, he lies on it. `F33_after.jpg`.
- Rule: bags, tabs and belt ends ride on the skirt. Measure everything that hangs, not only the weapon.
- Catch it earlier: distance of every hanging part to the skirt, all clips.

### F34. Black dots in the corners of the mouth
- Seen: close picture of the detailed head. `F34_before.jpg`      Severity: low
- Cause: the lips were closed point by point, but behind the last pair the subdivided surface kept a round hole of 1.6. It would have been baked as a black dot.
- Fix: `head.py`: the last 4 beside the corner are pressed onto the line of the lips.
- Proof: `F34_after.jpg`.
- Rule: look at both corners of mouth and eyes at 10 cm before the bake.
- Catch it earlier: `F34` view as a fixed picture of every head.

### F35. My own fix F22 brought the chin into the collar when he looks down
- Seen: `look_check.py` with its standard turns, after F22; STOP A was better there because the collar lay lower. `F35_before.png` is STOP A, `F35_after.png` now, both at the limits of the game      Severity: medium
- Cause: the collar went up 25 to 45, the double chin belonged wholly to the head.
- Fix: `assemble.py`: in front the change from neck to head lies 17 to 26 higher, the front of the collar follows the neck by up to 60 %.
- Proof: clean at 25 degrees to the side and 12 up or down, which is all the game allows him (`look:` in `actors.yml`), `F35_after.png`. Beyond that it is not solved: at 20 to 30 down the chin still cuts the collar (`../stopA2/look_check.png`). Whoever raises `max_pitch_degrees` has to come back here.
- Rule: a fix of one place gets the tests of its neighbours. Test head turns at the limits of the binding first; the standard turns of the tool (60 and 30) are far beyond them for most humanoids.
- Catch it earlier: read `max_yaw_degrees` and `max_pitch_degrees`, give them to `look_check.py --turns`.

### F36. Green dots in the golden hem
- Seen: Attack 18, Hit 10, close. `F36_before.jpg`      Severity: low
- Cause: the lining lay 9 to 16 behind the trim; where the skirt bends it came through.
- Fix: `garment.py`: 12, 19 and 25 behind it.
- Proof: `F36_after.jpg` (a small difference); by number the lining stays 5 behind the cloth in Standing, Walk, Fidget, Hit and Attack. In 4 frames of Jog and 12 of Death a point still comes up to 7 through at a sharp fold; in the pictures of the worst frames it shows only from below, inside the hem (`../stopA2/lining.txt`).
- Rule: lining needs 2 % of the length of its columns as distance.
- Catch it earlier: hem at 50 cm on the frame with the widest step.

### F37. The left thumb is inside the hand
- Seen: found by number: 11 to 13 deep in Jog, Attack, Hit and Death, the right one in Death. `F37_before.jpg` (old hands, same angles)      Severity: high
- Cause: the clips keep thumb angles made for the old rest pose, in which the thumb lay in the index. My new hand made it visible.
- Fix: `fixclips.py`, `thumbs()`: on the frames concerned the thumb goes towards its pose in the stand by the smallest share that frees it.
- Proof: `../stopA2/thumbs.txt`. `F37_after.jpg`.
- Rule: after new hands test thumb against hand on every frame of both hands. A grip test sees one hand in one pose.
- Catch it earlier: `scripts/thumbtest.py`.

### F38. Widths fit, but the back is a hump and the club hangs too far in front
- Seen: outline laid over the sprite, side. `F38_before.jpg`, `../stopA2/outline_over_sprite.png`      Severity: medium
- Cause: widths were compared, not positions: upper back 20 to 34 too far out, upper chest 38, club 80 too far forward.
- Fix: `plain.py`: back 21 to 26 in, chest up to 22 in. `gear.py`: loop 100 further back, behind the hand as on the sprite.
- Proof: shoulders at 1,360 +20/+14 -> 0/0, upper arm +22/-4 -> 0/-6, elbow +34 -> +8. `F38_after.jpg`.
- Rule: width and position are two checks. Lay outlines over each other at equal height, front and side.
- Catch it earlier: `scripts/outline.py` at the first grey stop.

### F39. The belt stands off the back like the rim of a tray
- Seen: lead's film, Attack 8 to 14 at 35 degrees, Death 12 to 20. `F39_before.jpg`      Severity: high
- Cause: two. The back of the tunic was bound to the joint of the belly, so it left the belt when he leans. And already in the stand the waist of the skirt had a radius of 169 behind, the tunic 151: the belt is laid round the larger of the two.
- Fix: `assemble.py`: behind and beside him the cloth above the belt (below 1,075) hangs on the pelvis. `plain.py`: waist of the skirt behind 12 to 21 in; the belt followed by itself (`gear.py` lays it by rays).
- Proof: belt's inner upper edge to the tunic, sides and back, all frames of all clips: up to 28 -> 8.7 mm. `F39_after.jpg`, `scripts/gapb.py`.
- Rule: at most 10 mm between a belt and the cloth above it, on every frame. Measure it in the stand first, then look for the joint.
- Catch it earlier: first grey stop, camera from behind and 20 degrees above.

### F40. He looks cross
- Seen: beside the sprite. `F40_before.jpg`      Severity: medium
- Cause: brows sloped down to the nose, a fold between them, thin lips.
- Fix: `head.py`: inner ends of the brows 2 higher, ridge and fold flatter, upper lid higher, lips fuller, a deeper line between them, second chin flatter.
- Proof: `F40_after.jpg`.
- Rule: compare the slope of the brows with the sprite before anything else in the face.
- Catch it earlier: head beside the sprite at equal size.

### F41. The chin bulges forward once more below the mouth
- Seen: profile. `F41_before.jpg`      Severity: medium
- Cause: the front of the section stayed at -135 down to the collar.
- Fix: `sections.py`: from the mouth to the collar one slope, -135 at 1,540 to -90 at 1,450.
- Proof: difference to the sprite's profile at five heights below the mouth 6 to 12 -> 0 to 6 mm. `F41_after.jpg`.
- Rule: the profile is a list of numbers too; compare it row by row (`scripts/headboard.py`).
- Catch it earlier: the same table at the first grey stop.

### F42. Ankles too thin from the side, a roll above the belt behind
- Seen: outline over the sprite. `F42_before.jpg`      Severity: medium
- Cause: creases cut into the shaft instead of lying on it; the roll was a leftover of the simulated cloth.
- Fix: `plain.py`: boot rings 6 to 12 deeper (front up to 1.72, back 1.24), back at 1,035 to 1,130 26 to 31 in.
- Proof: ankle -29 -> -7 %, belly from behind +20 -> +8 mm. `F42_after.jpg`.
- Rule: front and side separately; the front was right within 2 % all the time.
- Catch it earlier: `scripts/thickness.py` side rows.

### F43. Corpse: thumb 20 and end of the belt 5 below the floor
- Seen: lead's measurement. `F43_before.jpg`      Severity: medium
- Cause: the floor test knew only the boots.
- Fix: `fixclips.py`, `lay()`: the thumb turns up about its root (16 degrees), the end of the belt is lifted.
- Proof: lowest point of every part on every frame above -0.6 mm, `scripts/under.py`. One rest: the skirt of the corpse at -2.2. `F43_after.jpg`.
- Rule: floor test over every part, not over the feet.
- Catch it earlier: `under.py` after every change of a clip.

### F44. The skirt hangs too far forward
- Seen: outline over the sprite, 18 to 38. `F44_before.jpg`      Severity: low
- Fix: `plain.py`: below the hips 14 back. The stance stays, so half of the difference stays.
- Proof: side at 650: -30/+18 -> -22/+14, at 450: -36/+38 -> -22/+20. `F44_after.jpg`.
- Rule: move the cloth, not the feet, when the clips are accepted.

### F45. The blow jumps: the hand goes from 3 to 11 m/s in five frames
- Seen: by number, rule 15 of the final reviews (accepted models peak at 7 to 10). No picture: the way of the hand is the same.      Severity: medium
- Cause: the donor's blow was shortened to 1.467 s, all of it in the swing.
- Fix: `fixclips.py`: frames 9 to 17 of the same way at other times, so that the speed rises evenly. Hit frame 17 (0.567 s), length and pose at the hit unchanged.
- Proof: hand 11.1 -> 9.7 m/s at the hit, rising 2.8, 3.0, 4.9, 6.6, 7.9, 8.8, 9.2, 9.7; after the hit no frame stands still (0.8 m/s or more up to frame 37).
- Rule: print the hand's speed per frame. A smooth rise to the hit, 7 to 10 m/s.
- Catch it earlier: with the first film of the attack.

### F46. The knee comes through the skirt when he kneels
- Seen: Death 13 to 14 in front, 17 to 20 at his left side, by looking for something else. `F46_before.jpg`      Severity: medium
- Cause: F42 made the boots thicker, `around()` still had the old radii and did not count the knee itself; F15's check looked at the strip pictures only.
- Fix: `fixclips.py`: radii of the legs 108/100/88, the knee counts, the neighbours of a pushed joint go along (else the hem is torn up into an ear). `assemble.py`: the leg above 430, which nobody sees, 11 % thinner.
- Proof: deepest point of the cloth inside a leg 17.6 -> 5.3 mm on one frame, hidden; nothing in the stand, walk, idle, attack, hit, corpse. `scripts/legs.py`. `F46_after.jpg`. A small ear at the hem stays on Death 16 to 22.
- Rule: test the cloth's faces, not only its points, against the closed legs by ray parity.
- Catch it earlier: run `legs.py` whenever boots change.

### F47. Plain, smeared cloth and skin: few texels and one picture for many parts
- Seen: beside the accepted models, `F47_before.jpg`      Severity: high
- Cause: Astra's paint was laid over the whole figure at once; belt, purse, sleeves and collar hid each other and got what was left.
- Fix: new UVs (`scripts/freeze2.py`, `claude_shared/uv_atlas.py`: head 1K, body 2K, club 512). 13 sets of parts in 4 views = 52 pictures, one view per picture (`scripts/views2.py`, `codex_repaint.sh`, brief `references_repaint/CODEX_BRIEF.md`), projected (`project2.py`), merged and graded (`compose2.py`, `tune2.json`), packed (`pack2.py`).
- Proof: atlas body 78.1 %, head 73.3 %; fragments 0.2 and 0 %; stretch p90 1.19 and 1.12; outline of the painted pictures on the renders 0.995 to 0.998. `F47_after.jpg`.
- Rule: a part that is hidden by another one gets its own set. The render of a set carries every fold and stitch of the detailed mesh, then the painter keeps to it.
- Catch it earlier: count the pictures; under 28 for a clothed human is too few.

### F48. Normal map upside down
- Seen: by reading, no picture: Astra's `bake.py` wrote the second axis along +v, so relief must look dented when lit from above (rule 13).      Severity: high
- Fix: `scripts/tx.py`, `encode()`: green points up in the picture, against v. `scripts/bump2.py` writes two domes and a dent on a grey copy.
- Proof: in the game, with light from the upper left, the domes are light at the upper left and the dent dark there: `review/claude/stopB/bump_test_game.png`.
- Rule: bake two domes and a dent and look at them in the game before any other baking.

### F49. Paint and bake cannot reach the thumb
- Seen: first pictures of the hands: the thumb lies inside the index finger in the rest pose.      Severity: medium
- Fix: `scripts/palms.py`: hands are baked and painted in the pose of the stand, where fingers and thumb are free; UVs and weights stay. Two sets of hands, the second turned by 45 degrees.
- Proof: seen well 0.88 of the skin with one set, 0.93 in the second; hands in `review/claude/stopB/painted_details.png`.
- Rule: paint a part in the pose in which one can look between its pieces.

### F50. Dotted dark lines along the borders of the UV pieces
- Seen: red tunic, his left chest, first painted round in the game. `F50_before.jpg`      Severity: medium (my own fault)
- Cause: texels whose middle lies outside the triangle, but which the triangle touches, stayed black; the mask of the tiers was even softened there.
- Fix: `compose2.py`: every map is filled from the nearest own texel first, then `gutter_fill`; the mask is not blurred.
- Proof: `F50_after.jpg`.
- Rule: look at the red or violet tier for lines; green hides them.

### F51. Colours two to four times lighter than the sprite
- Seen: in the game beside the original sprite, same place, same light. `F51_before.jpg`      Severity: high (first round of my own paint; Astra's was judged in the viewer too)
- Cause: colours chosen in a viewer. In the game the sky adds light to dark materials.
- Fix: `render original_sprites x1` at the same spot, median of the same areas, factor into `tune2.json`.
- Proof: brightness against the sprite: green chest 1.80 -> 1.35, violet 2.31 -> 1.45, red 2.71 -> 1.49, hem 1.79 -> 1.37, belt 1.46 -> 1.19, cap 1.25 -> 1.12, boot shaft 4.23 -> 1.93, face 0.82 -> 1.03, hands 1.08; at the end violet 1.61, red 1.55 (chest). `F51_after.jpg` (own renderer; the game pictures are `review/claude/stopB/game_day_near.png`).
- Rule: 1.0 to 1.5 times the sprite for cloth, 0.9 to 1.1 for skin. Measure it, `scripts/gm.py`.
- Catch it earlier: first round of paint, before any fine work.

### F52. Beard shadow in the wrong place, hair without its dark edge
- Seen: sprite's head at 40 times. `F52_before.jpg`      Severity: medium
- Cause: "stubble on the lower face" was taken from words. On the sprite the chin itself is light; the shadow starts under the crease below it and covers the double chin and the throat.
- Fix: `compose2.py`, `tune2.json` (`shave.crease` 1.512): 30 % on chin and jaw, full below the crease. Hair redder, darker toward the lower edge behind; the cap has three paler strips in front and dark edges; lips warm brown, eyes dark green.
- Proof: `F52_after.jpg`.
- Rule: list the marks of the sprite's head at 40 times, one line each, before painting.

### F53. Skin too smooth for its brightness (wax)
- Seen: `wax_probe.py` on my own paint beside three accepted models. `F53_before.jpg`      Severity: medium
- Cause: grading to a light skin colour keeps the absolute contrast of the pores, so the relative one falls: fine detail 4.4 at a brightness of 153 (0.029); accepted heads have 0.041 to 0.063.
- Fix: `compose2.py`, `tune2.json` (`detail`: face 1.0, hands 0.6, hair 0.4): the fine part of the painted picture itself is doubled. No noise is added.
- Proof: fine detail 7.45 at 150 (0.050), `review/claude/stopB/wax_beside_accepted.txt`. `F53_after.jpg`.
- Rule: divide the fine detail by the brightness before comparing skins.
- Catch it earlier: `wax_probe.py` with the accepted models in the same run.

## First final review, round 1 (27 December 2026): the 18 points of `review/final/merged_1.md`, sections A and B

"Reviewer" means the merged list of the three reviewers. Every pair is `review/claude/fixes/F<n>_before.jpg` (STOP B) and `F<n>_after.jpg` (STOP C1), the same view and frame.

### F54. Gold rope round the neck instead of a flat band in a wide V
- Seen: reviewer, beside the sprite.      Severity: high
- Cause: the trim was modelled as a thick roll and the neckline cut 232 mm wide and 154 mm deep; the sprite shows 336 and 212.
- Fix: `plain.py` (points of the neckline), `garment.py` (flat braid 0.6 mm in relief, section 18 x 5 mm; collar as two open wings with a notch in front and at the nape, 13 mm lower at the shoulders).
- Proof: `review/claude/stopC1/outline_over_sprite.png`.
- Rule: measure width and depth of a neckline on the sprite in parts of the body height before modelling the trim.
- Catch it earlier: lay the outline of the trim, not only of the body, over the sprite.

### F55. On the corpse the collar cuts through the neck or stands off it
- Seen: reviewer, in Dead.      Severity: medium
- Cause: the rows near the trim already had a third of the neck's weight, the free edge only 0.40: the collar was pulled at its foot and stood still at its edge.
- Fix: `assemble.py`: Neck 0 to 0.16 in the three rows at the trim, 0.50 to 0.70 in the free ones, more at the nape.
- Proof: `F55_after.jpg`, `F74_before.jpg`/`F74_after.jpg` (nape), `corpse_and_armholes.png`.
- Rule: a loose collar needs weights of the neck, rising towards the free edge.
- Catch it earlier: look at the collar in the frame with the largest turn of the head.

### F56. Jowls and second chin too narrow, chin and collar meet in two bumps
- Seen: reviewer, front and profile.      Severity: medium
- Cause: the sections of the head at the jaw were 10 to 14 mm too narrow on each side; a crease was cut under the chin.
- Fix: `sections.py` (jowls, one curve from chin to collar), `head.py` (crease 3.4 to 1.9 mm).
- Proof: `head_six_sides.png`.
- Rule: judge the fat of a face at the outline from the front, not at the shading.
- Catch it earlier: read the width of the head at five heights on the sprite.

### F57. Hands too small, fingers short and curled in the stand
- Seen: reviewer.      Severity: high
- Cause: hand of 169 mm on a man of 1.74 m, most of it missing in the fingers.
- Fix: `newbones.py` (hand 190 mm, finger segments x 1.20, free fingers nearly straight), `hands.py`, `motion.py`; right forearm to the girth of the left (`plain.py`).
- Proof: `hands_and_wrists.png`.
- Rule: longer finger bones change every clip and the grip: move the joints in one place (`newbones.py`) and fit the grip again.
- Catch it earlier: hand length over face height on the sprite.

### F58. A cut edge of the wrist lies in front of the cuff; the wrist bends back too far in Hit
- Seen: reviewer (cut edge, Hit); the bend was seen by me.      Severity: medium
- Cause: the closed end of the sleeve lay at the wrist joint, so a bent hand lay on it. The bend of 52 degrees came with the clip.
- Fix: forearm 6 to 8 cm into the sleeve, cuff as an open ring 25 mm higher (`plain.py`); `fixclips.py wrists()` eases the bend in Hit to at most 32 degrees.
- Proof: `cuffs.png`, `hands_and_wrists.png`.
- Rule: a cuff is a real opening with something inside.
- Catch it earlier: look into both cuffs in the clip with the largest bend of the wrist.

### F59. Hair ends too high at the nape, with a thick step at its edge
- Seen: reviewer.      Severity: medium
- Cause: the line at the nape was 31 mm too high; the shell kept its thickness up to the edge.
- Fix: `hair.py`: nape at 1.5795 m as an even arc, thickness runs out to zero, one slanting line from the cap to the top of the ear in place of two small points.
- Proof: `head_six_sides.png`.
- Rule: a hair shell must end in the skin.
- Catch it earlier: view the edge from below behind the ear.

### F60. The gold ring of the armhole breaks up when the arm rises
- Seen: reviewer, Attack 0.40 to 0.70 s.      Severity: high
- Cause: the ring stood still on the chest while the arm rose by up to 135 degrees; all the turn fell into two rows of cloth.
- Fix: `assemble.py armhole()`: one closed ring on the joint Clavicle; `newbones.shoulders()` turns that joint half way with the arm.
- Proof: `armhole_right.png`, `armhole_left.png`.
- Rule: share the turn of an arm between chest, ring and sleeve.
- Catch it earlier: look at the armhole from below at the highest point of the arm.

### F61. Club: grip bent, no groove, ball and end unclear
- Seen: reviewer.      Severity: medium
- Cause: the old profile ran from the handle into the head without groove or ball (`plain.py`, `cut(...)`).
- Fix: `plain.py`: straight grip, straight thicker part (223 to 329 mm), groove at 340, ball to 443, clean end.
- Proof: `F61_after.jpg`.
- Rule: read a tool's profile from the sprite in lengths along its axis.
- Catch it earlier: club alone beside the sprite, both upright.

### F62. Cap too shallow at the back
- Seen: reviewer.      Severity: low
- Cause: the brim (`tilt` in `hair.py`) fell by only 3.5 mm towards the back.
- Fix: `hair.py`: brim 12 mm lower at the temples and behind.
- Proof: `head_six_sides.png`.
- Rule: compare a cap from behind as well.
- Catch it earlier: the back view of the sprite.

### F63. Jagged outline of the boot folds and the hem
- Seen: reviewer.      Severity: medium
- Cause: probably the relief of the folds, finer than the rows of the game mesh can carry; the hem took over single points of the simulation.
- Fix: folds 3.4 to 2.4 mm and smoothed along the shaft, hem smoothed to one line, gold also 5 cm inside.
- Proof: `skirt_behind_and_side.png`.
- Rule: relief below the spacing of the vertices belongs into the normal map.
- Catch it earlier: look at the outline against a plain ground.

### F64. Black notch or flap inside the elbow
- Seen: reviewer.      Severity: medium
- Cause: probably the elbow folds, deeper than the cloth had room for when it closes.
- Fix: `plain.py`: folds shallower and not the same left and right.
- Proof: `F64_after.jpg`. Not gone altogether: in Attack 17 to 23 the left elbow closes to a crease with two dark bits of a few millimetres, seen from his left at close range.
- Rule: folds in the bend of a joint must be shallow in the rest shape.
- Catch it earlier: the frame with the most bent elbow, from inside.

### F65. After the hit the club hangs still, then hooks back
- Seen: reviewer, beside `mer1ate0` and `mer1atf0`.      Severity: high
- Cause: from frame 23 on the club was blended straight down to the belt, in front and outside (`blow.py` of STOP B), so the sweep stopped.
- Fix: `blow.py`: own curve (`SWEEP`) across the chest to the left shoulder and in one arc back to the belt, speed by `steps()`.
- Proof: `attack_beside_sprite.png`, `attack_speed.png`. The wrist keeps 73 to 82 % of its speed per frame, the knuckles 80 to 97 % at first and 60 and 63 % in frames 21 and 22, where the hand turns over. A slower fall (`KEEP` from .84) was tried: the wrist kept 76 to 88 %, but the knuckles slowed down and sped up again, so it was not taken.
- Rule: plan the way after the hit as carefully as the blow.
- Catch it earlier: draw the speed of the hand frame by frame.

### F66. He bows by 40 to 49 degrees in the blow
- Seen: reviewer.      Severity: high
- Cause: lean of the slim donor taken in full.
- Fix: `blow.py` `LEAN` 0.5, more turn of trunk and hips. Largest lean now 24 degrees, turn 104.
- Proof: `attack_frames_front_and_side.png`, `energy.txt`.
- Rule: a fat man strikes from the turn, not from the bow.
- Catch it earlier: side view beside the sprite.

### F67. The back of the skirt bends in behind the knees
- Seen: reviewer, Attack and Hit.      Severity: medium
- Cause: the skirt joints behind followed the thighs.
- Fix: `newbones.seat()`: the back panels hang from the seat; `fixclips.py tall()` lifts Hit by 54 mm, the hips sink half as deep in Attack. In front the cloth now hangs down from the knee instead of running back to the shin, and the clearance about the knee is 92 (Attack) and 101 mm (gaits, Hit) instead of 108 and 110.
- Proof: `skirt_behind_and_side.png`, `legs.txt`.
- Rule: cloth is held by the highest point below it and hangs from there.
- Catch it earlier: side view of every clip, only the outline of the skirt.

### F68. The club is taken from and put back into the loop without a hand on it
- Seen: reviewer.      Severity: high
- Cause: the hand closed three frames too late.
- Fix: `blow.py` `grasp_at`, `slide`, `ON` = 3, `OFF_` = 40; the empty ring has its own hinge and lies on the belt. The closing hand draws the club 8 degrees off the skirt so that the fingers have room.
- Proof: `F68_after.jpg`, `touch.txt`.
- Rule: hand closed first, then the thing moves.
- Catch it earlier: frames 2 to 5 at large size.

### F69. Death: the club leaves its loop while he still stands, later it hangs in the air
- Seen: reviewer; the second part (166 mm under the floor and in the air at the end) in my own gates.      Severity: high
- Cause: the club had its own key frames; and `upright()` also turned the last frame, from which `club()` takes the lying pose.
- Fix: `fallen.py`: in the ring until frame 28, then it slips out and falls beside him; `upright()` ends at frame 28.
- Proof: `death_behind_and_side.png`; fix log of the clips: "lowest 0.0".
- Rule: a step that reads the last frame as its goal must run on an untouched last frame.
- Catch it earlier: print position and lowest point of a dropped thing after every run.

### F70. Kneeling: the skirt is an open barrel with two soles in it
- Seen: reviewer, from behind.      Severity: high
- Cause: the skirt kept the form of the stand while the legs folded.
- Fix: `fallen.py` `legs`, `cloth_down`, `knee`, `floor`: lower legs flat with the feet turned out, cloth spread on the floor round him; a lid inside as a fan round one middle point.
- Proof: `death_behind_and_side.png`.
- Rule: a long skirt needs its own poses for kneeling and lying.
- Catch it earlier: Death from behind at every third frame.

### F71. Corpse: feet stand on their toes, hem in the hollow of the knees
- Seen: reviewer.      Severity: medium
- Cause: probably the feet of the clip, which was made for a body lying on its toes.
- Fix: `fallen.py frame_foot()`: feet outward and down, hem on the calves.
- Proof: `corpse_and_armholes.png`.
- Rule: a lying man's feet fall outwards.
- Catch it earlier: the corpse from above.

### F72. A shelf of cloth above the belt behind him in Hit and Attack
- Seen: by me, with the bands in their own colour.      Severity: medium
- Cause: the cloth went over from the pelvis to the belly and chest joints within 90 mm; when he turns, all of the shear fell into two rows.
- Fix: `assemble.py`: the same change over 205 mm.
- Proof: `hit_three_sides.png`, `F72_after.jpg`; the gap at the belt did not grow (`belt_gap.txt`).
- Rule: the height over which two joints share cloth should be as large as the sideways way between them.
- Catch it earlier: the back in the frames with the largest turn between hips and chest.

### F73. The thumb stands off the closed fist in Attack
- Seen: by me, `work/tmp/look1.png` (Attack 17). It came with the longer fingers of this round (F57); STOP B did not have it, so the picture "before" shows a good fist too.      Severity: medium
- Cause: two. The grip had been fitted against an old offset of the club in the hand (`grasp.py` and the fitting script had 42.5/-55.2 instead of 37.9/-65.7). And `fixclips.py thumbs()`, which frees a thumb that lies in the fingers, opened the gripping thumb all the way.
- Fix: `motion.py` angles fitted against the true offset (`work/tmp/gripfit2.py`): fingers 0.8 to 1.1 mm in the wood, thumb 1.4; `thumbs()` leaves the right hand alone while it holds the club.
- Proof: `F73_after.jpg`, `grasp.txt`.
- Rule: a gate takes its numbers from the script that makes the clip, never from a copy.
- Catch it earlier: the fist from three sides after every change to the hands.

### F74. A small black slit in the throat of the corpse
- Seen: by me, Dead from his left (`work/tmp/look3.png`).      Severity: low
- Cause: my own F55: with more weight of the neck in front as well, the wing of the collar came through the skin under the chin, and its back face is not drawn. It looked like a hole in the skin; a ray through the place (`work/tmp/hole.py`) named the collar.
- Fix: `assemble.py`: in front the collar keeps 0.67 to 0.81 of the neck's weight, only sides and nape have more. The skin of the throat goes over between chest, neck and head within 78 and 90 mm instead of 53 and 63: 11 instead of 18 skin faces turn inside out in Dead, all under the collar.
- Proof: `F74_after.jpg`. (The picture "before" is STOP B: there the collar gaped black at the nape, which F55 closed.)
- Rule: ask with a ray which part a dark spot belongs to before repairing the part beside it.
- Catch it earlier: the throat of the corpse at large size after every change to the collar.

## Corrections of STOP C1 (27 December 2026): the six points of `review/final/lead_answer_C1.md`

"Before" is `work/stopC1_state/`.

### F75. The skirt makes a pointed corner over the front knee and runs back to the shin below it
- Seen: by me and by lead F, Attack 10 to 30, Hit 6 to 16, Jog 0/8/10/18, from the side.      Severity: medium
- Cause: two things. The knee pushed only the middle joint of a panel out (up to 130 mm), the joint above it hardly and the one below less. And the share of the three joints ran down the cloth in straight pieces, so the whole bend sat in one row.
- Fix: `fixclips.py bow()`: the upper joint takes at least 52 % of the push of the middle one, the lower one all of it, and then the posed cloth itself is measured: the hem is moved out until no row below the knee stands further back than the knee. `assemble.py`: the shares of the joints follow a curve (rows 3 to 7).
- Proof: `F75_after.jpg`; from the knee down the cloth hangs or runs slightly forward.
- Rule: a cloth panel with few joints needs a rule for the joint above and the joint below the one that is pushed.
- Catch it earlier: the side view of every clip at the frame with the highest knee.

### F76. A dark notch in the inner elbow
- Seen: by me and by lead F, left arm in Attack 17 to 23.      Severity: medium
- Cause: when the arm bends to 70 or 90 degrees the rows of the sleeve on the inner side overtake one another by up to 17.8 mm (130 places in the sampled frames), and the game shows nothing where a face is turned over.
- Fix: `scripts/elbow.py` moves the points of rows 6 to 14 as little as possible (3.4 mm on average, at most 17.9) so that in 60 frames of all clips every row stays in front of the one before it along the arm. A small least squares problem, 3 seconds. `assemble.py` adds the result to the game mesh and, through the place on the game mesh each point lies on, to the detailed mesh.
- Proof: `F76_after.jpg`; overtaking rows 130 -> 0, smallest distance 3.1 mm.
- Rule: solve such a fold over all frames at once. Shifting weights or single rows by eye cures one frame and breaks the next (F69, F71).
- Catch it earlier: the smallest step along the arm between two rows, over all frames.

### F77. The corpse: a sharp corner of cloth hangs from the tunic under the right arm
- Seen: by me and by lead F, Dead and Death from about 32, from his right.      Severity: medium
- Cause: the joint of the belly kept its bend forward (31 degrees against the spine) while the chest bent back over it. 180 mm of cloth between belly and chest stood in 20 mm and hung out below.
- Fix: `fallen.py belly()`: from frame 25 to 34 the belly turns with the spine and is pushed up by the floor by what it would sink in (at most 52 mm).
- Proof: `F77_after.jpg`; tunic never below 2 mm.
- Rule: print which way every joint of the trunk points in the last frame; two neighbours that differ by 40 degrees make a fold somewhere.

### F78. The collar of the corpse stands open at the nape
- Seen: by me and by lead F, Dead from the head.      Severity: low
- Cause: the neck joint lay 130 mm lower than the chest and its bone was 38 mm longer than at rest; the back of the collar followed it only by half.
- Fix: neck 52 mm higher from frame 29 to 37 (head and cheek stay on the floor), the back of the collar follows the neck by up to 97 % (`assemble.py`).
- Proof: `F78_after.jpg`: the collar lies on the nape. Beside the neck, on the upper side, it stays open as a wide neckline does.

### F79. Boot and calf in the skirt while he goes down and on the corpse
- Seen: by the gate `legs.txt`: 23.3 mm at Death 18, 21.5 mm on the corpse, 3.7 mm at Jog 15.      Severity: medium
- Cause: the clearance worked with the axis of the leg and a radius, for points of the mesh only. Between two points, and where the calf is thicker than the radius, the cloth still went through.
- Fix: `fixclips.py clear()`: measured on the faces exactly as the gate does it, all 36 joints of the skirt share the smallest move that puts every point 3 mm outside the boot and no point under the floor. At most 39 mm, 6 rounds.
- Proof: `legs.txt`: 0.0 mm in every clip.
- Rule: repair with the same measure the gate uses.

### F80. The dark ring round the wrist
- Seen: by lead F, both cuffs in every view.      Severity: medium
- Cause: 13 mm between wrist and edge of the cuff, a clay picture shows the inside black.
- Fix: `assemble.py tailored()`: edge and inside of the cuff 11 and 10 % narrower, the outside 4 to 5 %: the gap is 8.5 mm. The inside is painted dark brown (`compose2.py`, `cuff_in`).
- Proof: `F80_after.jpg`; hands and cuffs in `touch.txt` as before.

### F81. One spot at the head to see through
- Seen: by the gate: 9 of 4.1 million rays at the edge of the hair (Dead 7, Hit 1, Death 1).      Severity: low
- Cause: the lower edge of the hair shell stood up to 2.5 mm off the skin of the game mesh (it lies on the skin of the detailed mesh, which differs by that much).
- Fix: `assemble.py tucked()`: the edge ends 2 mm inside the skin of the game mesh.
- Proof: `see_through.txt`: 0 holes in 4.1 million rays.
- Rule: parts that touch must be fitted to the mesh that is shipped, not to the detailed one.

### F82. The brows are smudges with a seam line, the lips look like lipstick (R1-6, R1-10)
- Seen: by the reviewers, face from the front.      Severity: medium
- Cause: the automatic charts ran borders up the forehead, beside the nose and through the corner of the mouth, and each brow was put together from two pictures.
- Fix: `freeze2.py face_first()`: face, neck, ears, cap band, crown and hair are cut by hand, the front of the face is one chart (use 65.4 %). The front picture alone gives eyes, nose, mouth and the whole brow (`project2.py`). Brows are toned like the skin round them, so their ends stay as soft as painted. Lips: skin tone with a little brown.
- Proof: `../stopC2/head_six_sides.png`, `../stopC2/game_faces.png`.
- Rule: cut the face before the atlas tool may; no automatic score knows where a brow is.
- Catch it earlier: colour the charts on the head and look at it from the front (`work/tmp/charts.py`).

### F83. No shaven shadow, hair ends like a cut-out (R1-7)
- Seen: by the reviewers.      Severity: medium
- Fix: brief and `compose2.py`: grey-brown shadow with fine stubble on lip, chin, jaw and second chin. The short hairs beyond the edge of the hair ride on the skin in the bake (`bake2.py`, `RIDE`), so the painter saw them and drew single hairs. The baked relief of the hair is taken back to a third: it had made speckle out of the combed strands.
- Proof: `../stopC2/head_six_sides.png`.

### F84. The wool is a coarse net that changes its size from part to part (R3-6)
- Seen: by the reviewers.      Severity: high
- Cause: every picture had its own threads, as large as the painter liked, and they met at the borders of the views.
- Fix: the pictures no longer give threads. `weave.py` lays warp and weft out in millimetres on the cloth, `compose2.py threads()` takes them from one painted swatch: 2.6 mm a yarn on chest, shoulder, sleeve and skirt, contrast 9 %. The views give folds and mottling only; patches of another green are brought nearer to the middle one.
- Proof: `../stopC2/weave_close.png`.
- Rule: a pattern with a size belongs to the cloth, not to the picture.
- Catch it earlier: chest, shoulder, sleeve and skirt at the same scale side by side.

### F85. Violet and red too bright by day, black in the tomb (R3-4)
- Seen: by the reviewers: 1.6 to 1.8 times the sprite.      Severity: high
- Fix: ramps of `mer1_b` and `mer1_c` in `tune2.json`: darker middle, more saturation. My first try also flattened the ramp (lighter darks, darker lights) and that took the folds away in the tomb; the slope is back near 1 and the wool has 20 % more contrast between fold and light.
- Proof: `../stopC2/game_day_front.png`, `game_tomb_front.png`; readings in `../stopC2/colour.txt`.
- Open: in the tomb the whole figure is darker than the sprite, the skin too (face .65 of the sprite there, 1.0 by day). That is the light of the room on models, paint cannot give it back without being too bright by day.
- Rule: judge a ramp in two lights before moving on.

### F86. Boot shafts too light, no shadow under the belly (R3-4, R3-11)
- Fix: `tune2.json` `boot`, `belly`: shafts darker, shade on the underside of the belly and the top of the skirt, top edge and inside of the belt dark.
- Proof: `../stopC2/game_day_near.png`.

### F87. Pale saw-tooth seams between the fingers (R1-9, R3-8)
- Fix: the hands are painted anew from eight pictures (two sets, four views each); the brief asks for the same skin between the fingers as on them. Eight views see 95 % of the hands well. Pale scratches at the left wrist: the hand ends in ragged spikes inside the sleeve, the painter gave their rim a light edge, and those texels counted as seen. Six texels round every unseen place at the wrist are now filled from the clean skin beside them. My first guess, the grain of the filler, was wrong: damping it changed nothing.
- Rule: the rim of a painted patch is not paint; keep a few texels off it
- Proof: `../stopC2/hands_and_grip.png`, open hand and closed grip.

### F88. A pale straight scratch under his right ear
- Seen: by me, in the first head board of this round.      Severity: low
- Cause: the step that strengthens fine detail compares each texel with a blur of its surroundings, and the blur reached over the gutter into the neighbouring chart.
- Fix: `compose2.py inside()`: the blur stays inside the chart.
- Rule: every filter on an atlas must know the charts.

## Final review, round 2 (27 December 2026): the must points of `review/final/merged_2.md`

The user asked for a shorter plan (`../opus_wave/lead_messages/leadf_faster_20261227.md`): points 1 to 5 must, 6 to 9 when quick, 10 to 20 under "Known" in `README.md`. Boards: `review/claude/stopE/`. "Before" is `work/stopC2_state/`.

### F89. Dying he holds empty space and looks at the floor (point 1)
- Cause: the donor's arms were kept; they fit a slim body. The neck got an extra bow of 43 degrees from an old repair.
- Fix: `scripts/clutch.py`: own keys for arms, chest and head over frames 0 to 30, hands placed ON the skinned coat (nearest point of the posed mesh plus the thickness of the palm), then blended into the old fall. The bow in `fixclips.py` is gone.
- Second try: the left hand passed 43 mm through the skirt at 22 to 26; its keys at 21, 25 and 30.5 lie further out now. The first keys come 1.2 frames later, because the hands rose with 185 mm in one frame.
- Proof: `point1_death.png` against mer1dea0 to def0; palm to coat 1.5 mm at frames 9 to 15, never inside.

### F90. The club leaves the fist between two keys (point 2)
- Cause: hand and club turn about different points (the club hangs on the pelvis). Both are right on every key, between keys each takes its own straight way: 74 mm apart at 16.5.
- Fix: `scripts/clubkeys.py`: the club bone gets four keys a frame while it is held, computed from the interpolated hand; `blow.py spread()` takes the elbow over frames 12 to 21 instead of one key.
- Proof: `gates_c3.py`: worst 3.41 mm at quarter keys (limit 6). `point2_club_between_keys.png`.
- Rule: a thing that is not a child of the hand must be tested between the keys. Impact stays at .567 s.

### F91. The chin goes into the coat in Hit (point 3)
- Fix: `fixclips.py chin()`: soft limits on bow, tilt and turn of neck and head against the chest; `nudge.py`: the neckline is lower in the middle. My first version limited only the bow and left the jaw 34 mm inside.
- Proof: jaw to coat at least 11.9 mm in every key of every clip. `point3_chin.png`.

### F92. Thin wrists, fingers behind one another (point 4)
- Fix: `nudge.py palm()` thicker under the cuff; `clutch.py palms_out()` turns the resting palms 34 degrees to the viewer; `newbones.py` a curl of its own for each finger.
- Proof: `point4_wrists_palms.png`.

### F93. Violet and red in the tomb (point 5): NOT solved
- Cause: `game/shaders/fs_model.sc` lights in linear light and indoors multiplies by E^2.2; the result goes through the sRGB curve, which is a straight line below linear .0031. Dark wool lies there, so it falls with E^2.2 on the screen while the sprite falls with E. By the formula violet has .28, red .42, green .46 and skin .87 of the sprite at E = .25. Not the occlusion map, not the roughness, not the end of the ramp.
- Tried twice: slope of the ramps .95 to .60, then .50 with a middle lifted a little. Measured in the tomb: violet chest .30 of the sprite before and now, red .45 before, .44 now (first try .25 and .44). By day: violet 1.31 before, 1.33 now, red 1.34 before, 1.28 now. The second setting stays.
- What would help: a correction in the shader for the dark end, for all models at once. That is the lead's decision.
- Rule: before tuning paint for a dark room, put the colour through the formula of the shader.

### F94. Buckle in the belly, blotches, startled eyes (points 6, 7, 9)
- Fix: buckle lower and shorter (`nudge.py`; nearest 3.4 mm to the coat in all clips), the end of the belt slides down in Death; weave fold 1.5 to 1.05 and more even wool (`tune2.json`); lids nearer to the colour of the cheek (`lids` .38).
- Point 8 (edge of the hair) was not worked on.

### F95. Far levels and shadows
- `scripts/far.sh`: levels from the near mesh over all poses, own charts and maps; `FAR=1 pack2.py` writes the package. LOD1 to LOD3 showed 5, 38 and 297 rays through slits (lids, collar, wrist). `backs.py` collects the faces whose back is seen there and `pack2.py` gives them a reversed copy (5, 21 and 55 triangles): 0 rays now.
- A face whose corner normals look the other way takes its own normal (`pack2.py`), 11 to 16 per level.

## Traps met on the way (for whoever uses `head.py` on another head)

- T1. Pushing the jaw out to a fat neck folds its underside over itself (inside-out sheets under the ear). The cage must be relaxed along the section afterwards: 900 steps of smoothing, each followed by a projection onto the section, only where |features| are not. Check with a clay picture that shows back faces in violet (`shot.py` does).
- T2. The inside of the mouth is part of the base mesh and is pushed out with the skin. Find it by walking over the mesh from the chest: what the walk does not reach across the lips is inside (494 vertices). A box in space catches real skin under the chin as well.
- T3. The base mesh's ear targets also move a broad patch of cheek a little. A mask "moves at all" exempted that patch, and the cheeks stayed 17 mm too narrow. Take only vertices that move by more than 55 % of the largest move. I only saw this in the measured widths, not in the picture.
- T4. A smooth weight must stay smooth: every threshold (`ss(.75, 1, w)`) between features and section became a visible edge.
- T5. A line whose strength depends on the nearest point of its curve jumps at the curve's middle axis and scratches the cheek. Sum blobs along the curve instead.
- T6. Smoothing pulls an open mesh border inwards: pin it, or the neck ends above the collar.

- T7. A comparison against a file that your own script overwrites (`work/mesh.json`) fails later or, worse, passes. Compare with the saved old state (`work/astra_last/`). A pipe into `grep` hid the error: `set -eo pipefail`.
- T8. `play.py` needs a GLB that fits `mesh.json`: after a change of the mesh export first, then work on clips.
- T9. Joints in the GLB are not in the order parent before child. A forward pass over the list gives a wrong pose without any error; the round trip (0.00000003) catches it.
- T10. DONORS.md gives the blade axis of the BANDIT as +Y; it is -Y (measured).
- T11. The nearest edge of an open mesh gives a wrong sign far away: "287 mm inside" was outside. Confirm with ray parity (`touch.py`).
- T13. `fade(t, a, b)` in `motion.py` runs from a to b, not "from a over b frames": `fade(i, 19, 8)` is a fall. The corpse kept its purse lifted by 24 degrees. Print the curve.
- T14. A picture of parts straight from `work/parts/` shows the rest pose: club upright between the legs, thumb in the index. Judge the posed GLB (`posedpics.py`).
- T15. Zero contact in every clip is suspicious. Push the thing in by hand once and see that the test reports.
- T16. A fix makes the next fault: the lifted purse stood in the way of the club (Attack 27 to 29), the longer boots made F15 and F17. After each solver run the tests of the others.
- T12. `cloth_motion.py`, `robe_wobble.py` look for the mark `openyamm_lods`; a near-only export has none. `arm_in_body.py` needs the old frozen UVs: use `touch.py`.
- T17. A magenta picture that paints back faces magenta reports holes that are not there: behind the lining's back face lies the front of the cloth. Remove the back faces before drawing (`look2.py`, `shot(cull=...)`), as the game does.
- T18. `turned.py` (rule 18): the purse's left tab turns over for a moment in the fall (Death 32, 33 % of its small surface, below him). Left as it is; all cloth is under 8 %.
- T19. `touch.py` reported the club 43 mm inside the chest (Attack 22); it stood 7 mm in front of it. The nearest edge of an open selection gives a wrong sign near by as well (compare T11). Claims deeper than 5 mm now go through ray parity; pushed in by hand by 60 mm, the club is still reported.
- T20. A board may lie about the parts: `posedpics.py` drew armhole and cuff bands in the green of the sleeve, so the band could not be judged. Colour by the region of the face, not by the name of the part.
- T21. Two board runs at once wrote the same files, and the older one, with old code, finished last. Look at the time of a picture against the time of the export.
- T23. `near.py` looks for the nearest place within 9 units unless told otherwise. Fed with millimetres it saw nothing deeper than 9 mm and my first clearance reported 0.1 mm where the gate found 17. Work in metres there, and believe the gate, not the repair's own count.
- T22. Pushing a hand off the belly by the worst single point makes the push jump from side to side (steps of 150 mm a frame). First prove that the contact is real (T19): here no push was needed.
- T24. Several bakes at once compile the same C library, and one of them loads it half written ("file too short"). `far.sh` runs one small bake alone first.
- T25. `see_through.py` stepped .1 mm past a back face and so jumped over a front face lying in the same place: it reported 196 holes at one spot that had none. A front face within 1 mm now counts there too. The corrected test still finds the slits in the package before the repair.
- T26. The rows of `review/lead_native/misc.png` count from 0; my first board showed idle pictures as death pictures. Read the names in the sheet.

## Kept from Astra's work

- Skeleton (103 joints), bone names and positions; the weight fields of the cloth, belt and boots; the ring and column order of tunic and skirt; the export with its levels.
- Proportions of the body: belly over the belt, sloping shoulders, ragged hem.
- Hands: joints, names and finger length only; the mesh is new (F24).
- Clips: Walk, Run and Fidget (only skirt joints changed), Hit up to frame 12, the choice of the Death.
