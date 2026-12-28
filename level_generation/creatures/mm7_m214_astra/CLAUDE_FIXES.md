# mm7_m214, elf archer woman: what the Claude round repaired (STOP A and STOP A2, 2026-12-26)

Mesh, bones and clips only. Texturing faults (lead's points 4 and 13 to 15) follow with the new UVs before STOP B.
Pictures: `review/claude/fixes/F<n>_*_{before,after}.jpg`, same camera, same frame. Before = Codex round 6 (`work/bind_c6/`), drawn grey.
Scripts: `scripts/cr/` (order in README.md). Limb numbers: `work/cr/gates/limb_table.txt`.

### F1. She has the head of a sad mask, not of a person
- Seen: every view, `F01_head_before.jpg`, `review/user1/head_rejected.png`      Severity: high (user rejected her)
- Cause: a half face built from loops by hand and mirrored; six rounds then moved paint and single points on it. Cheekbones ran straight to a point below the mouth, the neck was as wide as the jaw, the eyes lay on the surface without lids or sockets, the mouth was 0.6 of its width and too low.
- Fix: head mesh thrown away. `mh.py`, `face.py`: MakeHuman body with whole parameters (woman, about 35, lean, firm jaw), then few measured corrections: jaw corner below the ear, narrower throat, straight low brow ridge, lids as folds over a real eyeball, wider mouth set higher. `face_ids.json` names the rings of lids, lips and ears, so that they keep their points when the mesh is reduced (`low.py`). Ears pulled long and close to the skull.
- Proof: `F01_head_after.jpg`; beside the accepted women at one metre `review/claude/stop_a/head_bar.png`; beside the sprite `head_sprite.png`.
- Rule: start a human head from an anatomical base mesh. If the user or the lead says "face wrong" twice, change the mesh, not the paint. Look at it in grey with iris, brows and lips drawn in, front, 40 degrees and profile, at one metre.
- Catch it earlier: STOP A, grey head next to `bar_women_heads.png`. It was painted before anybody had compared it there.

### F2. Her hair is a bathing cap with shingles
- Seen: back, above, side, `F02_hair_before.jpg`      Severity: high
- Cause: one smooth shell plus separate fringe and temple pieces laid on top; straight cuts, no strand direction, nape ends as a line.
- Fix: `hair.py`: one closed height field over the skull. 31 unequal locks run from one whorl at the back of the crown; each lock is a soft ridge and ends in one thin point at its own length; under the edge the surface turns in and closes on the skin. 1,178 triangles. In the last pass the crown was made 12 mm flatter and the ridges start only a third of the way down, because the first version had a crest at the front that the sprite does not have.
- Proof: `F02_hair_after.jpg`.
- Rule: short hair is one surface with a strand direction, lengths of neighbouring locks differ, and silhouettes of front and back are compared with the sprite, not only the profile.
- Catch it earlier: STOP A, view from above and from behind.

### F3. Her arms and legs bend in the wrong place
- Seen: front and side in Standing, `F03_bones_before.jpg`; knee as a hard ring in the trousers      Severity: high
- Cause: the skeleton had upper arm and thigh shorter than forearm and shin. The model was drawn round these joints, so elbow and knee sat too high.
- Fix: `joints.py`: upper arm .258 and forearm .230 m, thigh .440 and shin .4228 m, wrists, ankles and all heights of the outline as before. Clips moved to the new joints by solving hands and feet on their old paths (`reik.py`): hands and feet within 0.02 mm, bones keep their length.
- Proof: `F03_bones_after.jpg`; knee width +1 % of the sprite (front).
- Rule: before the first mesh, compare joint heights with the bitmap. Upper arm : forearm about 1.1 : 1, thigh : shin about 1.05 : 1 for a human.
- Catch it earlier: the rig stop, one table of bone lengths.

### F4. Square shoulders, arms like tubes
- Seen: front and back, `F04_shoulder_arm_before.jpg`      Severity: high
- Cause: the deltoid ended in a flat ring at the height of the shoulder joint; the arm rings below had one radius.
- Fix: anatomical arm of the base body, muscle .8, plus drawn relief for deltoid, biceps and triceps (`skin.py`), then widths by measurement (last lines of `build.py`): upper arm +11 %, forearm +8 %, wrist +22 % and rounder.
- Proof: `F04_shoulder_arm_after.jpg`; table: hanging upper arm +8 % front, +9 % side; forearm -3 to -6 %; wrist broad side 58 against 61 mm.
- Rule: measure across the limb on the raised AND the hanging arm of the native bitmap. This sprite has 97 mm for the flexed and 74 mm for the hanging upper arm; choose between them and say so.
- Catch it earlier: limb table at STOP A.

### F5. Shins like poles, feet like flat irons
- Seen: `F05_leg_foot_before.jpg`      Severity: medium
- Cause: ankle and shin were rings of one size; the foot was a wedge with grooves for toes.
- Fix: base-body feet with separate toes, ankle bones and heel; shin and ankle thickened by measurement; in the last pass the instep made higher and rounder, because rows averaged over a band showed the ankle at the joint 12 % (front) and 17 % (side) too thin.
- Proof: `F05_leg_foot_after.jpg`; ankle +3 % front, 0 to +5 % side; shin +1 / 0 %.
- Rule: average limb widths over 5 or more rows of the native bitmap. A single row is only good to one pixel (8.5 mm, 12 % of an ankle) and hid this fault from me for a whole round.
- Catch it earlier: limb table with the lowest ankle rows in it.

### F6. Flat pink sheet between the vest edges, trims like plastic pipe
- Seen: `F06_torso_trims_before.jpg`, kink at the collar, corners in the armholes      Severity: high
- Cause: chest and belly were a filler surface between the vest halves; trims were tubes with 5 sides along a polygon of few points; vest without thickness.
- Fix: collarbones, breastbone, calm belly muscles and navel as relief of a few millimetres (`skin.py`); vest cut from the body surface with its own thickness (`dress.py`); the armhole is a smooth curve; trims are uneven rolls, about 1.4 times as wide, that run round the neck in one piece (`geom.py`).
- Proof: `F06_torso_trims_after.jpg`. Gap between the two vest halves, widest frame of all clips, before -> after at 1.16 / 1.22 / 1.28 / 1.34 m: 57 / 85 / 59 / 60 -> 59 / 67 / 54 / 50 mm (`gap.py`). My first cut was 12 mm wider at the lower cord; found by this measurement, not by eye.
- Rule: a trim gets its path from a smooth curve, not from mesh corners, and its thickness changes along the way. Skin between clothes is anatomy, not filler. If coverage must stay, measure the opening at four heights in every frame, before and after.
- Catch it earlier: STOP A, 45 degrees from the front at one metre.

### F7. Hands like gloves
- Seen: `F07_hands_before.jpg`      Severity: medium
- Cause: square fingertips, no knuckles, thumb without a base, a white cuff as a loose ring on the wrist.
- Fix: base-body hands bound to the existing finger bones, rounded tips, knuckles, ball of the thumb; cuff replaced by a turned edge of the bracer (the sprite has no white cuff). Both bracers kept: the user asked for them.
- Proof: `F07_hands_after.jpg`. Nails and creases come with the paint.
- Rule: look at both hands from the back, the palm and the thumb side at 24 cm picture height.
- Catch it earlier: hand picture at STOP A.

### F8. You look into her clothes: open cloth edges and small wrong things
- Seen: from below and above, `F08_edges_before.jpg`; teeth hung on a triangle of rods, pouch as a lump, lacing as a saw-tooth outline      Severity: medium
- Cause: vest and trousers ended as single sheets; small parts were placed without looking at the bitmap enlarged.
- Fix: `geom.py lid()`: every cloth edge is closed by a ring that runs to the skin and under it. Teeth hang from a leather tab, the pouch is a flat box with a flap, the lacing is crossed thongs with ends (`build.py`, `kit.py`). Skin under cloth lies 6 to 9 mm deeper, so it does not come through in a bend.
- Proof: `F08_edges_after.jpg`; rays through open edges 1,583 -> 135 of 4.5 million.
- Rule: the game draws front faces only: look at every hem from below and above. Closing ring of cloth: 6.5 to 7.5 mm behind the edge; at 12.5 mm it came out on the other side of the fur roll.
- Catch it earlier: `holes.sh` with the material of the hit written out.

### F9. She takes the arrow with a flat hand held up in the air
- Seen: Attack .10 to .45 s, side and back, `F09_reach_before.jpg`      Severity: high
- Cause: the arm shot straight forward at .10 s, then the hand stopped about 4 cm above the fletching; finger bones kept the open pose of the donor until the arrow already moved.
- Fix: `attack.py`: hand path in one swing up the side and over the shoulder, close to the body; `grasp.py` solves thumb and first two fingers onto the shaft at the nock; fingers open on the way and close in 0.1 s before the arrow leaves the quiver. `hinge()` lets the elbow lead and keeps the roll of the upper arm on the elbow's plane.
- Proof: `F09_reach_after.jpg`; `review/claude/stop_a/attack_right.png`; thumb and finger touch the shaft in all frames in which she holds it.
- Rule: at a grip the skin of thumb and finger touches the object in every held frame (measure the mesh, not the bones). If you solve a new hand path, set the roll of the upper arm from the elbow plane again, otherwise the shoulder twists up to 90 degrees.
- Catch it earlier: close picture of the hand for every frame of a grip.

### F10. A statue holds the bow, and nothing answers the shot
- Seen: Attack .90 to 1.10 s and after, `F10_follow_before.jpg`; string hand falls down in front of the chest      Severity: high
- Cause: draw and hold were two equal poses joined by a line; hips moved 12 mm up and down in the whole clip; the string hand simply went home after the release.
- Fix: the draw runs on to the release: chest opens a further 5 degrees, hips settle, hands tremble 1 to 2 mm. At the release the string hand flies back past the ear with open fingers, elbow behind; the bow kicks in the hand: lower limb forward, top back, by 34 degrees, exactly as on the bitmap `m214ag2`; the hips give and the front knee catches them.
- Proof: `F10_follow_after.jpg`; hips up and down 12 -> 60 mm, forward and back 55 -> 83 mm; chest turns 73 -> 89 degrees at frame 36; fastest frame of the hips 43 -> 34 (release is 33).
- Rule: an aimed shot has four visible parts: draw, live hold, release, follow-through. Hips move fastest in the frames right after the release, not on the way home. Read the direction of the bow kick off the bitmap: "tips forward" can be read both ways.
- Catch it earlier: film of the eight frames after the release from the side.

### F11. The bow crosses her face on the way home
- Seen: Attack 1.33 to 1.57 s from the victim's eye, `F11_bow_face_before.jpg`      Severity: medium
- Cause: the bow rolled back inwards while the arm came down.
- Fix: the bow arm lowers first, then turns; roll of the bow delayed.
- Proof: `F11_bow_face_after.jpg`, `review/claude/stop_a/attack_eye.png`.
- Rule: film every weapon clip from the victim's eye (1.7 m high, straight ahead), all frames.
- Catch it earlier: lead's front film already showed it.

### F12. When hit she bends like a plank on stiff legs
- Seen: Hit, side, `F12_hit_before.jpg`      Severity: medium (not on the lead's list)
- Cause: an earlier review asked for a stronger recoil; only the spine was bent further.
- Fix: `others.py`: hips pushed back 52 mm and down 46 mm, knees give, feet stay, same length, ends exactly in Standing.
- Proof: `F12_hit_after.jpg`; `review/claude/stop_a/clip_Hit.png`.
- Rule: a stronger recoil starts at the hips and goes through the knees.
- Catch it earlier: side film of Hit.

### F13. She stands like a figure on a plate
- Seen: Standing, front, all frames      Severity: low (not on the lead's list)
- Cause: hips and chest shifted together by 12 mm; no bone of the trunk turned, so nothing breathed.
- Fix: `others.py`: one breath per loop: chest opens 1.8 degrees, shoulders rise 6 mm, neck turns back 1.6 degrees so that the gaze stays level; first and last frame unchanged, so every other clip still fits.
- Proof: left hand up and down 2.6 -> 12.4 mm, feet 0 mm; `review/claude/stop_a/clip_Standing.png`.
- Rule: in the idle clip compare the paths of hips and chest; if they are equal, nobody breathes.
- Catch it earlier: ranges of hips, chest, head and hands in Standing as five numbers at the clip stop.

# STOP A2: the ten corrections of the lead's review, lengths, and what I found on the way

"Before" from here on is my own STOP A state (`work/stop_a1/`), pictures by `scripts/cr/pairs2.py`.

### F14. Her hair is a smooth cap with a row of teeth over the forehead
- Seen: head front and back at 1 m, `F14_hair_before.jpg`      Severity: high (lead: decides)
- Cause: I built the hair as one closed shell and cut its edge into equal points; there were no locks, only an outline.
- Fix: `hair.py` new: a thin layer on the scalp with an uneven hairline, a parting a little to her right, and on it about 40 single locks. Each has its own root, direction, length, width and thickness; a long sweep over her left forehead, short ones on the right that leave the forehead open, three crossing locks on top, two layers down the back. Every lock begins narrow at the parting, its root goes under the scalp layer, every end is thin and lies on the skin.
- Proof: `F14_hair_after.jpg`, `review/claude/stop_a2/head.png`, `head_sprite.png`.
- Rule: hair is built from single locks over a scalp layer, never from a shell with a cut edge. They start narrow at the parting; broad roots further out look like petals with a bald strip between them. Lock roots under the layer: an open root shows as a slit in profile, because the game draws front faces only.
- Catch it earlier: look at the hair from above and from behind; if you cannot count the locks, there are none.

### F15. Narrow ears that stand like blades; gaunt cheek and long jaw corner
- Seen: head at 1 m, `F15_ear_jaw_before.jpg`      Severity: medium
- Cause: the ear target of the base body was pulled long without being made broad; cheek and jaw came from the lean target alone.
- Fix: `face.py`: shell broader, rim rolled, bowl visible, lies against the hair, lobe runs into the jaw; cheek a little fuller, jaw corner shorter and softer. Brow, eyes and mouth unchanged, so she stays stern.
- Proof: `F15_ear_jaw_after.jpg`.
- Rule: judge an elf ear in profile: width at least a third of its height, and a visible bowl.
- Catch it earlier: profile beside the sprite at equal head height.

### F16. The bow hangs in the wrong direction
- Seen: Standing from the front, Walking and Running from the side, `F16_bow_before.jpg`      Severity: medium
- Cause: my comparison sheet put Standing beside the first bitmap of the shot, not beside the bitmap of Standing, so the wrong angle looked right.
- Fix: `carry.py` turns the bow in the hand to the direction read off the standing, walking and hit bitmaps; bow scaled by .952. Length on the native bitmaps 1,225 mm (mean of two side views), model 1,226. Slope from the side in Standing 23 degrees, sprite 24; Walking 10 to 29, sprite 8 to 28; Running 15 to 26.
- Proof: `F16_bow_after.jpg`, `work/cr/gates/bow.txt`.
- Rule: compare a clip only with the bitmaps of the same action (`sa` standing, `wa` walking, `aa` shot).
- Catch it earlier: write the bitmap name into every comparison picture.

### F17. Straight trunk, trousers like pipes
- Seen: body front and side, `F17_trunk_trousers_before.jpg`      Severity: medium
- Cause: the bust, the hollow of the back and the seat were flatter than on the bitmap; no folds; pockets with square bottoms.
- Fix: `skin.py figure()` and `dress.py`: trunk after eleven rows of the native bitmap, all within 8 %; soft folds at crotch, knee and above the hem; pockets round at the bottom (`build.py`).
- Proof: `F17_trunk_trousers_after.jpg`, `work/cr/gates/trunk.txt`. Coverage: vest opening in every frame of every clip at most 56 / 67 / 58 / 48 mm at 1.16 / 1.22 / 1.28 / 1.34 m; before my work 57 / 85 / 59 / 60.
- Rule: measure the trunk by rows too, not only the limbs.
- Catch it earlier: `trunk.py`.

### F18. The fur stands off like a pipe and ends in points at the nape
- Seen: shoulder and nape, `F18_fur_before.jpg`      Severity: medium
- Cause: one roll of equal width along the edge of the cloth, and the edge itself ran in a V at the nape.
- Fix: neckline runs round the nape in one even curve, the roll lies on the shoulder, the side on the cloth ends in long and short tufts.
- Proof: `F18_fur_after.jpg`.
- Rule: the fur follows the edge, so the edge has to be right first.
- Catch it earlier: back view of the collar at 40 cm picture height.

### F19. Pointed fingertips, free hand spread like a claw
- Seen: hands in Standing, `F19_hands_before.jpg`      Severity: medium
- Cause: the last ring of each finger closed in one point; the finger bones kept the open pose of the clip.
- Fix: round fingertips (`low.py`); free hand relaxed, each finger bent a little more than its neighbour (`carry.py`).
- Proof: `F19_hands_after.jpg`.
- Rule: a relaxed hand bends more from the forefinger to the little finger.
- Catch it earlier: free hand from the thumb side.

### F20. The corpse: head bent back, bow in the air, left forearm wrung
- Seen: Dead and the end of Death, `F20_corpse_before.jpg`      Severity: high
- Cause: the head hung back over the quiver; the bow stood on its edge. My own check had missed the third fault: the left forearm was turned by 156 degrees against the upper arm.
- Fix: `carry.py`: back as low as the quiver allows, head on the floor, bent 13 degrees and turned 41 degrees to her left against the chest; right hand flat on the floor, left hand palm down on the bow (turn 28 degrees), bow flat: lowest point 8 mm, highest 49 mm. The fall runs out into this pose from frame 23 and lies still from frame 32; the recorded clip kept rocking to its last frame. Length unchanged. The string lies under the forearm now: elbow a little higher, and from frame 19 to 32 the wrist bends back by about 10 degrees, so the string never enters the bracer.
- Proof: `F20_corpse_after.jpg`, `review/claude/stop_a2/clip_Death.png`.
- Rule: for a corpse print the height over the floor of head, hands and weapon, and the turn of each forearm; test the string against the arm in every frame (`string_cut.py`).
- Catch it earlier: the last ten frames of Death from above and from the side at floor height.

### F21. No deltoid: the arm leaves the shoulder like a pipe
- Seen: shoulder front, back and three-quarter, `F21_deltoid_before.jpg`      Severity: medium
- Cause: the muscle was a 3 mm stroke between two rings of the coarse mesh and got lost.
- Fix: `build.py`: a cap on the outer side that ends in a point above the middle of the upper arm, and a hollow below it. The mid upper arm stays within the limb table.
- Proof: `F21_deltoid_after.jpg`. In the outline it is moderate; the furrows beside it come with the relief in the bake.
- Rule: a muscle that is to be seen in grey must move the outline; a stroke narrower than the mesh rings does nothing.
- Catch it earlier: compare before and after of a small change as a pair, not from memory.

### F22. Legs a little short, shoulders 34 mm uneven
- Seen: table of heights in Standing (`lengths.py`)      Severity: low (lead's addition: lengths)
- Cause: legs of the old bones; the standing pose sank into the left hip.
- Fix: `tall.py`, last step: shin +8 mm, thigh +2 mm, feet keep their places in every clip, bones keep their length to 0.00 mm. `carry.py`: hip 7 mm up, spine straightened by 3.6 degrees, hands lower. All ten heights now within 1.5 % of her height; largest is the lower edge of the bow fist.
- Proof: `work/cr/gates/lengths.txt`.
- Rule: check the heights of elbow, wrist, fingertips, knee and ankle before the thickness.
- Catch it earlier: `lengths.py`.

### F23. A strip of skin shows through the trousers under the waist roll in the shot
- Seen: Attack from .9 s on, front hip; found by `poke.py` after I had made the folds deeper      Severity: medium (not on the lead's list)
- Cause: the hidden skin reached from 13 mm above the waistband to 36 mm below it in one row of large triangles and could not follow the finer cloth.
- Fix: `build.py`: the skin ends 8 mm under the edge and lies 12 mm deep there.
- Proof: `F23_waist_skin_after.jpg`; samples in Attack 39 at STOP A, 140 with the deeper folds, 37 now (none at the waist; the rest are single samples in the armpit and under the neckline roll); close-up of frame 28 and 38 looked at from five directions.
- Rule: hidden skin ends just under the edge of the cloth; do not only push it deeper.
- Catch it earlier: run `poke.py` after every change of a cloth, not only at the stop.

### F24. Small wrong things
- A brown triangle at the back of the waist (left over from an old leather tab): removed.
- The middle hanging tooth was cut by a fold and ended in a wire: teeth lie over the folds now.
- Skin came through the bracer of the corpse: skin under the guards lies 2 mm deeper.
- The lower thong of the vest sank into the thicker fur: it lies on the fur and is taut between the two sides.
- Severity: low (none on the lead's list)

### F25. Locks beside the parting begin with blunt, cut-off ends
- Seen: head from the front, first three-quarter, above, `F25_parting_before.jpg` (review of STOP A2)      Severity: medium
- Cause: the roots of the locks had full width where they start.
- Fix: `hair.py`: thin roots that lie flat on the scalp and grow out of the parting.
- Proof: `F25_parting_after.jpg`.
- Rule: a lock is thin at both ends.
- Catch it earlier: head from above at 45 degrees.

### F26. White spike of the armhole fur in the left armpit
- Seen: shoulder with the arm down, `F26_armpit_before.jpg` (review of STOP A2)      Severity: low
- Fix: `build.py`: the edge of the armhole on the side of the skin lies on the skin, so nothing stands off. Proof: `F26_armpit_after.jpg`.
- Rule: look at a roll of fur with the arm down and with the arm raised.

### F27. The arrow stands about 25 cm past the bow at full draw
- Seen: Attack, `F27_arrow_before.jpg` (review of STOP A2)      Severity: medium
- Cause: the live arrow was .80 m long; the native shot shows .64 to .66 m, 8 cm past the bow.
- Fix: `build.py`: arrow .642 m long.
- Proof: `F27_arrow_after.jpg`; `scripts/tex/arrow_over.py`: 11.6 cm past the middle of the grip on key 32, about 10 cm past its front.
- Rule: print the overhang of the arrow at full draw.

### F28. Fingers in the bow in Death and Dead
- Seen: bow hand, `F28_bow_hand_before.jpg`, 8.5 mm (review of STOP A2)      Severity: low
- Fix: `carry.py`: fingers opened on the grip of the fall and the corpse. Proof: `F28_bow_hand_after.jpg`; `work/cr/gates/grip.txt`: Dead 1.7 mm; Death 3.9 mm (thumb, frame 20), so still .9 mm over the 3 mm that were asked.

(The texts of F25 to F28 were added at STOP B from the pictures and gate files; the worker of that round had left only the pictures.)

## Round of 27 December 2026: paint, STOP B

### F29. Painted hair looks like an artichoke
- Seen: painted hair from above and behind, `F29_hair_before.jpg`      Severity: high (the user rejected a head for its hair)
- Cause: the renders given to the painter carried the full relief of every lock, and it outlined each one.
- Fix: `scripts/pt/repaint_views.py`: hair is rendered soft (lock normals 45 %, relief 40 %); brief: one natural mass, irregular strands, dark roots, no outlines; all five pictures painted again.
- Proof: `F29_hair_after.jpg`, `stop_b/head_eight.jpg`.
- Rule: the painter copies the contrast of the render; show it only the relief you want to see twice.
- Catch it earlier: the first picture of the hair from above, before the other views are ordered.

### F30. War paint doubled on the cheek, and a line from cheekbone to jaw
- Seen: head at 35 degrees, `F30_cheek_before.jpg`      Severity: high
- Cause: front and side picture both had the stroke and the scar, at slightly different places. After the front was limited, the weights of the two views still jumped, and the jump showed as a line.
- Fix: front picture painted again without stroke and scar (`references_repaint/old/face_1/` keeps the first); `project.py`: one even change-over 12 mm wide on the outer cheek, and two bands (tone mixed over 1 cm, detail over the sharp border).
- Proof: `F30_cheek_after.jpg`.
- Rule: a mark (scar, war paint, tattoo) belongs to one picture only; the neighbouring view is painted without it.
- Catch it earlier: compare the marks of all views before the projection.

### F31. Zigzag lines at the neck, the shoulders and the seat
- Seen: neckline and left shoulder, `F31_skin_borders_before.jpg`; seat of the trousers      Severity: high
- Cause: neck, chest and arms are different paint sets. The painter gives every cut edge a pale rim, and each set had its own brightness; on the seat my own shade for "no picture saw this" ran along the same kind of edge.
- Fix: `merge.py match()`: all skin of both atlases is treated as one surface, both sides of a border move to their common mean, and the outer 6 mm are laid anew (tone of the surroundings, detail mirrored from the good skin beside it). The shade is used on the vest's lining only.
- Proof: `F31_skin_borders_after.jpg`, `stop_b/body_five.jpg`.
- Rule: never keep the outermost millimetres of a painted cut edge; grade parts of one material together.
- Catch it earlier: `scripts/tex/dbg.py` shows the texture above and how well a picture saw it below.

### F33. Invented scars: one on each cheek, one on the nape
- Seen: head from both sides and behind      Severity: medium (the sprite has none)
- Cause: the painter added them in three views.
- Fix: the three pictures were edited in small masks only (less than .1 % of the pixels), stroke untouched.
- Proof: `stop_b/head_eight.jpg`.
- Rule: list the marks of the sprite in the brief and say "nothing else".
- Catch it earlier: compare the marks of all views with the sprite before the projection.

### F35. Dark hard-edged patch on the inner upper arm, smears in the armpits, brown patches under the jaw
- Seen: `close_checks.jpg`, Attack keys 13 and 32, Dead      Severity: high (the draw of the bow is what the player sees most)
- Cause: occlusion baked with the arm hanging against the ribs, and the painter's renders carried the same shade into the paint; no picture sees the armpit.
- Fix: `merge.py` `match()`: armpit, inner arm and under side of the jaw get the tone of the lit skin around them and mirrored detail; `compose.py`: 15 % of the baked occlusion left there. The first try reached the lower lip; the mask now ends 14 mm below the mouth and the mouth is never a source.
- Proof: `fixes/F35_armpit_jaw.jpg` (above before, below after).
- Rule: parts that open in a clip take no shade from the rest pose.
- Catch it earlier: look at armpits, throat and crotch in the attack and dead poses right after the first projection (`scripts/tex/dbg2.py`).

### F34. Skin too light by day in the game
- Seen: beside the original sprites, belly and lit upper arm 1.6 to 1.9 times the sprite's brightness by day, 1.1 to 1.3 in the dungeon      Severity: medium
- Cause: tone chosen in the viewer.
- Fix: `tune.json`: skin 8 % darker, same hue; auburn hair of look C darker. Now by day belly 1.76, lit arm 1.51 (the sprite is painted with its own shadows), dungeon 1.15 and .97; darker than this she would be too dark in the dungeon.
- Proof: `stop_b/game_day.jpg`, `game_dark.jpg`, numbers from `scripts/tex/game_colour.py`.
- Rule: day and dungeon together, front and back.

### F32. Cloth like satin, mint-coloured lining and seams, lipstick mouth, frost at the hairline
- Seen: first painted boards of the day      Severity: medium
- Cause: painted light on the folds; white of the fur spilled over the green; the first lip grade was too saturated; painted white stubble does not follow the three looks.
- Fix: `compose.py` (`cloth()`, `fix_face()`): painted light on cloth gets a soft shoulder and the cloth's own hue, lining in the shade; lips painted dark brown-red; stubble becomes shaved skin.
- Proof: `stop_b/materials_1m.jpg`, `stop_b/face_close.jpg`.
- Rule: light belongs to the renderer; what the painter puts on cloth as light is taken out again.

## Round of 27 December 2026: corrections after STOP B (STOP B2)

### F36. Cross folds stacked like rings on seat and thighs
- Seen: trousers in the game and in `body_five`, `F36_trousers_before.jpg` (review of STOP B)      Severity: high
- Cause: `dress.py` laid many folds of the same height round the leg at even steps, and the painter made each one clearer.
- Fix: `dress.py`: 11 soft folds of 1.2 to 2.8 mm at crotch, knee and hem, uneven in height and length, none across seat and thigh; new bake and four new pictures of the trousers.
- Proof: `F36_trousers_after.jpg`, `stop_b2/game_day.jpg`.
- Rule: a fold is a dent on one side of the leg, never a ring. Count them on the sprite first.
- Catch it earlier: grey figure at 300 pixels height beside the sprite; what still reads as a stripe there is too strong.

### F37. Arms stand off, she looks burlier than the sprite
- Seen: front view, `F37_arms_before.jpg`: elbow to elbow 32.4 % of her height, sprite 30.1 % (review of STOP B)      Severity: medium
- Cause: the elbows pointed outwards; strokes for the arm muscles in the normal map were made for the lit grey model.
- Fix: `carry.py tuck()`: elbow turned inwards and back about the line from shoulder to hand in Standing, Walking and Running; the other clips start and end there. Muscle strokes in `skin.py` at 38 %, wider; the cap of the deltoid in `swell.py` softer; four new pictures of the arms. Limb widths unchanged.
- Proof: `F37_arms_after.jpg`, `stop_b2/body_five.jpg` with the outline laid over, `stop_b2/gates/outline_fit.txt`: 31.2 %, no arm edge more than 2.0 % off.
- Rule: measure elbow to elbow, not only the outline of the whole figure.
- Catch it earlier: `scripts/cr/outline_fit.py`. The native frames `aa*` already show the shot, so the standing outline is measured on `sa*`.

### F38. The upper arm pressed into the vest once the arms came in
- Seen: my own check after F37, Walking and Attack      Severity: medium
- Fix: `clear.py` (last step after `tall.py`): where the arm would enter the vest, the elbow swings out about the line from shoulder to hand.
- Proof: `stop_b2/gates/poke.txt`: 0 samples in all clips but Attack.
- Rule: after every change of an arm run the test for skin in cloth over all frames.

### F39. Corners in the outline of the hair, blunt fringe
- Seen: head at 0, 135 and 180 degrees, `F39_hair_before.jpg` (review of STOP B)      Severity: high (the user rejected a head once)
- Cause: all locks had their rows of points at the same place, so the chords lined up into corners; the fringe locks were broad and single; fullness over the forehead and a deep parting made two more corners.
- Fix: `hair.py`: equal steps along every lock with an own start for each (`steps()`), scalp 28 by 10, tips at back and sides stand off 2 to 7 mm, fringe locks narrower and in pairs, parting 3.4 instead of 5.5 mm deep, less fullness over the forehead; `seen()` takes out hair triangles nobody can see and pays for the rest. New UVs and five new pictures.
- Proof: `F39_hair_after.jpg`, `stop_b2/head_eight.jpg`.
- Rule: look at the hair as a black outline from eight sides before the UVs.

### F40. Studs, buttons and quiver mouth with five or six sides
- Seen: one metre, `F40_quiver_before.jpg` (review of STOP B)      Severity: medium
- Fix: `kit.py`: domes with nine sides, `quiver()` with rings of 14 points and a round mouth; paid with hidden triangles of vest, trousers and hair. Total 11,971.
- Proof: `F40_quiver_after.jpg`.
- Rule: what is round in the sprite has at least nine sides at one metre.

### F41. The round quiver changed the corpse
- Seen: `close_checks`, Dead: head turned 30 degrees further, face to the sky, a throat with stains in view      Severity: high (mine, found before delivery)
- Cause: `carry.py` lays the back down as far as the quiver has room. My first round quiver was thicker towards her back, so the back sank less and the head came round.
- Fix: every ring keeps the old depth towards and away from her back, only the other direction is an oval. Death and Dead differ from STOP B by at most 1.7 degrees at the head.
- Proof: `stop_b2/film_death.jpg`.
- Rule: a part that a clip is solved against is not free to change. After a change of the mesh compare every bone of every clip with the accepted ones, not only the parts you touched.

### F42. Black jagged edge under collar and armhole fur
- Seen: Attack key 32, 13 and 36, `F42_lining_before.jpg` (review of STOP B)      Severity: high
- Cause: strips no picture saw got my own dark lining colour, and the ambient shade and the hollow map were multiplied on top. The edge of "seen" follows the triangles, hence the teeth.
- Fix: `compose.py`: the finished colour of the vest never falls below 74 % of its middle tone, fur 62 %, wool 60 %; four new pictures of the vest.
- Proof: `F42_lining_after.jpg`, `stop_b2/close_checks.jpg`.
- Rule: set the floor on the finished colour, after shade and hollows.

### F43. Saw-tooth shade in the armpits, brown blotches on the breastbone, white fur on the belly
- Seen: Attack key 13 and 32, `F43_skin_before.jpg` (review of STOP B); the fur on the belly was my own find      Severity: high
- Cause: shade of the hanging arm painted and baked; the border of the filled area was decided per texel; fur of the waistband painted over the edge of the skin.
- Fix: `merge.py match()`: the area comes from smoothed shade and view maps, breastbone included, and is laid as plain skin; `run()` refills grey-white texels on the trunk; `compose.py`: no relief, hollows or fine normals there. My first fill had grain, which stretched into something like hair when the arm went up; it is now 0.9 %.
- Proof: `F43_skin_after.jpg`.
- Rule: skin that is only seen in one clip is plain. Judge it in that clip, not in the standing pose.

### F44. Reused pictures no longer fitted their frames
- Seen: seams of the bracers and buttons of the pockets off by up to 37 pixels after the new freeze      Severity: medium (mine)
- Cause: the frame of a picture depends on the outline of its parts; hands, pockets, pouch and arrows got another frame.
- Fix: `reframe.py <old frozen folder> <sets>` moves the accepted pictures into the new frame.
- Rule: after every new freeze run `reframe.py` for all sets that are not painted again.

### F45. Dark stain between the legs and below the seat
- Seen: day picture, all three looks, `stop_b2/game_day.jpg` (lead, after STOP B2)      Severity: medium
- Cause: the detailed mesh has a deep crease there; its baked normals lie up to 22 degrees off the game mesh. The painter had also darkened the place by up to a third. Occlusion was only a small part.
- Fix: `compose.py seat()`: within 10 cm of the middle, .80 to .95 m high, the baked normals are 88 % flat and the local tone is lifted to that of the trousers; the twill stays.
- Proof: `review/claude/seat/seat_day_before_above_after_below.jpg`; `scripts/tex/dbg_seat.py` shows the place with one map at a time taken away.
- Rule: take the maps away one by one before touching the colour.

### F46. Neck stood in the collar like a peg; the wider neck then came through the fur
- Seen: review, point 5; then `poke.py`, 266 samples      Severity: medium
- Cause: the neck was thinner than the sprite's at its foot, and the collar had been fitted to that thin neck.
- Fix: `refit.py` neck and `collar()`: the fur and the vest next to the neck move out with the nearest skin, by up to 10.9 mm. The two front edges stay, so the opening at the throat gets no wider below the collar.
- Proof: `poke.py` 9 samples, the same nine as at STOP B2; opening width at eight heights from 1.34 to 1.48 m as before (`work/tmp/open.py`).
- Rule: body and cloth over it change together. Pressing the neck in under the rim instead made it a funnel.
- Catch it earlier: run `poke.py` after every change of the body, and measure the opening, not only the skin through cloth.

### F47. Elbow of the raised arm pointed, lip of the bracer stood off
- Seen: review, point 6 (Fidget)      Severity: medium
- Cause: weights of the elbow bent in one row of vertices; the upper rim of the bracer kept its rest shape.
- Fix: `refit.py elbow()`.
- Proof: `review/claude/stop_c/`; `gates/forearm_turn.txt`.
- Rule: judge an elbow at its greatest bend, not at rest.

### F48. Skin through the shoulder strap
- Seen: review, point 9      Severity: medium
- Cause: the skin below the strap had its own weights and moved out of it when the arm rises.
- Fix: `refit.py strap()`: that skin takes the weights of the strap and lies 5 mm deeper. Two points at the edge of the armhole go out by 4.5 mm instead: going in, they turned the triangle so that it stood through the vest in Attack 34 to 39.
- Proof: `poke.py`, Attack 9 samples, all others 0.
- Rule: at the edge of a pressed-in patch try both directions; deeper is not always better hidden.

### F49. String beside the fingers, bow stiff in the draw
- Seen: review, points 1 and 2      Severity: medium
- Cause: the hand was posed as a fist near the string; the bow had no joints in the limbs, so the string had to grow.
- Fix: `cr/hook.py` solves hand and fingers at five stages of the draw; `cr/shot.py bend()` bends the limbs until the string keeps its length.
- Proof: `gates/string_on_hand.txt`, frames 21 to 33; string 1,123.4 mm in every frame, tips bent by up to 23.4 degrees and at rest again after the release.
- Rule: a string has a constant length; solve the limbs from it.

### F50. Arrow flipped round in one or two frames
- Seen: review, point 3      Severity: medium
- Cause: the way from quiver to string had only a start and an end; the turn between them fell where the hand was quickest.
- Fix: `cr/swing.py` searches the way (clear of bow, head and arm); `steps.py EASE` spreads the angle along it, `OPEN` and `GRIP` let the fingers give way.
- Proof: degrees per frame from 11: 9, 21, 25, 31, 36, 38, 37, 32, 23, 16, 8, 4 (before: last step 31); nearest to the bow 20 mm until it is laid on.
- Rule: way and timing are two things. Fix the way first, then share out the angle with an arrival that slows down.

### F51. Right foot slid in the fall
- Seen: review, point 4      Severity: medium
- Cause: the retargeted step moved both feet at once.
- Fix: `steps.py death()`: the right foot stands until frame 7, then steps.
- Proof: `review/claude/stop_c/film_death.jpg`.
- Rule: name the standing foot for every frame of a fall.

### F52. Weave of the trousers only in the colour, teeth hanging below the fur
- Seen: review, points 12 and 14      Severity: medium, low
- Cause: the weave was painted, not in the relief; the teeth had been hung from the lower edge of the fur.
- Fix: `pt/twill.py`, colour and normals from one phase; `refit.py teeth()`, 10 mm higher.
- Proof: `review/claude/stop_c/`.
- Rule: a woven pattern needs the same phase in colour and normals.

### F53. Far levels: open bow, lost bow tips, skin through the strap
- Seen: `scripts/lod/holes_all.py` and the level boards      Severity: medium
- Cause: the reducer took small pieces away whole and left tubes open; far skin under cloth kept the picture of skin.
- Fix: `lod/reduce.py` (`bowcaps()` closes the tubes, more weight on the horn tips), `lod/maps.py` (skin under cloth carries the picture of the cloth).
- Proof: `gates/holes_level0.txt` to `holes_level3.txt`, mean of Standing over 14 directions, before and after: LOD1 69 and 49 cm2, LOD2 119 and 89. LOD3 did not get better, 244 and 276: there the fur strips are only in the texture and a narrow gap stays between vest and skin, about 20 cm2 a view, not seen at 80 pixels. Level boards in `review/claude/stop_c/`.
- Rule: test every level for see-through in every frame, not in the rest pose only.
- Catch it earlier: close tube ends before the first reduction.

### F54. Holes in the far levels: hems, vest front, bow bands, hair
- Seen: lead, `opus_wave/see_through.py`: LOD1 1,164, LOD2 2,982, LOD3 6,766 rays (LOD0 137)      Severity: high
- Cause: cloth and its lining were two pieces and came apart in the reduction; the inner edge of the lining ended in the air, up to 24 mm off the skin; LOD2 had no vest lining; the bronze bands are open rings; LOD3 has no fur strips, so the edge of the vest was cut straight. My own test (`holes_all.py`) showed the numbers, and I judged them by the level board, which does not show holes.
- Fix: `lod/reduce.py close_up()`: lining and cloth welded into one folded piece, the inner edge 5 mm under the skin on the skin's bones; the bands closed; at LOD3 the edge of the cloth goes out to where the fur ended. This alone gave 326, 482 and 420 rays. Then `lod/line.py`: 136, 110 and 59 triangles copied facing the other way, on the same corners, bones and texture place.
- Proof: `gates/see_through_LOD0.txt` to `see_through_LOD3.txt`: 137, 0, 51 and 0 rays; `gates/cover_levels.txt`: skin where LOD0 shows cloth went from 0.1, 4.0 and 9.8 to 0.1, 0.5 and 4.0 cm2 a view; `gates/same_as_accepted.txt`: LOD0, shadows, skeleton and clips are the same data.
- Rule: weld a lining to its cloth before the reduction and let its free edge end inside the body. Line only what is left.
- Catch it earlier: `see.sh` is now part of `far.sh`. Compare the cloth of every level with LOD0 (`lod/cover.py`): my first attempt closed the holes and showed more skin.

### F55. Air between the parts of the drawn bow on LOD2 and LOD3
- Seen: own enlarged board after F54      Severity: low
- Cause: limbs, collars and riser end under the bronze bands, 7 to 22 mm apart; a coarse band no longer hides that. The see-through test cannot find it, all faces there look outwards.
- Fix: `close_up()`: the ends meet and go 5 mm into each other.
- Proof: `review/claude/stop_c/levels_big.jpg`, the two Attack columns.
- Rule: a test for back faces does not find gaps between closed pieces; look at the joints once against a loud background.

## Mistakes of my own, repaired in the same round
- I first removed the right bracer as an invention, against the user's earlier wish. Read the whole history before removing a part.
- New arm paths twisted the shoulder by up to 90 degrees until `hinge()`; largest turn now 35 degrees in 0.1 s.
- Skin under the vest was pressed in without a mask and shrank the fingers, which hang at the height of the trousers.
- Limb widths were first compared row by row, and the wrist against a view in which it is half hidden. See F5.
- STOP A2: compared Standing with a bitmap of the shot, so the bow's angle was judged wrong (F16).
- STOP A2: overlooked the wrung forearm of the corpse and the fall that kept rocking (F20).
- STOP A2: my first new corpse had the string running through bracer and wrist from frame 19 of the fall; all gates passed, a before and after picture showed it (F20).
- STOP A2: the first new hair had broad roots and a bald strip along the parting (F14).
- STOP A2: deeper folds pushed skin through the trousers in the shot; caught by the gate, not by eye (F23).
- STOP A2: called the deltoid done after a change nobody could see; the pair of pictures showed it (F21).

## Kept
Outline and height; vest cut and its coverage; slim trouser legs; bow with its string, quiver, feathers and arrows; the arrow's path from quiver to string to flight; release at 1.100 s and all clip lengths; Walking, Running and Fidget as movements (only the bow turns in the hand), Death up to frame 22; cloth and hair ramps of the three tiers (used again when painting).
