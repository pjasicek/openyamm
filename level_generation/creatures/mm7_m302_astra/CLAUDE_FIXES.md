# mm7_m302 (dwarf man): what the Claude round fixed

Up to STOP B: shape, motion and paint of LOD0. F1 to F18 are the round to STOP A, F19 to F29 the corrections after it (their "before" is the model of STOP A, `work/claude/stop_a_state/`), F30 to F32 those after STOP A2 (`work/claude/stop_a2_state/`), F33 to F42 the paint; their boards are in `review/claude/stop_b/`.
Before = `work/before_claude/mm7_m302.glb`, after = `export/mm7_m302_c.glb` (grey), `export/mm7_m302_p.glb` (painted). Pictures: `review/claude/fixes/<name>_before.jpg` and `<name>_after.jpg`, same view, key and scale. Rebuild everything with `scripts/claude/stop_a_all.sh`. Keys are 1/30 s.

## Animation

### F1. In the blow the arm and the club cover his face
- Seen: victim's eye, Attack .60 to .70 s, `f01_face_covered_before.jpg`      Severity: high
- Cause: the hand was keyed on a line from above the shoulder straight through the middle of the head to the target; hand to head only 11.3 cm.
- Fix: new blow. Donor: a right-hand mace blow of the local RPG humanoid set, on its own body timing; the hand path is authored on top (`clips.py`, table `BLOW`, `strike()`, `swivel()`): club beside and behind the head, down past the right side of the face, on to his left hip. Three Legends of Might and Magic chops (dwarf king, orc, bandit) and three more blows of the RPG set were tried on this body first: `review/claude/stop_a/donors_eye.jpg`, `donors_right.jpg`. The king brings his feet together and sits back while the club falls, the orc's blow comes in at hip height from the side, the bandit's is an arm movement of 7 m/s. Only the chosen one has the club behind the head, the weight on the front leg and the whole body falling in; raw it ends on the floor in front of the victim, so the hand path is raised to chest height.
- Proof: hand to head at least 17.5 cm (was 11.3); the face is free in every frame from the victim's eye, `attack_eye.jpg`.
- Rule: film every blow from the player's eye (1.79 m high, 2.4 m away). In the six frames before the hit no part of the arm or weapon may cross the face; hand to head at least 15 cm.
- Catch it earlier: STOP A, film from the victim's eye instead of only front and side.

### F2. He pushes with the arm, the weight does not follow
- Seen: from the right, Attack 0 to 1.1 s, `f02_no_weight_before.jpg`      Severity: high
- Cause: feet were pinned to the standing pose, the hips moved by a few centimetres, the chest bowed after the hit.
- Fix: `clips.py`, `feet()`, tables `STEP` and `HEEL`: the front foot lifts at key 9.5 and lands at key 17, 150 mm further in, and goes back at keys 33 to 41; the rear foot rolls over its planted ball; hips forward up to 178 mm and down from 609 to 471 mm; hips and chest lead the arm.
- Proof: fastest turn of hips at key 14, chest 14, forearm 18, upper arm 19, club tip 20 = the hit (18.7 m/s, was 15.9). Planted feet slide at most 0.1 mm (right) and 3.6 mm (left) per key.
- Rule: hips, chest, arm and weapon tip peak in this order, the tip on the hit key or one before; a one-handed heavy weapon needs a real step.
- Catch it earlier: STOP A, a table of peak keys per joint, not only top speed.

### F3. Both boots hung in the air for four keys before the hit (my own fault)
- Seen: check of the first new blow, keys 13 to 17      Severity: high
- Cause: the hips were carried further forward than the rear leg can reach (27 to 44 mm too far); the solver then lifted the foot.
- Fix: `clips.py`, loop before `strike()`: where the leg is too short the hips stay back and lower until it reaches; heel rolls up earlier.
- Proof: lowest sole of the two boots over the whole clip -1.9 to 0.3 mm (was up to 30 mm).
- Rule: after every change of the hip path print the rest of leg length per key; it must never be negative in a planted leg.
- Catch it earlier: with every build, the lowest sole per key.

### F4. The beard is a board
- Seen: from the left, Attack; from the side in the walk, `f03_beard_board_before.jpg`      Severity: high
- Cause: one slab on two bone chains with straight weights, the chains hang 40 to 90 mm in front of the chest and turn as one piece.
- Fix: `mesh.py`: chains moved back to the chest, soft weights over five heights; `clips.py`, `hang()`: each link follows the one above late and is held off the chest.
- Proof: no point of the beard goes into the chest in any clip; `f03_beard_board_after.jpg`.
- Rule: hanging hair rests on the body in the standing pose, and its lower end lags at least two keys behind its root.
- Catch it earlier: STOP A, side film of the walk and the blow.

### F5. Hit: the blow only pushes the club forward
- Seen: from the right, Hit .13 to .30 s, `f11_hit_before.jpg`      Severity: medium
- Cause: the right arm kept the standing pose, only the shoulder moved. The beard bent like a plank.
- Fix: `clips.py`, table `HITC` and `blade()`: elbow bends, the club is thrown up beside him and falls back.
- Proof: `f11_hit_after.jpg`; no contact of club, arm and body; standing foot 0.0 mm slide.
- Rule: a hit must reach the weapon hand: the weapon changes direction by at least 45 degrees.
- Catch it earlier: STOP A, strip of every clip from the weapon side.

### F6. Death: the thigh spins by 108 degrees within one frame
- Seen: Death .60 to .63 s, `f12_death_legs_before.jpg`      Severity: medium
- Cause: the knee direction for the two-bone solver was taken from the world; when the legs swing up it passes the leg's own axis and flips.
- Fix: `motion.py`, `leg()`: thigh and calf share one hinge axis, the pole turns with the hips. The same fault (177 degrees) appeared in my first run and is gone with it.
- Proof: fastest leg joint in Death now 45 degrees per key (calf, key 19, legs swinging up), thigh 31 (was 108); `check.py`, line "fastest joints".
- Rule: solve legs with one hinge axis for thigh and calf; print the largest turn per key of every joint, limit 60 degrees for thigh and calf.
- Catch it earlier: a table of the fastest joints for every clip; motion_trace/scan.py looks at arms only.

### F7. The run is a lunge
- Seen: from the right, Jog, `f13_run_before.jpg`      Severity: high
- Cause: the donor's long stride was kept on legs that are far too short for it: the rear knee almost touches the floor.
- Fix: `clips.py`, `run()`: dwarf run from Legends of Might and Magic, scaled to his leg length; stride kept at 1.7295 (planted ball of the foot runs back exactly with the floor), length kept at .700 s.
- Proof: stride gate PASSED for all nine looks (measured 1.797, from the feet 1.730, bound 1.7295); sway gate ok: up 4.8 %, side 3.9 %, lean 8.6 degrees.
- Rule: take a real run of a body with similar leg length, scale by leg length, then correct the feet to the bound stride; the rear knee stays above boot height.
- Catch it earlier: STOP A, side strip of the run beside a real run.

### F8. Fidget: the hand stands before the beard
- Seen: from half left, Fidget, `f14_fidget_before.jpg`      Severity: low
- Cause: the hand stayed at one height and turned away.
- Fix: `clips.py`, `stroke()`: hand to the chin, closes in the hair, draws the beard down, lets go.
- Proof: `f14_fidget_after.jpg`. Fingertips at most 17 mm in the hair, keys 12 to 58, no contact before key 10 or after 58 (`hand_in_hair.py`, winding number). `check.py` shows 35 to 78 mm for the same clip: it judges by the nearest sampled surface and errs on thin locks, do not use it for hair.
- Rule: a hand that touches something needs three phases: reach, contact, release; fingertips at most 20 mm in hair, never the wrist; measure with a winding number.
- Catch it earlier: close film of hand and beard alone.

### F9. Death: club goes through the right leg
- Seen: Death key 8, 36 mm deep      Severity: low
- Cause: the hand kept the standing angle while the knee came forward.
- Fix: `clips.py`: the club hand turns 20 degrees outward in keys 1 to 17.
- Proof: no penetration in any key of Death; hand -0.3, club -0.5, body -3.1 mm on the floor.
- Rule: test the weapon mesh against the legs in every clip, not only the attack.
- Catch it earlier: STOP A gates.

## Shape

### F10. Beard: a slab with parallel grooves, no moustache, no mouth
- Seen: head from 1 m, `f04_beard_slab_before.jpg`      Severity: high
- Cause: one loft with modelled grooves; cheek edge a straight cut.
- Fix: `mesh.py`: closed core with a hollow for the mouth, three layers of closed locks with ends at many heights, two double moustache tufts, lower lip and mouth line, a ragged cheek edge. Length and outline as in the sprite. Locks are 1,028 of 11,956 triangles.
- Proof: `f04_beard_slab_after.jpg`, `review/claude/stop_a/mesh_head_1m.jpg`.
- Rule: hair in front of a face needs three depths (core, locks, tufts over them) and visible ends; count at least ten tips at the outline.
- Catch it earlier: STOP A, head from 1 m in grey beside the sprite.

### F11. My first sideburns hid ear and cheek, and light showed under the nose (my own fault)
- Seen: head from the side, first version of this round      Severity: medium
- Cause: beard edge climbed to the temple at 45 degrees from the front; moustache began 7 mm in front of the lip.
- Fix: `mesh.py`: edge rises only behind 60 % of the way round, sideburn 17 to 26 mm wide directly before the ear, moustache root on the lip.
- Proof: ear and cheek free as in the sprite, `mesh_head_1m.jpg`; see-through rays 29 of 2.74 million (first version 1,099, open fingertips included).
- Rule: compare the head at 0, 45 and 90 degrees with the enlarged sprite: ear outline and cheek skin must be visible to the same share.
- Catch it earlier: crop of sprite head and model head at equal height, one below the other.

### F12. Nape cut off like a helmet, vest back with corners
- Seen: from behind, `f05_nape_and_burn_before.jpg`      Severity: medium
- Cause: nape is one shell with a straight lower edge.
- Fix: `mesh.py`: shell plus nine locks of uneven length over the collar; back of the vest evened out.
- Proof: `f05_nape_and_burn_after.jpg`.
- Rule: no straight horizontal hair edge longer than 30 mm.
- Catch it earlier: STOP A, 180 and 135 degree views.

### F13. Fleece trims are smooth tubes
- Seen: chest from half right, `f06_fleece_tubes_before.jpg`      Severity: medium
- Cause: round section swept along a line, no variation.
- Fix: `mesh.py`, `roll()` and `lump()`: section with cell noise and alternating tufts at the outline, uneven lower edge at the boots; curls in the detailed mesh.
- Proof: `f06_fleece_tubes_after.jpg`; detailed mesh in `mesh_five_views.jpg`.
- Rule: the outline of fur must vary by at least 5 mm within 40 mm.
- Catch it earlier: STOP A, outline of the trim against the background.

### F14. Hands are mittens
- Seen: free hand, `f07_hand_mitten_before.jpg`      Severity: high
- Cause: hands were reduced to a budget that kept no knuckle; fingers merged at the grip.
- Fix: `hands.py`, `hands_low.py`: both hands new as one distance field (metacarpals, tendons, tapered fingers, knuckles, ball of the thumb), haft cut out of the fist, 780 triangles each; the fine version has nails and joint folds.
- Proof: `f07_hand_mitten_after.jpg`, `mesh_hands.jpg`; right hand and club: no gap at the four fingers.
- Rule: 700 to 800 triangles per bare hand, four separate fingers in the 20 and 90 degree views.
- Catch it earlier: STOP A, hand alone at 0.25 m.

### F15. Studs like pegs, cuff edge torn by the sleeve
- Seen: left cuff, `f08_studs_cuff_before.jpg`      Severity: medium
- Cause: studs were tall cones, up to 11.5 mm high; sleeve and cuff had the same radius at the top edge. The cuff had no cap.
- Fix: `mesh.py`, `stud()`: domes of five sides; the cuff has a rolled rim outside the sleeve and is closed.
- Proof: height over the leather at most 4.7 mm on the belt (was 11.5) and 5.1 mm on the cuffs (was 8.1).
- Rule: stud height at most 5 mm; cuff rim at least 4 mm outside the sleeve.
- Catch it earlier: STOP A, cuff from above.

### F16. Brows are stuck-on bars
- Seen: face, `f09_brows_before.jpg`      Severity: medium
- Cause: one strip per brow.
- Fix: `mesh.py`: five overlapping tufts per brow, root at the nose, tips swept outward.
- Proof: `f09_brows_after.jpg`.
- Rule: a brow has at least four tufts and an uneven upper edge.
- Catch it earlier: STOP A, face at 0.26 m.

### F17. Limbs too thin (thickness set again in F19)
- Seen: whole figure, `f10_limbs_before.jpg`      Severity: high (user)
- Cause: outline was fitted, thickness never measured.
- Fix: `mesh.py`, `limb()` for thigh, knee and boot; bracers new.
- Proof: table in README.md, "Limb thickness" (`scripts/claude/widths.py`).
- Rule: measure ten heights in front and side view against both sprites before UVs.
- Catch it earlier: STOP A, the table.

### F18. The detailed hand looked like wood (my own fault)
- Seen: detailed hand from behind, first version      Severity: medium
- Cause: skin relief was two regular sine waves.
- Fix: `hands.py`, `GRAIN`: nine uneven directions with a tenth of the height; the skin is left to the paint.
- Proof: `mesh_hands.jpg`, rows "detailed mesh".
- Rule: no regular computed pattern on skin, in the relief either.
- Catch it earlier: look at the detailed mesh beside the game mesh as soon as it is built.

## Corrections after STOP A

### F19. Arms like sausages set on the shoulder, knees too thick (my own fault)
- Seen: whole figure, front and side, `f19_limbs_native_before.jpg`      Severity: high
- Cause: thickness was set between the native and the enlarged sprite; the enlarged one is a drawing after the bitmap and up to 45 % wider. The elbows also stood 25 mm further out than on the bitmap.
- Fix: `mesh.py`: sleeve radii per height, bracer and wrist, `limb()` for the knee; the shoulder runs under broader fleece and a piece of shirt ("yoke") fills the armhole; `clips.py`, `stand_arms()`: elbows closer, forearms run outward.
- Proof: middle of the upper arm 12.3 -> 8.2 % of the height (native 8.7), above the elbow 11.6 -> 7.8 (7.3), cuff 7.4 -> 6.3 (6.0), wrist 6.6 -> 5.6 (5.4), knee 11.9 -> 9.8 (9.4); all fifteen measured widths within 8 % of native, front and side (table in README.md); `f19_limbs_native_after.jpg`, `limbs.jpg`.
- Rule: read the widths from the pixel rows of the native bitmap (`scripts/claude/widths.py` and the raw rows), never from an enlarged picture; include the shoulder: outer edge of the arm at 72 % of the height.
- Catch it earlier: STOP A, native bitmap and model side by side with a ruler every 5 % (`limbs.jpg`).

### F20. The beard stands out level while he falls (my own fault)
- Seen: from the right, Death .40 to .57 s, Hit .13 to .33 s, `f20_beard_gravity_before.jpg`      Severity: high
- Cause: in the fall the body drops as fast as the hair, so plain gravity does nothing in the simulation; springs held the beard at its place before the leaning chest.
- Fix: `clips.py`, `hang()`: a share of gravity always presses the beard on the chest (`press`), less drag; on the corpse it sinks 42 mm into cloth and fleece and spreads sideways (`zoff`, `spread`). The same press lays the tip on the vest in Standing.
- Proof: `f20_beard_gravity_after.jpg`, `death.jpg`, `dead.jpg`, `hit.jpg`.
- Rule: hair and cloth need a force towards the body as well as gravity; look at every key of a fall from the side: nothing long may point level for more than two keys.
- Catch it earlier: STOP A, side strip of Death with every key from the first lean to the floor.

### F21. Dead time after the blow
- Seen: from the left, Attack .80 to 1.07 s, `f21_dead_time_before.jpg`      Severity: medium
- Cause: the donor holds its end pose there; the left arm stayed stretched out behind.
- Fix: `clips.py`, `attack()`: hips sink 20 mm more and go on forward to key 28, the trunk bows on and rises from key 28, the left arm sinks from key 23, the club head drops from 13 to 29 degrees below level. Length and hit key unchanged.
- Proof: `f21_dead_time_after.jpg`, `attack_sides.jpg`.
- Rule: between the hit and the way back no body part may rest for more than three keys.
- Catch it earlier: a strip of the follow-through with every second key.

### F22. Hit: he stands on one leg for .35 s
- Seen: from the right, Hit, `f22_hit_leg_before.jpg`      Severity: medium
- Cause: kick taken over from the Codex round without a look at the six native frames: there the foot is down again in the third.
- Fix: `clips.py`, `less_kick()`: height two thirds, foot down sooner.
- Proof: left ankle lifted 197 mm (was 321), down again after .3 s; `f22_hit_leg_after.jpg`.
- Rule: compare the time a foot is in the air with the native frames, frame by frame.
- Catch it earlier: STOP A, native frames of Hit above the strip.

### F23. Cap knitted, on the sprite it is smooth felt
- Seen: detailed mesh, head, `f23_cap_before.jpg`      Severity: medium
- Cause: ribs taken over from the Codex round and an earlier remark; the native bitmap shows a smooth surface with one dark seam.
- Fix: `high.py`, `felt()`: no ribs, one seam over the crown and past the ears to the root of the tail, a second one along the tail as in the back view, soft creases where the tail bends; `mesh.py`: turned-up rim levelled. Ribs only on sleeves and shirt, 58 instead of 40 around the arm and a third lower.
- Proof: `f23_cap_after.jpg`, `mesh_head_1m.jpg`.
- Rule: decide the material of every part from the native bitmap in all five views and write it down before modelling relief.
- Catch it earlier: the native head at eight times size beside the detailed mesh.

### F24. Fleece trims are thin strips, no standing collar, boot tops like torn paper
- Seen: `f24_fleece_before.jpg`      Severity: medium
- Cause: round sections as thin as in the Codex round; outline made uneven by moving every second point.
- Fix: `mesh.py`, `roll()`: oval sections (armhole 54 mm wide, hem 54 mm high), the collar a band 60 mm high that stands up beside the neck and dips behind it; the vest is cut lower behind; nape hair ends above the collar; soft lumps of 35 mm instead of the zigzag.
- Proof: `f24_fleece_after.jpg`, `mesh_five_views.jpg`.
- Rule: measure trims on the native bitmap like limbs; make fur uneven with smooth lumps wider than two mesh edges, never with alternating points.
- Catch it earlier: STOP A, trims beside the native bitmap at equal height.

### F25. Boot shaft wrinkled like an accordion
- Seen: detailed mesh, `f25_boots_before.jpg` (game mesh)      Severity: medium
- Cause: seven waves in the relief on top of modelled rings.
- Fix: `mesh.py`: shaft radius from a low-order fit; `high.py`: two soft creases over the ankle, a faint one above, seam behind.
- Proof: `f25_boots_after.jpg`, `mesh_five_views.jpg`, last row.
- Rule: count the folds on the sprite and model that many.
- Catch it earlier: detailed mesh beside the sprite.

### F26. Daylight at the temple, a loose lock at the look 30/15
- Seen: front view between cheek, ear and edge of the cap, `f26_temple_gap_before.jpg`      Severity: low
- Cause: the sideburn locks followed the beard surface, which is 6 to 12 mm wider than the head above the jaw; nothing behind them above the ear.
- Fix: `mesh.py`: above the jaw every sideburn lock is laid on the face mesh (`hug`); beard edge and nape hair fill the space at the ear.
- Proof: no spot of ground beside the face in ten views of the standing pose; see-through test over all clips 20 of 2.66 million rays (STOP A: 29 of 2.74 million); `f26_temple_gap_after.jpg`.
- Rule: render the head on a magenta ground (`scripts/claude/gaps.py`): no spot of ground inside the outline.
- Catch it earlier: with every head build.

### F27. Sharp hollow in the palm of the fist, spike on the pommel
- Seen: detailed fist without the club, `f27_palm_before.jpg`      Severity: low
- Cause: the haft was cut out with a hard edge and with a noisy surface; the club's knob ended in one point 6 mm out.
- Fix: `hands.py`: haft as a smooth bar, rounded lips; `club.py`: pommel rounded in the copy `export/mm7_m302_club_c.glb` (all four levels), the installed club file is untouched.
- Proof: `f27_palm_after.jpg`, `mesh_hands.jpg`; club 7.4 mm shorter at the knob.
- Rule: cut a grip with a smooth difference, and look at the fist without the weapon.
- Catch it earlier: STOP A, fist without weapon from the palm side.

### F28. Corpse: one boot stands on its toe edge
- Seen: from the left, Dead, `f28_corpse_feet_before.jpg`      Severity: low
- Cause: feet kept the turn of the falling legs.
- Fix: `clips.py`, `lay_feet()`: the bent left leg stands on its whole sole, the stretched right one lies on its heel, as in the last native frames.
- Proof: lowest points: both boots .4 mm over the floor, hands -.3, club .3, cap 1.9; `f28_corpse_feet_after.jpg`, `dead.jpg`.
- Rule: film the corpse level from both sides with a line at the floor.
- Catch it earlier: STOP A, `floor=1` in film.py.

### F29. Small faults that came with these corrections (my own)
- Seen: right wrist, skin shows through the slimmer bracer; Fidget 2.1 s, fingers 15 mm in the thigh; Dead, bend of the cap 3 mm under the floor      Severity: low
- Cause: bracer, arm pose and cap were changed without moving what lies beside them.
- Fix: `mesh.py`, `high.py`: the wrist tapers inside the bracer; `clips.py`: the hand goes round the thigh, cap joints at least 55 mm over the floor.
- Proof: `mesh_hands.jpg`; contact test of Fidget: no depth against the legs left; cap lowest 1.9 mm over the floor.
- Rule: after every change of thickness or pose run contact, see-through and floor tests of all clips again, and look at the hands board.
- Catch it earlier: same tests before the pictures are made.

## Corrections after STOP A2 (grey)

### F30. Arms too long
- Seen: front view, fingertips at 32 % of the height, cuff at 44 to 54 %; on the sprite 37.5 % and 48 to 56 %      Severity: high
- Cause: the Codex arm lengths were kept.
- Fix: `short.py`: upper arm, forearm and hand shortened by where elbow, cuff and wrist sit on the sprite; the shoulder height stays; the path of the hand in the blow is scaled to the shorter arm (`clips.py`, `REACH`).
- Proof: `review/claude/stop_a3/limbs.jpg`, `f30_arms_*.jpg`, `f30_reach_*.jpg`; within 1.5 % of the height.
- Rule: measure elbow, cuff, wrist and fingertips, not only limb widths.
- Catch it earlier: first grey stop, outline over the sprite.

### F31. Club like a smooth skittle
- Seen: hanging club, all sides      Severity: medium
- Cause: a turned profile with a ball at the end.
- Fix: gnarled piece of wood that widens evenly, with knots and an uneven outline, in the mesh of the project's own copy.
- Proof: `f31_club_*.jpg`.
- Rule: a natural piece of wood has no axis of rotation.
- Catch it earlier: club beside the sprite at equal length.

### F32. Lower ends of the armhole fleece stand off like handles
- Seen: front view, 60 to 68 % of the height      Severity: medium
- Cause: the fleece ring was a plain ring, not laid on the vest.
- Fix: the lower arc follows the vest.
- Proof: median distance to the vest -2 to -6 mm, at most 8.7 mm; `f32_armhole_*.jpg`.
- Rule: lay trims on the surface under them by nearest point.
- Catch it earlier: distance test of every trim in the rest pose.

## Paint round, up to STOP B

### F33. All leather and wool looked alike
- Seen: materials at one metre, `f33_materials_before.jpg`      Severity: high
- Cause: Codex round: one painted set for the whole figure, few views, two atlases with overlapping charts.
- Fix: new UVs without overlap, 15 sets of four single views (60 pictures), one material per set; own gloss and relief per material (`tune.json`).
- Proof: `materials_1m.jpg`: vest matt clouded suede, cuffs dark polished, belt grained and stitched, boots glossy with scuffed toes.
- Rule: one part and one view per picture; name in the prompt what tells the material from its neighbours.
- Catch it earlier: materials board after the first two sets.

### F34. Head painting did not fit the final mesh
- Seen: rebuild check: body and club came out identical, the head did not (mean difference 1.05, at most 86 of 255)      Severity: medium
- Cause: `taper.py` moved the upper ends of the beard locks after the last projection.
- Fix: all head sets projected again on the final mesh.
- Proof: `work/tmp/prev1740/` against the new maps.
- Rule: after any change of the mesh project every set of that atlas again.
- Catch it earlier: rebuild from the inputs before each stop and compare the maps.

### F35. Beard and hair were computed stripes and looked like carved wood
- Seen: `f35_beard_before.jpg`      Severity: high
- Cause: strands were drawn by noise over a weak painting; hair must come from pictures.
- Fix: four new beard and four new nape paintings from softened inputs, with the beard of `mm6_dwa1` as the example of structure; computed strands switched off (`hairs` 0); fine contrast raised against the 6 mm mean (`crisp`).
- Proof: `f35_beard_after.jpg`, `head_eight.jpg`.
- Rule: computed patterns only for knit; if a painting is too weak, paint again.
- Catch it earlier: beard at one metre beside an accepted beard.

### F36. Edge of the beard on the cheeks
- Seen: saw-teeth of drawn hairs (`f36_cheek_before.jpg`); my first two repairs were a hard scalloped edge and then brown smears up to the eyes      Severity: medium
- Cause: hair teeth drawn on the skin; then a shade of too short and too long a reach.
- Fix: soft shade in the hair colour of each look, at most 11 mm wide, and under the moustache.
- Proof: `f36_cheek_after.jpg`, `face_close.jpg`. The outline of the modelled hair still shows as a scalloped line from one metre.
- Rule: a shade that hides an edge stays narrower than a finger.
- Catch it earlier: look at the face after every change of the grade, before the full run.

### F37. Patches of another tone where pictures meet
- Seen: face and vest, `f37_patches_before.jpg`      Severity: medium
- Cause: every picture has its own light.
- Fix: broad tone evened within each material, fine drawing kept; the shirt inside the armhole gets one deep shade.
- Proof: `f37_patches_after.jpg`, `openings.jpg`.
- Rule: even out over 20 mm and wider only.
- Catch it earlier: unlit render of the base colour.

### F38. Line across the cap
- Seen: `f38_cap_line_before.jpg`      Severity: medium
- Cause: seam of two pictures.
- Fix: blend of neighbouring views.
- Proof: `f38_cap_line_after.jpg`.
- Rule: seams of pictures go into folds or stitching.
- Catch it earlier: cap from eight sides.

### F39. Fleece like marble, too light
- Seen: `f33_materials_*.jpg`; in the game 1.6 times as light as on the sprite      Severity: medium
- Cause: broad light patches of the painting stronger than its fibres.
- Fix: broad contrast lowered, fibres sharpened, target colour lowered.
- Proof: `materials_1m.jpg`, game boards. From one metre it is still somewhat cloudy.
- Rule: compare light large areas in the game, not in the viewer.
- Catch it earlier: game picture beside the sprite after the first grade.

### F40. White frayed end of the club
- Seen: `f33_materials_*.jpg`, club      Severity: low
- Cause: the pictures see the end only at a flat angle; it came out grey and light.
- Fix: `compose.py`: colourless wood takes the colour of the bark, a little darker, and keeps its drawing.
- Proof: `materials_1m.jpg`, `game_day.jpg`; from very close the end shows a faint maze pattern.
- Rule: tell the painter that the end is bark too.
- Catch it earlier: club from its end.

### F41. A darn on the right sleeve
- Seen: outside of the right upper arm, all distances under 2 m, `head_eight.jpg` of the first run      Severity: low
- Cause: the painter added a darn of his own, in all four pictures; on the model it reads as a fault in the texture.
- Fix: `tex/darn.py` clones the painted ribs next to it over it; old pictures in `references_repaint/claude/rejected/`.
- Proof: `head_eight.jpg`, `materials_1m.jpg`.
- Rule: the prompt says "no patches, darns or marks that are not on the sprite".
- Catch it earlier: look for added things in every picture before it is projected.

### F42. Colour step on the cap beside the tail
- Seen: `f42_cap_tail_before.jpg`, -135 and 135      Severity: medium
- Cause: the side pictures end there on the edge of a triangle, the back picture goes on in another tone with a second row of stitches.
- Fix: local mean of the well seen felt with a soft edge, and the grain of the painted felt laid over it (`felt_grain`).
- Proof: `f42_cap_tail_after.jpg`, `cap_1m.jpg` from eleven directions.
- Rule: fill hidden places with painted material from next to them, not with noise.
- Catch it earlier: cap at one metre from all sides.

### F43. Arms plugged on like a doll's
- Seen: STOP B review, front and back      Severity: high
- Cause: the wool lay round the armhole like a ring on the side of the chest, the sleeve swelled out beside it, and the shirt piece between them was painted in a deep shade.
- Fix: `mesh.py`: armhole wool wider and laid over the shoulder, the sleeve starts under it, wool partly on the upper arm; `compose.py`: the shirt piece takes nearly the tone of the sleeve (`yoke` .92 instead of .62).
- Proof: `f43_shoulder_front.jpg`, `f43_shoulder_back.jpg`; `yoke_width.py`: wool at 78 % of the height 30.1 % of the body height, native 30.7, before 23.6; chest 27 %, native 26, before 24.8.
- Rule: measure the width of the clothes per height against the sprite, not only the whole outline.
- Catch it earlier: `yoke_width.py` on the grey mesh.

### F44. Nose like a sausage, a wedge in profile
- Seen: STOP B review, face      Severity: high
- Cause: one even tube from the brow to the moustache.
- Fix: narrow bridge set off below the brow, short, round tip, nostril wings; painted red with pores.
- Proof: `f44_nose_front.jpg`, `f44_nose_side.jpg`.
- Rule: a nose is three forms: bridge, bulb, wings.
- Catch it earlier: clay head from 0, -45 and -90 beside the bitmap.

### F45. Pink cords round the eyes, brows like wedges
- Seen: STOP B review, face      Severity: medium
- Cause: thick lid rims with the red of the painting; brows as few splinters with a hard end.
- Fix: thinner lids in skin colour; one bushy ridge per brow with short tufts; `matcol.py` shows thinning brown on the skin round them, so that the painter lets single hairs run out there.
- Proof: `f44_nose_front.jpg`.
- Rule: hair ends in paint on the skin, not in the mesh.
- Catch it earlier: face at 26 cm picture height.

### F46. Beard like bark, scalloped edge on the cheeks
- Seen: STOP B review, most in b1      Severity: high
- Cause: equally wide locks with rope relief and short waves across, light and dark raised again in the grade (`crisp` 1.6); the upper ends of the locks stood on the cheek; the profile had two corners.
- Fix: locks of different width and .58 of their height, closed roots that dip into the hair, one curve in profile, edge sunk into the cheek; relief of fine strands without waves; new painting (thousands of single hairs, light tips); the short hairs painted on the cheek go into the mask of the looks (`beard_line` in `compose.py`).
- Proof: `f46_beard.jpg`, `f46_beard_profile.jpg`.
- Rule: the mesh gives the swell, the picture gives the hair. No local contrast on top of a good painting.
- Catch it earlier: beard at one metre beside `mm6_dwa1` before the other sets are painted.

### F47. Free hand in an "OK" sign
- Seen: STOP B review, Standing      Severity: medium
- Cause: thin fingers, open rest pose, thumb tip on the first finger.
- Fix: `hands.py`: free hand with its own thicker, shorter fingers side by side, half closed, thumb on them; `motion.py`: this is now the rest pose, clips open it at most half.
- Proof: `f47_hand.jpg`, `hands_four_sides.jpg`.
- Rule: the free hand is modelled in the pose it has most of the time.
- Catch it earlier: `handview.py` beside the bitmap.

### F48. Heels like planks, creased shafts
- Seen: STOP B review, boots      Severity: medium
- Cause: straight heel block behind a round boot; five or six folds in the detailed mesh.
- Fix: new shaft of 12 columns, heel and sole follow the foot, two soft folds, new painting.
- Proof: `f48_boots.jpg`.
- Rule: shoes are looked at from behind and from the side.
- Catch it earlier: `closeup.py ... feet`.

### F49. Cloudy cap
- Seen: STOP B review, light looks      Severity: medium
- Cause: clouds in the painting, asked for by the brief itself ("sweat bands, worn places").
- Fix: even felt painted anew, tone evened within 8 mm and the painted fibre raised against its 6 mm mean (`tune.json`, felt); two more columns and rings in the crown. The first try had no fibre left; the second left a pale patch behind the tail, because the mean was taken from well seen texels only and there are none.
- Proof: `f49_cap.jpg` (look a3).
- Rule: looks with light cloth show every cloud: judge there.
- Catch it earlier: a3, c1, c2 before the rest of the looks.

### F50. Ledge and bent seam on the back of the vest
- Seen: STOP B review      Severity: medium
- Cause: double shell with a groove along the spine; the seam was painted on both.
- Fix: one outer surface with an even curve, straight painted seam; the collar is a thicker roll behind and covers the place where the vest turns in under it; studs with seven sides and a darker metal.
- Proof: `f50_vest_back.jpg`.
- Rule: no hidden second layer under a visible one.
- Catch it earlier: clay back at one metre.

### F51. Holes where the hidden layer was
- Seen: `see_through.py`: 209 of 2.5 million rays after F50 (17 before)      Severity: medium
- Cause: the single layer ended beside the wool; too many never-seen faces of the head left out.
- Fix: edge of the vest runs out under the wool, collar row wider, hidden faces chosen with a margin, back lid of the beard and of the cap closed again.
- Proof: 13 rays, `work/claude/gates_p/see.txt`; `backs.py` shows what is left.
- Rule: run `see_through.py` right after faces are taken out.
- Catch it earlier: `backs.py`.

### F52. Relief of the old UVs in the new bake
- Seen: renders for the painter with rings and stitches on vest and cap      Severity: high (caught before painting)
- Cause: `clean_normal.py` kept an old `_normal_raw.png` and cleaned that one.
- Fix: `bake_join.py` removes the old raw file.
- Proof: renders in `work/tex/repaint/`.
- Rule: a step that saves its input once must drop that copy when the input is new.
- Catch it earlier: look at the renders before Codex starts.

### F53. Right thumb in a loop beside the haft
- Seen: `hands_four_sides.jpg` of the first B2 run, right hand; 14 to 16 mm off the wood      Severity: medium
- Cause: the modelled grip was solved for the fingers only.
- Fix: `thumb.py` solves the three thumb bones (25, 47 and 14 degrees); `motion.py` keeps them so in every clip.
- Proof: tip .5 mm and middle .6 mm into the haft's surface, no crossing with the fingers over 1.2 mm; `hands_four_sides.jpg`.
- Rule: a grip has five fingers.
- Catch it earlier: `handview.py` from behind (180).

## Final round: posture, merged list, far levels

Before = the reviewed candidate (`work/tmp/stopb2_state/ready/`), after = `ready/`. List: `review/final/merged_1.md`.

### F54. Trunk leans back, beard on the chest
- Seen: lead, profile -90      Severity: medium
- Cause: pelvis, chest and head were turned one by one, the sum was never held against the sprite
- Fix: `posture()` in `clips.py`: shares of the angle on the spine joints, head level again
- Proof: overlap at -90 85 %, front edge within 27 mm of the native one (`body_five.jpg`)
- Rule: the profile is measured, not judged
- Catch it earlier: `profile.py`

### F55. Sole stays level, ankle folds until the cuff touches the toe (point 1); heels and toes slide 9 cm in Jog (7)
- Seen: reviewer 2, Walking, Jog, Hit .20      Severity: high
- Cause: own leg keys held the foot flat although the heel has to leave the floor
- Fix: legs of the accepted smaller dwarf's walk and run carried over (`steps()`); Hit lifts the right heel (`heel_up`)
- Proof: ankles at most 47 degrees (were 74), Hit 38 (was 55); grounded points slide 7.4 mm in Walking and 5.4 mm in Jog (was 90); `review/claude/final/high_findings.jpg`
- Rule: strides belong to the clip: new 1.0354 and 1.6052 m
- Catch it earlier: `work/tmp/nums.py`, `gait_gate.py`

### F56. Beard folds into zigzags in the blow (2)
- Seen: all three reviewers, Attack .42 to .80      Severity: high
- Cause: the hanging chain could turn 83 degrees in one joint; the moustache followed the beard
- Fix: `soft()` in `hang()`: largest bend per joint 20, 26, 32, 38 degrees; moustache mostly on the head
- Proof: at most 38 degrees per joint; `review/claude/final/high_findings.jpg`
- Rule: a hair chain has a bend limit per joint
- Catch it earlier: film of the head only, every key

### F57. Skin strip between left thumb and index (3)
- Seen: reviewer 1, Hit and Dead      Severity: high
- Cause: thumb and index were modelled as one closed loop
- Fix: `part_thumb()` in `mesh.py`: index cut free and closed, new round thumb of 143 faces, own chart painted from the old thumb (`tex/thumb_paint.py`). The first try only closed the cut and left a flat thumb with spikes
- Proof: `high_findings.jpg`, hand
- Rule: fingers that touch in one pose are still separate bodies
- Catch it earlier: open the hand in one test pose before the freeze

### F58. Death opened with low arms, club stood up 39 cm at the end (4, 5)
- Seen: reviewer 2      Severity: high
- Cause: fall written from the end backwards; club left at the angle of the hand
- Fix: new `fall()` after the sprite (club, free hand, beard and one boot up first), `rest_on_floor()` lays the club down. The beard first shot up in .1 s; its push is halved
- Proof: club 0.8 mm at the lowest, touches at key 20 and stays; `review/claude/final/high_findings.jpg`
- Rule: the first native death frames are the opening
- Catch it earlier: strip beside the bitmaps

### F59. Club reaches 1.08 m, elbow folds before the hit (6)
- Seen: reviewer 2      Severity: medium
- Cause: the hand path pulled in too early
- Fix: hip, lean, heel and `BLOW` keys
- Proof: 1.225 m at .667 s, 1.242 m at key 21, elbow 43 degrees
- Rule: the victim stands at 1.2 m
- Catch it earlier: `nums.py Attack`

### F60. Seat apart from the thighs, buckle in the raised thigh (8, 12)
- Seen: reviewers 1 and 3      Severity: medium
- Cause: three pieces with their own weights, their own shading and folds that ended at the line
- Fix: shared hip bend (`hipw`), buckle 5 mm forward, one shading direction (`one_seat`), paint levelled on both sides of the line in 3D (`tex/seat_blend.py`)
- Proof: work/tmp/seat.jpg; buckle free in Attack, Hit and Jog
- Rule: a join needs weights, normals and paint together
- Catch it earlier: bend the hip 90 degrees in clay

### F61. Boot shaft too wide, heel folds under the shin (9, 10)
- Seen: reviewer 1      Severity: medium
- Cause: shaft kept the width of the calf; foot not solved while he falls
- Fix: `ankle()` tapers the shaft; feet solved in `fall()`
- Proof: Death ankles -43 to 22 degrees (was 123)
- Rule: see F48
- Catch it earlier: `closeup.py ... feet`

### F62. Gaps in the far levels
- Seen: own check, `far_gate.py`: 0.02 to 0.11 % of rays look through      Severity: medium
- Cause: hidden overlap of the clothes was dropped, rims got coarse
- Fix: 25 mm of hidden faces kept, rims weigh more, boots closed with the sole as paint, mittens at LOD3, lining for the faces seen from behind (`far/far_line.py`)
- Proof: `work/claude/gates_p/far.txt`
- Rule: layered clothes need a hidden margin in every level
- Catch it earlier: `far_line.py` prints the parts

## Kept

- Proportions, face with nose and eyes, ears, shape of the cap with its curl, belt with ring, stitching on the trousers, vest cut, feet of the boots: they match the sprite.
- Rig: 85 joints, all names, the `Sword` attachment. New bind places only for the beard chains and the toes.
- Clip names, hit key 20 (.667 s). Walking is now .875 s, Jog .680 s, with new strides (F55), so the rows change.
- The standing stance.
- The nine looks and their verified table of rows and palettes.
