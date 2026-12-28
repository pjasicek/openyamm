# mm7_m470 (ghoul): what the Claude round fixed

Paths are relative to this project. Before and after pictures: `review/claude/fixes/<place>_before.jpg` and `_after.jpg`; both show the detailed (bake)
mesh in the same grey, because that is where the material comes from. Steps run with `scripts/claude.sh <step ...>` through `opus_wave/leadf_heavy.sh`.
State: STOP B (shape, clips and paint of the near model). F1 to F13 were done before STOP A, F14 to F28 after it. Pictures from F14 on show the game mesh.

### F1. The suit is a film painted on the skin: no edge, no thickness
- Seen: chest from the front, heel from the side, `review/claude/fixes/chest_before.jpg`, `foot_before.jpg`      Severity: high
- Cause: `shape.py` only changed the material of the skin faces above and below a line; no geometry stood on that line.
- Fix: `shape.py`, `cut(name, dist, region)` splits the body faces exactly along the two lines, `hem()` / `hems()` lay a turned, stitched band on the rim. Bake mesh: 14 points per section, 110 and 90 sections. Game mesh: 3 points, 17 and 15 sections.
- Proof: `chest_after.jpg`, `foot_after.jpg`; total 11,970 triangles before, 11,944 after all fixes (limit 12,000).
- Rule: every garment that ends on skin has a band of at least 4 mm on its rim in the game mesh, not only a change of colour.
- Catch it earlier: STOP A, grey picture at 0.5 m of every place where cloth meets skin; if the border is invisible in grey, it is missing.

### F2. Bands on the coarse mesh come out as saw teeth
- Seen: my own first hem, game mesh, chest and heel      Severity: medium
- Cause: the band was sampled at even steps along the rim. The straight pieces cut the corners of the coarse skin and sank below it.
- Fix: `hem()` keeps the rim's own corner points that deviate most (greedy, until n are used), smooths the normals along the rim (sigma 1.5) and makes the section a steep ridge, 7 mm high, with both lower edges 5.5 mm below the skin.
  It came back once: after the trunk was thickened (F12) the old section had a nearly flat lower side (6.2 to -2.2 mm over 16 mm), and a flat side cuts uneven skin in a ragged line. The growth weight was also uneven at the armpit; it is now everything except the arm weights.
- Proof: `review/claude/stopA/detailed_close.png`, rows "game mesh". No picture of the bad state was kept.
- Rule: put the sections of a band on vertices of the mesh that carries it, never at even distances; let its sides meet the skin steeply (45 degrees or more).
- Catch it earlier: look at the game mesh and the bake mesh side by side; the bake mesh hides this fault.

### F3. The leather has no panels, seams or creases
- Seen: hips and knees, `hips_before.jpg`, `knee_before.jpg`      Severity: high
- Cause: `sculpt.py` made folds from regular sine waves around the waist; nothing at groin, knee and ankle, and the sprite's gold seams were thin tubes on top (`RSeam`, `LSeam`).
- Fix: new `suit.py`. `folds()` has two tables of hand-placed strokes (LEG, TRUNK) used by both meshes; `fine()` adds the seams of the sprite (V from hip to crotch, front line, knee chevrons, back seam), stitch puckers, a side strip under the rings, hollows under each ring and pull lines at the lacing. The seam tubes are gone, the triangles went into the hems.
- Proof: `hips_after.jpg`, `knee_after.jpg`, `seat_after.jpg`.
- Rule: place folds where the body bends (groin, knee, waist, ankle) from a list with position, direction, width and depth; no periodic function for cloth.
- Catch it earlier: STOP A `detailed.png`: seams of the sprite must be countable in grey.

### F4. Rings float on the leg and look like nuts
- Seen: leg from the side, `knee_before.jpg`, `cuff_before.jpg`      Severity: medium
- Cause: rings had few sides, lay on the surface and nothing held them.
- Fix: `shape.py`, rings of 10 sides (bake 36 x 12), radius 22.5 / 6.2 mm on the legs and 18.5 / 5.4 mm on the cuffs; `tab()` makes a leather loop through each ring; the strip and hollow below come from `suit.fine()`.
- Proof: `knee_after.jpg`, `cuff_after.jpg`.
- Rule: every metal part needs something that holds it, visible at 1 m.
- Catch it earlier: ask for each fastener "what keeps it there" at STOP A.

### F5. Cuffs are plain tubes
- Seen: forearm from the side, `cuff_before.jpg`      Severity: medium
- Cause: one loft with a constant wall and no rim.
- Fix: `cuff()` with 12 sides and rolled rims at both ends; bake version with creases, overlap seam and ring strip.
- Proof: `cuff_after.jpg`.
- Rule: a cuff has a rolled rim at both ends and a seam; the rim is geometry in the game mesh.
- Catch it earlier: STOP A, cuff at 0.35 m.

### F6. The mane is a smooth pony tail
- Seen: head from the side and back, `mane_before.jpg`, `maneb_before.jpg`      Severity: high
- Cause: one body with about ten even flutes.
- Fix: `shape.py`, mane section: hair body, 9 crest tufts, 6 temple locks, 8 long locks in two layers, 4 thin neck locks, strand noise on the bake mesh. Mistakes of mine on the way: locks that all start at one height draw a saw-toothed line across the back of the head (now 1574 to 1656 mm, staggered), and tuft tips that lift behind the ears look like petals (now they follow the top of the hair body, only the front ones rise). A third one: locks that began at half width stuck out of the hair as flat flakes; `lock()` now starts each one at 30 % width inside the hair.
- Proof: `mane_after.jpg`, `maneb_after.jpg`.
- Rule: at least two layers of locks, roots inside the hair body, start heights spread over 80 mm or more.
- Catch it earlier: silhouette of the mane from behind at STOP A.

### F7. Skin without veins or tendons, and steps on the upper arm
- Seen: arm from behind, feet, `arm_before.jpg`, `foot_before.jpg`      Severity: medium
- Cause: the bake mesh had no small forms on skin. The steps are probably strokes that cross the 3 mm grid of the sculpt.
- Fix: `suit.veins()` for arms, hands and feet; `shape.py --fine` smooths the upper arm (14 rounds, .55) before the veins go on.
- Proof: `arm_after.jpg`, `foot_after.jpg`.
- Rule: smooth the carrier surface first, then add small relief; never the other way round.
- Catch it earlier: grey picture of each limb from behind, light from the side.

### F8. The attack: both arms rise like a puppet's, the claw never goes back
- Seen: Attack f9 to f17 from the player's eye, `review/claude/clips/attack_old.png`      Severity: high
- Cause: `motion.py`, `arms()` drew the swing with eight curves and mixed it over the donor with 88 and 91 %. The gates passed (order of hips, chest, arm and tip was right, no contact), but in the wind-up the hand stayed beside the head and trunk and head stayed frontal.
- Fix: `claws.py` takes trunk, both arms and wrists from one whole donor clip, once mirrored for the right claw and once as it is for the left; feet and lunge stay ours. Six donors on our own body: `review/claude/clips/aud1.png`, `aud2.png`. Chosen: Legends of Might and Magic lich, one-hand swipe (`"lich"` in `work/claude/claws.json`), because its hand goes behind the shoulder and over the head, and the second claw is up when the first lands, as in sprite picture E. Goblin and troll hide the claw behind the face or end at the hip, troglodyte folds the wrist, wight rakes upwards from below, which the sprite does not do.
  Contact second .352, last .20 s played 1.35 times slower, hips 2 frames and chest 1.1 frames ahead of the arm, directions smoothed with sigma .8.
- Proof: `review/claude/fixes/attack_before.jpg`, `attack_after.jpg`, `review/claude/stopA/attack_old_new.mp4`, `attack_strip.png`, `tips.tsv`. Claw tip furthest back -0.17 m before, -0.54 m after. Peaks after: hips f17, chest f18, arm and tip f18 to f19, hit f19. Length 1.4333 s and hit .6333 s unchanged. The second claw lands at .8333 s instead of .8000 s (no event hangs on it).
- Rule: in the wind-up the striking hand must be at least 0.4 m behind the pelvis line or behind the shoulder; take a whole donor for trunk and arms together instead of curves per joint.
- Catch it earlier: STOP A film from the player's eye next to the sprite's attack pictures, and a donor comparison on the own body instead of stick figures.

### F9. A new swing pushed the claws through the own leg and arm
- Seen: check of Attack after F8: left hand against left leg f7, chin against strap f19, palm against own arm f32 and f37      Severity: medium
- Cause: the donor stands with both feet down and has shorter arms; our left knee rises in the wind-up.
- Fix: `claws.py`, `push()`: arm directions moved outwards in the frames concerned, faded in and out over 4 to 5 frames; `motion.py`: the head follows 45 % of the chest's turn.
- Proof: `review/claude/stopA/mesh.txt`: contacts {} in all nine clips with head turns of 35 / 15 degrees; 4 kinds of contact before.
- Rule: after every donor change run the contact check on half frames and with all look corners.
- Catch it earlier: `check.py` directly after the clip step.

### F10. Running sinks into the floor between keys
- Seen: Running, `review/stopB/mesh.txt`: lowest point -5.9 mm      Severity: low
- Cause: 30 keys per second; the planted foot moves in straight lines between keys. Sprint already had 120.
- Fix: `motion.py`, `rate=4` also for Running (89 keys); `measure.py` adapted.
- Proof: -5.9 mm before, -0.5 mm after.
- Rule: runs get 120 keys per second; floor check on half frames, limit 2 mm.
- Catch it earlier: check between the keys, not on them.

### F11. He lands like a plank and stands like a statue
- Seen: Death f16 to f42, trunk without any motion after the impact; Standing, hands do not move for 3 s (`motion_trace/scan.py`: hand 0.0)      Severity: low
- Cause: Death: chest and head curves end on the frame of the impact. Standing: breath of 0.03 rad, arms held at one direction.
- Fix: `motion.py`: one bounce of chest (.10 rad, f15.5 to f22.5) and head (.13 rad, f16 to f24); in Standing the arms rise with the breath and the forearms follow later.
- Proof: `review/claude/clips/death_landing.png`, `standing.png`; end pose and corpse unchanged, no contact.
- Rule: something still moves for at least 6 frames after an impact.
- Catch it earlier: strip of every frame for the 10 frames after the landing.

### F12. Trunk, lower legs and elbows thinner than in the sprite
- Seen: `review/claude/fixes/limbs_before.jpg`      Severity: high
- Cause: only heights and widths of the whole figure were compared with the sprite (`proportions.tsv`), never the thickness of single parts. The side view hid it: the trunk was 19 to 24 % too shallow.
- Fix: `shape.py`, `thickness()` grows trunk, legs, ankles and elbows horizontally about their own middle line, with the same tables for game mesh and bake mesh; `slim()` takes the cuffs in by 10 to 15 %. Joints and clips are unchanged.
- Proof: `review/claude/fixes/limbs_after.jpg`, `review/claude/stopA/limbs.png`, `limbs.tsv`. Before to after: waist -8.6 to +0.3 %, hips from the front -13 to -3 %, calves -16 to -9 %, ankles -13 to +1 % (at 45 degrees still -12 %), elbows -11 to -6 %, cuffs +10 to 0..+5 %, wrists +15 to +2 %.
- Rule: `limbs.py` before the first grey picture: diameter of the largest circle inside the silhouette, sprite and model at equal height, limit 10 % for each part and view.
- Catch it earlier: run it at STOP A. Its numbers are not valid where the arm lies before the trunk (side view of chest, hips and cuff) or where arm and trunk merge (upper arm at 45 degrees); look at the circles in `limbs.png`.

### F13. Shoulder strap cuts the raised arm in the second blow
- Seen: `check.py` / `collar.py`, Attack f24 to f26, 23 crossings, right shoulder from the front      Severity: medium
- Cause: chest turns right while the right arm still hangs across it; the upper arm pressed into the edge of the strap. Raising the strap did not help, because the arm moves into it.
- Fix: `claws.py`, `push()` opens the right upper arm by a further .60 outwards from f20 to f33 and eases it back.
- Proof: `review/claude/stopA/strap.tsv`: 0 crossings, smallest gap 2.5 mm; `attack_strip.png`, f22 to f25.
- Rule: find out which bone the crossing faces belong to before moving the gear; if it is the limb, correct the clip.
- Catch it earlier: strap check in every frame of the attack right after the clip step, not only in Standing.

## After STOP A

### F14. Elbows and hands hang lower than in the sprite
- Seen: front view beside sprite 0, cuff top 22 px too low in a 680 px figure      Severity: medium
- Cause: the rest pose of the arms was judged alone, never at equal height beside the sprite.
- Fix: `motion.py`, arm directions of the neutral pose: upper arm `[.66,-.49,-.57]`, forearm `[.10,-.93,.36]` (x mirrored for the other side).
- Proof: `armheight_before.jpg`, `armheight_after.jpg`; contacts {} in all nine clips afterwards.
- Rule: compare the height of elbow, cuff top, knuckles and fingertips with the sprite at equal figure height, not only the outline.
- Catch it earlier: first grey picture, sprite and model side by side.

### F15. Mane hangs away from the neck and ends in a smooth cap at the back
- Seen: side and back view of the head      Severity: medium
- Cause: the body of the hair followed a free curve; the locks began under it, so that a bare shell was left on the crown.
- Fix: `shape.py`, `mane()`: hair body broad behind the ears and lying on the neck; three locks start on the crown, eight locks leave the body at different heights, two thin locks behind each ear.
- Proof: `mane2_before.jpg`, `mane2_after.jpg`.
- Rule: from the side no daylight between hair and neck; from behind no smooth patch larger than the palm of the figure.
- Catch it earlier: turn the head picture by 90 and 180 degrees at every hair change.

### F16. Splinters instead of teeth, lower left
- Seen: head from 1 m      Severity: medium
- Cause: each tooth gets its lean and length from a sine of its number; for the last three on the lower left this gave short, leaning wedges. With four sides per tooth they look like splinters.
- Fix: `shape.py`, `teeth()`: his lower left takes the values of the upright right side; one tooth stays shorter, so the row does not look mirrored.
- Proof: `teeth_before.jpg`, `teeth_after.jpg`.
- Rule: look at every single result of a computed variation, not only at the average look.
- Catch it earlier: count the teeth in the grey game mesh.

### F17. The corpse holds a hand up with its claws in the air
- Seen: Death, last frame; Dead      Severity: medium
- Cause: the clip only brought the arm down; nothing turned the palm to the floor.
- Fix: `motion.py`: `sink` (f17 to f29): both palms turn to the floor, the forearm takes 60 % of the twist, the fingers flatten and the thumb lies beside the palm.
- Proof: `corpsehand_before.jpg`, `corpsehand_after.jpg`; lowest point of Death -2.1 mm.
- Rule: in the last frame every hand, foot and the head touches the floor or the own body.
- Catch it earlier: picture of the corpse from the side and from above, plus the height of each fingertip.

### F18. The thumb claw floats in front of the thumb
- Seen: hand from the front, gap of about 2 mm, only visible in a close view      Severity: medium
- Cause: `gear()` puts the claw on the joint line; the flesh of the thumb ends beside that line. No gate looks for parts that touch nothing.
- Fix: `shape.py`: thumb claw 11 mm towards the hand and sideways onto the flesh; the root now lies 12 mm inside.
- Proof: `thumbclaw_before.jpg`, `thumbclaw_after.jpg`.
- Rule: a claw root lies at least 5 mm inside the finger, seen from two sides.
- Catch it earlier: distance of each root ring to the nearest skin (`work/claude/tips.py`), not only the contact check: that one is content when nothing touches.

### F19. The ring runs through the leather loop of the cuff
- Seen: hand picture, grey wire on top of the loop      Severity: low
- Cause: loop and ring were scaled with different numbers when the cuff was made slimmer.
- Fix: `shape.py`, `tab()`: height of the loop follows the radius of the wire.
- Proof: `review/claude/stopB/close.png`, row of the right hand. No picture of the fault was kept.
- Rule: parts that belong together take their size from one number.
- Catch it earlier: close picture of one ring after every scale change.

### F20. Dark dots on the forehead below the hair
- Seen: head from 1 m; the dots change colour with the tier, therefore hair and not paint      Severity: low
- Cause: the first points of the hair body lay 1 to 2 mm below the skin; it shone through at the edges of the skin faces.
- Fix: `shape.py`, `tip`: these points lie 9 to 12 mm deep; only the front lock comes out of the skin, as a short point.
- Proof: `forehead_before.jpg`, `forehead_after.jpg`.
- Rule: hidden parts are at least 5 mm below the surface.
- Catch it earlier: look at the darkest tier of the hair, not only at the light one.

## Paint

### F21. The suit looks like a blotchy film, the skin like plaster
- Seen: `paint_body_before.jpg`, `paint_head_before.jpg`      Severity: high
- Cause: eight sheets with several views each, so few pixels per part; then `fill()` of the old `compose.py` replaced the paint by one colour times brightness and added computed noise.
- Fix: 52 pictures, 13 parts with one view each (`psets.py`, `paint_views.py`, `codex_repaint.sh`); `paint_project.py` puts them on the frozen UVs; `paint_compose.py` changes only hue, brightness and contrast per material.
- Proof: `paint_body_after.jpg`, `paint_head_after.jpg`, `review/claude/compare_*.png`.
- Rule: one part and one view per picture; the grade never replaces the paint and never adds noise.
- Catch it earlier: compare a crop of the painting with the same place on the model at equal size.

### F22. Relief is soft: normal maps reduced to 1024, rings shade the suit
- Seen: folds of the suit from 2 m; round shadows of the rings in the leather      Severity: medium
- Cause: 1024 maps, and one bake with the whole detailed figure as source.
- Fix: `bake.py`: body normals at 2048, each part baked from its own kind only; occlusion with the whole figure in a separate bake. The marks of the paint are added to the relief.
- Proof: `paint_cuff_before.jpg`, `paint_cuff_after.jpg`.
- Rule: normals part by part, occlusion with everything.
- Catch it earlier: look at the normal map alone.

### F23. Suit and cuffs almost black in the dungeon
- Seen: `dungeon_before.jpg`      Severity: high
- Cause: cuffs were graded to 46/29/21 on average, judged in the bright viewer; the dungeon light takes most of what is left.
- Fix: `paint_tune.json`: targets leather 107/76/59, cuffs 82/54/42, straps 86/58/45; contrast 1.05 instead of 1.3 and occlusion in the colour 20 to 25 % instead of 40 %. This lifts the dark places and leaves the light ones. Ratios of the leather target R/G 1.41, G/B 1.29.
- Proof: `dungeon_after.jpg`; mean brightness in the dungeon picture (`stopB/dungeon_luma.txt`), before to after: trunk 23.5 to 28.6, thighs 17.2 to 22.5 and 25.9 to 30.4, cuffs 8.6 to 24.9 and 11.5 to 28.8. Shins: left 24.6 to 27.1, right 19.8 to 17.7 (still darker than before).
- Trap: the first grade of this round looked lighter to the eye, but the trunk and legs measured the same as before; only the cuffs had gained.
- Rule: set the brightness of dark materials in the dungeon picture, measured in the same places before and after, then check that daylight still holds. Lift the shadows, not the middle. The viewer shows leather brighter and more orange than the game.
- Catch it earlier: game picture before the fine grade, not after it.

### F24. The face is softer than the suit
- Seen: 1.2 px/mm on the skull; the suit has 1.0      Severity: medium
- Cause: the mane took 40 % of the head atlas.
- Fix: `uv.py`: mane in the 2048 body atlas, head factor 1.8.
- Proof: `face_sharp_before.jpg`, `face_sharp_after.jpg`; 1.96 px/mm on the skull; head atlas 65.5 %, body 69.7 %.
- Rule: only skull, ears and teeth in the head atlas. Print the share of the atlas for each part (`work/claude/dens.py`).
- Catch it earlier: read that table before the first bake.

### F25. Blown-out skin and white rings; blue ground between the fingers
- Seen: first painted candidate, `first_hand_before.jpg`      Severity: medium
- Cause: the paintings are lit, so their skin is brighter than a base colour may be; the blue ground of the picture came along at the outlines.
- Fix: `paint_tune.json`: median of the skin 164/148/127, metal 104/99/92; `paint_project.py`, `align()`: pixels near the ground colour never enter the paint.
- Proof: `first_hand_after.jpg`.
- Rule: median of pale skin below 170; paint on a ground colour that the figure does not have, and reject it.
- Catch it earlier: `grade.txt` prints median, 5 % and 95 % of each material.

### F26. Thin dark lines and a dark patch in the mane
- Seen: head from behind, `mane_lines_before.jpg`      Severity: medium
- Cause: locks lie half in one another. Faces a tenth of a millimetre below their neighbour have occlusion 0 and no paint; at each crossing they come out as a black line.
- Fix: `paint_compose.py`: closed hair takes light and paint of the nearest open hair within 12 mm.
- Proof: `mane_lines_after.jpg`.
- Rule: parts that cross each other share the shading along the crossing.
- Catch it earlier: back view in the lightest tier.

### F27. Hard jagged edge where the wrist goes into the cuff (the dark shadow is replaced by F60)
- Seen: hand from the front      Severity: low
- Cause: pale skin meets the black lining of the cuff along coarse faces.
- Fix: `paint_compose.py`: shadow of the cuff on the last 22 mm of the wrist.
- Proof: `wrist_before.jpg`, `wrist_after.jpg`.
- Rule: every limb that goes into clothing gets a contact shadow of 15 to 25 mm.
- Catch it earlier: hand picture at 0.5 m.

### F28. The chest was painted as fur with carved ribs
- Seen: first set of chest pictures      Severity: medium
- Cause: the brief asked for ribs that "show through" and for fine creases, without saying what must not appear; the painter drew long parallel strokes and deep ribs.
- Fix: `references_repaint_claude/CODEX_BRIEF.md`: pores and creases are tiny dots and short cracks, "never hairs, fur, fibres, wood grain or long parallel strokes", hollows only where the render has them; the good arm and face pictures went along as references; set painted again.
- Proof: `chestpaint_before.jpg`, `chestpaint_after.jpg`.
- Rule: say what must not appear, and give an accepted picture of the same material to every later set.
- Catch it earlier: look at each set at full size before the projection.

## Final review, pass 1: shape and motion (STOP C1)

The numbers in brackets are the points of `review/final/merged_1.md`. Before = the reviewed model (`work/before_final1/`), both drawn in the same grey.

### F29. Box jaw, narrow mouth (A1)
- Seen: `jaw_before.jpg`; jaw 70 thousandths of the height wide, sprite 91; square chin with a flat underside in profile      Severity: high
- Cause: the shape was fitted view by view with circles on the limbs; nobody laid the outline of the sprite's head over the model.
- Fix: `shape.py`, `head_warp()`: one position field for skin, teeth and lips: mouth and cheeks up to 20 % wider, underside of the jaw on a rising line from chin to ear, chin 11 mm forward and 16 % narrower at the tip.
- Proof: `jaw_after.jpg`; `review/claude/stopC1/overlay.png`; width at the upper teeth 93.0, sprite 90.8.
- Rule: move the head with one field over positions, applied to game mesh, bake mesh and teeth alike. Then nothing separates and the normals still fit.
- Catch it earlier: `overlay.py` (outline of the sprite on the model at equal height) at the first grey stop.

### F30. Shoulders too low, trunk too short (A2)
- Seen: `trunk_before.jpg`; crotch 516 thousandths below the crown, sprite 546; shoulder line 15 to 22 too low      Severity: high
- Cause: limb widths were right, so the limb gate passed. No gate looked at where things sit.
- Fix: `reshape()`: shoulders and trapezius 20 to 42 mm up, crotch 48 mm down, neck up to 30 % wider. Joints stay.
- Proof: `trunk_after.jpg`; crotch 543 against 546, shoulder line at 90 from the middle 33 against 30.
- Trap: the first lift also raised the lower lip over the teeth. Leave the face out of a shoulder field.
- Rule: measure places (shoulder line, crotch, ear tips), not only widths: `limb_table.py`.
- Catch it earlier: the same overlay.

### F31. Thin upper arms, bracers like pipes with a knitted roll (A3)
- Seen: `arm_before.jpg`; upper arm 57 and 46, sprite 74 and 59      Severity: high
- Cause: the old gate measured the largest circle inside the outline, which slid into armpit and elbow.
- Fix: upper arm thicker round its axis; cuff radius times .97 to .77 from elbow to wrist; flat turned edge.
- Proof: `arm_after.jpg`; upper arm 65.8 against 68.4, above the elbow 64.3 against 65.1, cuff 65.1 against 66.2. Wrist end of the cuff 43.0 against 38.6, still 11 % wide.
- Rule: measure across the limb at the same marked places of sprite and model, and draw the lines on both pictures.
- Catch it earlier: look at the picture of the measured places, not only at the table.

### F32. Ears too small (A4)
- Seen: `ears_before.jpg`      Severity: medium
- Cause: same as F29.
- Fix: `ears()`: tips 30 to 46 mm up, middle broader.
- Proof: `ears_after.jpg`; the tips lie on the sprite's outline from the front.
- Rule: tips of ears, horns and crests belong in the overlay.
- Catch it earlier: the front overlay.

### F33. Mane of flat strips with blunt ends (A5) (replaced by F51)
- Seen: `mane3_before.jpg`      Severity: high
- Cause: the locks were lofts with a square section and closed ends of 5 to 10 mm.
- Fix: `mane()` new: a rounded mass that follows the sprite's profile, and long locks that are a point at both ends and lie half in the mass (`spindle()`, `lock()`), 5 rows, 10 uneven edge locks, 9 falling ends of different length.
- Proof: `mane3_after.jpg`; back of the crown on the sprite's outline.
- Trap: short locks that stand off look like leaves or scales. Long ones, half sunk, with only the points standing off look like hair.
- Rule: hair is a mass first, then locks with two points and three sides. A three-sided lock costs 18 to 24 triangles.
- Catch it earlier: back view in grey from 2 m.

### F34. The top looked like braces over a corset (A6)
- Seen: `top_before.jpg`      Severity: high
- Cause: the straps were separate bands laid over the edge of the leather.
- Fix: two curves (neck edge and armhole) in `shape.py`; `split()` cuts the skin along them one after the other, so the strap is the same surface as the leather. `hems()` runs in closed loops. The slit runs on 9 cm below the lowest crossing.
- Proof: `top_after.jpg`; hems stay within -4 and +9 mm of their rest place in every clip (`hem_gap.py`).
- Trap: choosing the region of a cut by part label breaks the edge into pieces where weights change. Choose it by position.
- Rule: cut clothing out of the skin along curves; do not lay bands on top.
- Catch it earlier: three-quarter view of the shoulder beside sprite view 1.

### F35. Rings do not show from the front (A7)
- Seen: `rings_before.jpg`      Severity: medium
- Cause: thin wire, tight against the leg.
- Fix: wire 8.0 mm, centre 7.5 mm further out, 12 segments; eyelets 9.4 mm.
- Proof: `rings_after.jpg`.
- Rule: trim that marks the outline of the sprite must stand on the outline of the model.
- Catch it earlier: the front overlay.

### F36. Hand at rest is a closed mitten (A8)
- Seen: `resthand_before.jpg`      Severity: medium
- Cause: all fingers had the same curl and 9 degrees of spread, and bones as thick as the knuckles.
- Fix: `motion.py`: curl times 1, 1.24, 1.04, .92, .80 from thumb to little finger, spread 14 degrees; `shape.py`: bones 26 % thinner between the knuckles.
- Proof: `resthand_after.jpg`.
- Rule: every finger gets its own curl.
- Catch it earlier: hand from the side beside the sprite.

### F37. Torn splinters in the nose hole
- Seen: `nose_before.jpg`      Severity: medium
- Cause: the partition of the nose was reduced to a dozen faces that point every way.
- Fix: `shape.py`: the points inside the hole are drawn to one floor 104 mm in front of the axis; all faces there get the dark material.
- Proof: `nose_after.jpg`.
- Rule: a dark hole needs walls and one floor; leave the anatomy inside it to the paint.
- Catch it earlier: face at 0.3 m in grey.

### F38. The blow was a slap with a bent-back palm (B9)
- Seen: `hithand_before.jpg`; hand 45 degrees back at the hit, fingers 12 to 15 degrees      Severity: high
- Cause: hand and fingers came from the donor, who pushes.
- Fix: `motion.py`: arm from the donor, wrist and fingers from own curves: 20 degrees back in the wind-up, 21 down at the hit, 34 in the pull; fingers 50 to 59 degrees from f8 to the hit.
- Proof: `hithand_after.jpg`; `claw_trace.py`: right wrist 21, fingers 59; left 27 and 64 (a little over the asked 15 to 25 and 40 to 55); `attack_native.png`.
- Rule: a donor gives trunk and arm. Compare wrist and fingers with the sprite's hit frame.
- Catch it earlier: `attack_native.py`: sprite frames beside model frames.

### F39. The hand stopped after the hit and went back the way it came (B10)
- Seen: `through_before.jpg`      Severity: high
- Cause: the donor stops there; the blow was blended back to the stand from f24 on.
- Fix: `claws.py`: own keys after the hit: down, past the outside of the thigh, behind the hip, then back. The left blow lands lower and wider.
- Proof: `through_after.jpg`; right hand 35 cm behind the pelvis at f26, left 12 cm at f34; no contact with thigh or chest.
- Rule: write the path after the hit yourself if the donor has none, and lead the hand wide round a raised thigh.
- Catch it earlier: side film up to the last frame.

### F40. The head swung away from the victim (B11)
- Seen: head turned up to 24 degrees with the chest      Severity: medium
- Cause: the head took the turn of the donor's head and chest.
- Fix: `motion.py`: only 5 % of the donor's head turn and 10 % of the chest's.
- Proof: `claw_trace.py`: 5.2 degrees at both hits, never more in between.
- Rule: the head follows the victim, not the chest.
- Catch it earlier: print the heading of the head at the hit.

### F41. Toes drag in the walk, heel snaps up (B12)
- Seen: `walktoe_before.jpg`; the toes stayed within 2 cm of the floor for 96 cm (right) and 67 cm (left) of the swing      Severity: high
- Cause: two things. No point of the foot had weight on the toe joint, so it was a stiff board. And the foot stayed flat to the end of the stance.
- Fix: `shape.py`: toes on Toe0. `motion.py`, `stance()` and `walkfoot()`: heel strike, flat, then the heel rises to 43 degrees over the ball while the toes stay; clearance in the swing. Running: 20 to 60 mm more clearance.
- Proof: `walktoe_after.jpg`; `toe_drag.py`: Walking 4 and 4 cm, clearance 73 mm; Running 0 and 0. Strides measure 1.550 / 2.210 / 3.919 m as before.
- Trap: a stiff foot on a raised heel lifts the pelvis; the floor correction then drops it 10 cm in one frame. Print the pelvis height per frame.
- Rule: check that the toe joint carries weight before drawing a gait.
- Catch it earlier: `toe_drag.py` with every new gait.

### F42. Hit: thrown back with both soles nailed down (B13)
- Seen: `hit_before.jpg`; lean 30 degrees, body 7 to 9 cm behind the heels      Severity: medium
- Cause: the donor's lean was taken over whole, but not his step.
- Fix: `motion.py`: 42 % of the lean, more twist, a short catching step back with the left foot (20 cm, 6 cm high).
- Proof: `hit_after.jpg`; `hit.png`.
- Rule: a donor's lean belongs to his feet; take both or neither.
- Catch it earlier: side view with a line down from the pelvis.

### F43. The mane stood still, folded or sank into the back (B14)
- Seen: `hairrun_before.jpg`      Severity: medium
- Cause: the pressing joint for the corpse, HairPress, hung on the chest and held up to a third of the weight of the hair behind the head. When the head moved, that part stayed.
- Fix: `rig.py`: HairPress hangs on the head and only presses in Death. `motion.py`: the hair slides with the head, its ends lag behind the step, and `hair_off_back()` measures how deep a lock would lie in the skin and lifts that side by as much.
- Proof: `hairrun_after.jpg`; `mane_trace.py`: ends move 13 mm in Walking, 37 in Running, 37 in Sprint; `mane_depth.py`: straight ahead nothing more than 1 mm deep in Standing, the gaits, Hit and Fidget.
- Rule: solve hair against the skin with a measured depth per frame instead of a fixed push. A joint for one special pose must not carry weight in the others.
- Catch it earlier: print the weights of the hair by joint.

### F44. The corpse's mane was a flat strap with air under it (B14)
- Seen: `corpsemane_before.jpg`      Severity: medium
- Cause: the press moved the ends 14 cm under the head and held them there.
- Fix: `motion.py`: ends only 8 cm, then they sink to the floor and part a little.
- Proof: `corpsemane_after.jpg`; the ends lie 0 to 24 mm over the floor.
- Rule: look at a corpse from the floor.
- Catch it earlier: camera at 3 degrees over the floor.

### F45. Clips did not start in the pose of Standing
- Seen: by `measure.py`: 23 mm in Attack (fingers), 9 mm (head), 2 mm in Hit and in the mane      Severity: low
- Cause: made in this round: three curves had a value other than 0 at the first frame (hook of the fingers, nod of the head, swing of the hair).
- Fix: `motion.py`: they are faded with the clip, or their value at frame 0 is taken off.
- Proof: 0.0 mm at the first and last frame of Attack, Hit and Fidget.
- Rule: after every new curve compare the first and last frame with Standing.
- Catch it earlier: `measure.py` straight after the motion change.

### F46. Direction of the normal map: checked, it was right
- Seen: lead's question after the zombie's F27      Severity: none
- Test: `bump_test.py`: a dome of 7 mm on the left thigh and the belly and a dent on the right thigh went through a copy of `bake.py` (same settings) into a grey model in the private game copy, morning light.
- Result: green up in the image, as glTF and `fs_model.sc` want it. Dome lit on top and dark below, dent the other way round (`normal_check/zoom.png`). Slope decoded as the game does it: domes +0.12 and +0.12, dent -0.14. The relief added from the paint in `paint_compose.py` has the same sign (read in the script, not filmed).
- Rule: Blender's NORMAL bake has green up by default. Do not flip it.

### F47. Knees and calves too thin on the inner side
- Seen: `legs_before.jpg`; inner edge of the leg 10 to 15 thousandths (about 2 cm) short of the sprite from the knee to the calf      Severity: medium
- Cause: the width gate measured across the leg with the rings; the rings were moved out in F35 and hid the missing width.
- Fix: `shape.py`, end of `reshape()`: inner side of the leg up to 16 mm inwards between 200 and 660 mm height.
- Proof: `legs_after.jpg`; `work/claude/legw.py` compares inner and outer edge row by row: inner edge within 7 thousandths everywhere, mostly within 4.
- Rule: compare the inner and the outer edge of a limb each for itself; a width with trim on it proves nothing.
- Catch it earlier: the front overlay between the legs.

### F48. Looking through the model at the slit, the lacing and the hairline
- Seen: `see_through.py`: 218 rays, then 24      Severity: medium
- Cause: made in this round, four places. Toenails and studs had lost their inner caps to save triangles. The cut for the slit ended in the middle of an edge, so the neighbour triangle did not share the new corner. Cords of 4.2 mm radius ended where their stud is only 2.8 mm wide. Skull faces under the hair were removed up to the edge of the hairline.
- Fix: `shape.py`: caps back on the toenails, studs deeper; `split()` also gives the new corner to the neighbour outside its region; cords and ring loops end 5 mm deeper; skull faces near the front hairline stay.
- Proof: 1 ray of 4.15 million is left, inside a ring loop of the left cuff.
- Rule: after every cut through a mesh, list the open edges by part (`work/claude/oe2.py`). To find a hole, follow the ray back to where it enters; the place it reports is the far wall.
- Catch it earlier: run `see_through.py` after every change that removes faces.

### F49. Sliver of the wrist through the cuff
- Seen: first hand picture of this round, left hand from the front; the older model has it inside the cuff (last point of "Known and left", now gone)      Severity: medium
- Cause: one edge ran from the middle of the left forearm straight to the hand. The narrower cuff of F31 is cut by it.
- Fix: `shape.py`: its hidden corner sits at the end of the wrist, as on the right arm.
- Proof: `wristedge_after.jpg`; `check.py` finds no contact there.
- Rule: skin under clothing needs a ring of corners just inside the opening. Fitting the corners is not enough when an edge jumps over it.
- Catch it earlier: pictures of both hands, never only one.

## After the answer to STOP C1 (26 December 2026)

### F50. Chin read as a goatee (replaces the chin settings of F29)
- Seen: `jaw_before.jpg` / `jaw_after.jpg`; the point of the chin stood 1.5 to 2 cm before the teeth      Severity: high
- Cause: the chin was lengthened downwards along its old slope, so every centimetre of length also moved it forward.
- Fix: `shape.py head_warp()`: chin 11 to 14 mm back below the lip (`back`), lower edge from `new`, tip 24 % narrower, brow 10 mm back, breast 25 mm forward.
- Proof: `review/claude/stopC1b/overlay.png`, profile: chin, brow and crown on the sprite's outline to about 1 cm.
- Rule: a longer jaw is moved back by the same amount. Judge it in profile against the outline; the front view hides it.

### F51. Mane read as braids and fat sausages (replaces F33)
- Seen: `mane3_before.jpg` / `mane3_after.jpg`      Severity: high
- Cause: the hair was a sum of separate locks. Every lock has its own outline, so the eye counts locks and sees the skull between them. Short shingled locks looked like leaves.
- Fix: `shape.py mane()`: one closed body (outer line, half width and depth from the sprite's profile), whose surface is a random field that runs with the head; the bake mesh adds strands of 6, 5, 2.4 and 1.3 mm. Only three thin locks at the hairline are separate. The lower edge is a V with points of uneven length.
- Proof: `review/claude/stopC1b/head6_fine.png`; it saves about 90 triangles against the locks.
- Rule: matted hair is one mass with relief, not many locks. Put the mass in the game mesh and the strands in the bake mesh.

### F52. Hair stopped behind the neck instead of coming forward under the ear
- Seen: `review/claude/stopC1b/overlay.png`, profile: background between mane and neck, where the sprite has hair      Severity: medium
- Fix: depth of the mass 132 mm at the height of the ear lobe and 76 mm below it; the curves are smoothed over 9 mm (`calm_`), which also removed a crease across the side.

### F53. End caps of the mane turned inside out
- Seen: 155 see-through rays, Dead and Running, all at the tips      Severity: high
- Cause: the two caps were wound the other way round than the sides; the test turned the whole body by the sum of its first half only.
- Fix: order of the corners of both caps in `mane()`. Two rays of 4.15 million are left.
- Rule: check the winding of caps apart from the sides.

### F54. Nose hole torn on the bake mesh
- Seen: `review/claude/stopC1b/nosez.png`      Severity: medium
- Cause: a hard box in depth cut through the layers of the old septum; layers above each other took turns.
- Fix: one sheet from the rim to the floor, hidden layers 9 mm behind it, three passes of smoothing on the rim. A few steps of about 1 mm stay inside the dark hole.

### F55. Raised hand beside the head, not above it
- Seen: `hithand_before.jpg`; sprite `ad1`, `ad2`, `ae2`      Severity: medium
- Fix: `claws.py`: before each blow the upper arm and the forearm are led to a raised pose (`U`, `V`), then one even swing of 4 frames to the unchanged hit (0.633 and 0.833 s), the forearm a little behind the upper arm.
- Proof: `review/claude/stopC1b/attack_native.png`; claws above the crown at f12 to f15 (right) and f19 (left); peak speed 15.0 and 12.2 m/s, 9.7 and 7.3 at the hit.
- Rule: a higher wind-up makes a longer way. Share it evenly over the frames by angle, do not start later.

### F56. Mane ends of the corpse stood in the air
- Seen: `corpsemane_before.jpg` / `corpsemane_after.jpg`      Severity: low
- Fix: thinner ends (depth 18 and 8 mm). The long middle points lie 2 to 9 mm above the floor; the short points at the sides 14 to 26 mm.

### F57. The chin setting pulled the toes in as well (own fault, from F50 on)
- Seen: the paint pictures of the feet showed the toe claws beside the toes. `review/claude/fixes/foot_before.jpg` (made again from the faulty term) / `foot_after.jpg`      Severity: high
- Cause: `shape.py head_warp()` narrowed the chin with `1-.35*ss(1476,1436,y)*ss(100,150,z)`. That term has no lower end, so everything further down that lies in front of z = 100 mm was narrowed too: the toes up to 81 mm to the middle, some finger parts up to 11 mm. The claws are a part of their own and stayed. STOP C1b already had it with .16; the head pictures cannot show it.
- Fix: every term of the head field fades out between y 1414 and 1392 (`head`), and an `assert` stops the build when it moves anything below y 1380 by more than 1 mm. Feet, hands, UVs and bakes were made again.
- Proof: `work/claude/warpcheck.py`: 0.0 mm at every height below 1360.
- Rule: a field for one part of the body needs a limit on every side. After any change of such a field compare the whole mesh with the one before, not only the part that was meant.

### F58. Suit too light and grey, pattern lost at 5 m (points 15 and 16)
- Seen: `suit_before.jpg` / `suit_after.jpg`, `review/claude/stopC2/day_beside_sprite.png`      Severity: high
- Cause: the brightness was chosen in the viewer. Each painted view also invented its own small marks, which cancelled each other where the views meet.
- Fix: `paint_views.py pattern()` draws the pattern into the renders as a function of the place on the body, so that every view shows the painter the same marks: spots on uneven seed points 19 to 33 mm apart, radius 8.5 to 15 mm, borders bent by noise, and the gold bands along the seams of `suit.py`. The brief tells the painter to keep them. Grade (`paint_tune.json`): leather [64, 43, 31], contrast 1.2, cuffs [56, 36, 27].
- Proof: `work/claude/luma3.py` in the game by day; the numbers are in `review/claude/stopC2/luma.txt`.
- Rule: a pattern that goes over several paint pictures must already be in the renders. Pure noise gave camouflage, round spots gave leopard; bent borders on seed points gave the mottling of the sprite. Take the brightness from a game picture beside the original sprite at the same place (`game.sh sprite_day day`).

### F59. Gold bands painted as clean ribbons
- Seen: `references_repaint_claude/shins_front.png`      Severity: medium
- Fix: `paint_compose.py`, `band` in `paint_tune.json`: the bands are found by hue near the seams, rubbed through by noise (keep .62, wear .42) and made 35 % less yellow.

### F60. Black or grey wrists and elbows in the cuffs (point 17, replaces F27)
- Seen: `cuffskin_before.jpg` / `cuffskin_after.jpg`      Severity: high
- Cause: the occlusion of a closed sleeve plus a wide painted shadow.
- Fix: `paint_compose.py`: occlusion of the skin and the lining at the openings has a floor (.62, .45, .35); the contact shadow is 28 % and ends after 7 mm.
- Proof: `review/claude/stopC2/openings.png` (`scripts/openings.py`): 32 views from above and below in Standing, Attack and Fidget on magenta. 29 show their opening without background or black. In three (Attack 0.35 cuffL_top, Attack 0.63 cuffR_top and ankle_front) the body is in the way or the camera is inside the arm, so they prove nothing.

### F61. Eyes orange with a red rim and burnt out (point 18)
- Fix: `paint_compose.py eye_colour()`: lemon (red about equal to green, almost no blue), deeper only at the corners, thin lid line, emission .42 to .72 instead of full.

### F62. Outline of the ear on the skull (point 19)
- Seen: `skull_before.jpg` / `skull_after.jpg`      Severity: medium
- Cause: the face pictures see the skull behind the ear only at its outline, and the painter draws a shadow there.
- Fix: a paint set of its own, `scalp`: the head without ears, the holes filled smoothly in the render so that no edge is drawn, painted with the finished face as reference. Within 18 mm of the ears and behind them only this set counts.
- Second fault: some faces of the skull are labelled as ear and took the face picture, their neighbours the scalp picture, which left pale triangles. Over the border of the two labels both pictures now run into each other within 18 mm (`paint_project.py`, `line`).
- Rule: choose between two pictures by distance, never by the label of a face.

### F63. Hair painted like wood grain; colours of looks A and B (point 20)
- Seen: `hairpaint_before.jpg` / `hairpaint_after.jpg`      Severity: medium
- Fix: new mane pictures from the new shape (matted, crossing strands, dark roots). Ramps in `paint_tune.json`: A pale ash, middle [152, 136, 102]; B black, middle [10, 9, 10].

### F64. Body skin darker than the head (point 21) (replaced by F78)
- Fix: chest, arms, hands and feet painted with the finished head pictures as reference (`REF="face_front face_back"` for `codex_repaint.sh`), one skin target for all sets.

### F65. Tried and taken back: a filter against single dark texels after the grade
- A median filter that removes spots of up to 16 texels took out 190,000 texels of the head, which is its grain, and made the skin waxy. The dots stayed in the viewer with the filter on and do not show in the unlit render, with or without the filter, so they are not in the base colour of the skin. (The guess of that day, normal map or chart borders, was wrong: see F66.) Only the filter before the grade stays (about 3,500 texels of the head, occlusion rays that met a hair).
- Rule: look at the unlit render first, then decide in which map a speck lies. Count what a filter removes.

### F66. Dots on cheek and hairline: parts that lie in the skin come through
- Seen: `hairline_before.jpg` / `hairline_after.jpg`      Severity: low
- Test: `work/claude/flat.sh` makes one map of the head flat at a time (normal, roughness, base colour, emission) and films the same picture. Flat normals changed nothing. `poke.py` and `poke2.py` then shoot a grid of rays: the upper corner of a tooth stood out of the cheek by a fraction of a millimetre, and hair roots skim the forehead 0.001 to 0.4 mm above it.
- Fix without a new shape (`paint_compose.py`): tooth texels less than .8 mm above the skin and hair texels less than .35 mm above it or buried in it are painted as skin and leave the hair mask.
- Rule: flatten one map at a time before you repair a map. If a dot survives all of them, it is geometry.

### F67. Dark mark beside the nose
- Seen: `nosemark_before.jpg` / `nosemark_after.jpg`      Severity: medium
- Cause: two faults at one place: paint of the hole on the last texels of a chart, and a pinched spot of 5 mm in the occlusion bake.
- Fix: texels of the skin within 9 texels of a chart border are compared with the median of their neighbours IN SPACE (paint and occlusion); the 5 mm spot takes light and paint of the ring round it.
- Rule: a median filter over the image is blind at chart borders, because the gutter repeats the bad texel there.

### F68. Flat patches in the mane below the ear
- Seen: `maneinner_before.jpg` / `maneinner_after.jpg`      Severity: medium
- Cause: no picture saw these faces; they were filled with the mean colour of their surroundings.
- Fix: they take the strands of the outer side of the mane at the same height, mirrored to and fro over its width.

### F69. Skin too bright by day, without shading (replaced by F78)
- Seen: `skinday_before.jpg` / `skinday_after.jpg`      Severity: medium
- Fix: `skin_shade` in `paint_tune.json`: a shade from hollows of about 18 mm, sideways normals and the neck, yellow-green on the head and weaker on the body (the first try was green on the back), and a gain of .765 for the head and .94 for the body.
- Proof, luma by day: face 188 to 145, chest 171 to 155.

### F70. Thigh contrast and dark suit in the dungeon
- Fix: `thigh` .28 (contrast on the thighs only), `toe` .045 (lifts only the dark end), occlusion .15, more of the gold bands kept (.70).
- Proof: thighs by day .40 and .45 (were .34 and .38), belly 51; dungeon thigh 12.0 (was 10.7, sprite 18).

## After the second review: STOP C3 (27 December 2026)

Task: `review/final/merged_2.md` (13 points). Pictures: `review/claude/stopC3/c3_*.png`, before and now, beside the sprite where it shows the place. Triangles, topology and UVs did not change, so the paint of STOP C2 was carried over whole.

### F71. Hair spike behind each ear, torn edge at the nape (point 5)
- Seen: `earlock_before.jpg` / `earlock_after.jpg`      Severity: medium
- Cause: the front edge of the mane hung in the air beside neck and back, and one point of it stood out towards the face.
- Fix: `shape.py mane()`: the edge is laid 2 mm over the skin (nearest place of the neck, up to 60 mm of way, faded over four columns), its outline has two or three thin hanging locks, other places left and right. A last tooth at the height of the ear went with five ring offsets.
- Rule: look at an edge as a line of numbers (`work/claude/edgeline.py`): a tooth of 14 mm is one jump in it.

### F72. Arm like a stick in a lampshade, brown crease at the elbow (point 6)
- Seen: `sleevefill_before.jpg` / `sleevefill_after.jpg`      Severity: medium
- Cause: the top of the forearm filled 62 % of the opening; the change of weight at the elbow was sharp; in Death the forearm turned 126 degrees about its own length and wrung the elbow like a cloth.
- Fix: forearm 47 mm at the top (measured fill .84 to .95 at the three moments), what lies in the sleeve turns with the sleeve, three rounds of smoothing on the elbow weights, the upper arm takes 45 % of the turn of the forearm (hand and elbow stay where they are). Shadow of the cuff on the skin is a thin neutral line now (`cuff_shadow`).

### F73. Resting hand: a palm with four stubs (point 7)
- Seen: `fanhand_before.jpg` / `fanhand_after.jpg`      Severity: medium
- Fix: `motion.py loose`: first joints open to a quarter of the curl, fingers 20 degrees apart instead of 14, fingers 15 % thinner. The claw pose of the attack is as before.

### F74. Top lace on the back sank into the skin (point 8)
- Seen: `backlace_before.jpg` / `backlace_after.jpg`      Severity: medium
- Fix: twelve points of each half of a cord are tested against the skin and the cord is lifted by the largest lack.

### F75. Step in the strap on the shoulder (point 9)
- Seen: `c3_head.png`      Severity: low
- Cause: the skin has a hollow of 9 mm with a shelf in front of it at the collar bone and the leather followed it.
- Fix: one arc, moved after the cuts; corners are still chosen on the old shape, so faces and UVs stay.
- Rule: move points after all steps that choose points, or the painted layout is lost.

### F76. Hands stopped dead and sped up again after the hit (point 12)
- Seen: `review/claude/stopC3/c3_speed.png`      Severity: low
- Fix: `after_hit.py` solves a new clock for the way of the arm after the hit; same path, same hit moment. First frame after the peak: right 67 to 80 %, left 59 to 78 %.
- Follow-on fault, found by the contact list: at frame 24 the right thumb claw went through his own knee. The hand passes 15 mm beside it now (`work/claude/clear.py`).
- Rule: `after_hit.py` must run again after every change of the arm keys in `claws.py`.

### F77. Mane too quiet in the walk, gap under the neck of the corpse (point 13)
- Seen: `corpsehair_before.jpg` / `corpsehair_after.jpg`      Severity: low
- Fix: lift of the mane joints in Walking 25; `dead_hair.py` lays the hair of the corpse on the floor and against the neck.

### F78. Two skins, yellow-green by day and red-brown in the dungeon (points 1 to 3; replaces F64 and F69)
- Seen: `review/claude/stopC3/game_day_dungeon.png`, numbers in `skin.txt`      Severity: high
- Cause: the paint sets had different tints, and the shade of F69 was coloured (green on the head, brown on the body). Daylight hides that, the lamp of the party does not.
- Fix: `paint_compose.py`: 85 % of the local mean colour of the skin is taken out and one target set for all sets, green never above the mean of red and blue; brightness levelled in the broad (3 cm) on head and body; every shade is grey; hollows only from .8 mm depth; skin less shiny (roughness .78, specular .07), which takes light off by day only.
- Rule: measure skin by day AND in the dungeon, from the front AND from behind, as red divided by blue. One picture by day proves nothing.

### F79. Pale patch with a hard edge behind both ears (point 4)
- Seen: `earlock_before.jpg` / `earlock_after.jpg`      Severity: medium
- Fix: the place takes clean skin of the back. Two tries failed first: the strip of the neck repeated like a kaleidoscope, the shoulder blade was too small and smeared at the bottom. `work/claude/donor.py` then searched for a window that covers the whole place. It lies on the spine, whose vertebrae came along as a row of pale lumps, so only detail finer than 6 mm is taken from it. A dark flap at the root of the upper ear needed a zone of its own (`work/claude/pick.py` names the face under a pixel).
- Rule: search for a donor patch and print the distance to it; at more than 4 mm it smears.

### F80. Hair A too grey (point 10)
- Fix: ramp A in `paint_tune.json`, middle [196, 168, 113].
- Proof from behind by day in the game: 103/93/73 before, 119/110/86 now, sprite 118/107/84. The web viewer shows it lighter and paler (208/192/151) than the 181/159/114 of the review; both cannot be met, and the game counts.

### F81. Eyes too bright, outline a splinter (point 11)
- Seen: `review/claude/stopC3/hair_eyes.png`      Severity: low
- Fix: outline an almond with even steps (`eyerim.npz`), `eye_gain` on paint and emission.
- Proof, red channel: by day 246 before, 184 now, sprite 177; in the dungeon 183, 118, 98.

## Third review (merged_3.md), towards STOP D

### F82. Corpse lay on its head alone (A1)
- Seen: `review/claude/stopD/d_corpse.png`, `d_fall.png`      Severity: medium
- Cause: the height correction in `motion.py` lifted the whole figure by its lowest point, a claw or a tuft of hair.
- Fix: `lay_down()` in `motion.py`: from the landing on the trunk tilts until back and pelvis touch, then the neck, each leg, each arm and each hand find the floor with their own bones; chest and pelvis rebound 5 to 12 mm at f19. Hair that would go below the floor is lifted alone. The left arm swings 5 degrees outward at f17 to f36, or the hand went through the side of the thigh at f24.
- Gate: `scripts/floor_gate.py`, lowest point per body part, every frame.

### F83. Mane bent twice like a board in Fidget and Attack (A2)
- Seen: `review/claude/stopD/d_mane_fidget.png`, `d_mane_attack.png`      Severity: medium
- Cause: the locks kept the direction of the chest while they were moved with the head and then pushed off the back as they lay; the whole difference sat in the short piece at the nape.
- Fix: `hair_drape()` in `motion.py`: each side is a chain from the nape; per frame the pitch of its three sections is found so that the hair clears the back and the bend is shared. The other clips keep their hair motion.
- The first version of it had a new fault that no gate saw: from behind, the dark inner side of the hair came through the outer side in Attack f17 to f33 (up to 55 cm2 visible, 27 in the reviewed version, 5 at rest). Each side turned about its own joint and sheared the hair when the head turned. Now both sides turn as one sheet about a middle line, and the search starts from three places per frame. At most 10 cm2.
- Gate: `scripts/mane_gate.py` (depth picture from behind and 35 degrees to both sides, every clip). Picture: `d_mane_back.png`.

### F84. Resting claws hung down (A3)
- Seen: `review/claude/stopD/d_hand.png`      Severity: medium
- Fix: `HOOK` in `motion.py`, bend of the hanging fingers at three joints. Attack fingers unchanged from f7 to f34. Running and Sprint keep the open hand (there the hook came within 13 mm of the thigh). In Hit the hook comes back from f13 on, or the left claws touched the thigh.

### F85. Skin folded through itself at the elbow (A4)
- Seen: `review/claude/stopD/d_elbow.png`      Severity: medium
- Fix: own field for the change of weight between upper arm and forearm (`shape.py`, after the collar bone transfer), found by a search over all clips (`work/claude/elb9.py` right, `elb8L.py` left). No point of the skin moved.
- The first solution passed the gate and was wrong: the skin no longer went through itself, but it came out through the bracer and buried its rim up to 43 mm (Sprint) and 50 mm (Fidget). The second had a square knob at the point of the elbow in Attack and Death. The search now has four conditions: skin not through itself, rim not buried, no sharp corner on the back of the elbow, thickness within -5 / +6 % of the reviewed arm.
- Gates: `scripts/elbow_gate.py` (skin edges against skin triangles within 19 cm of the elbow) and `scripts/sleeve_gate.py` (skin against the bracer), every key of every clip.
- Cost: at the mouth of the right bracer the arm is thinner than before when it is bent hard, 87 % in Sprint and 89 % in Death.

### F86. Lace, strap, flanks, bracer end (B5 to B8)
- Seen: `d_lace.png`, `d_strap.png`, `d_flanks.png`, `d_wrist.png` in `review/claude/stopD/`      Severity: low
- Lace: the front cords are lifted clear of the chest like the back ones, and both ends carry the weight of their stud.
- Strap: the skin under it had walls and shelves up to 6 mm; `shoulder_even()` gives both meshes one evened surface there, and `shoulder_arc()` sets the few trim points along the evened rim, closer where it bends more (they stood up to 88 mm apart).
- Flanks: under the armpit the trim runs into the side panel (lower, not raised).
- Bracers: the last strip is wider and the end is closed towards the wrist.
- The cuffs keep the painted diagonals (`shape.py`, "diagonals kept as painted"), or the frozen UVs would not fit.

### F87. Mane of the corpse (B10)
- Seen: `review/claude/stopD/d_corpse_mane.png`      Severity: low
- Fix: `dead_hair.py` starts from the hair as it hangs from the head, not from drawn offsets, and works with 24 starts. Below the ear `HairPress` carries the head's share of the weight: the same in every living clip, free on the corpse.

### F88. Paint: wedge in the hair, soles, line in the left cuff (B9)
- Seen: `review/claude/stopD/d_paint.png`      Severity: low
- Hair behind the ears: the wedge is a place of coarse texels in the frozen UVs; the grade had set it to one middle tone. It now takes the waves that lie 38 mm behind it, each texel the mean over the surface it covers (`hair_wedge` in `paint_tune.json`). Strands finer than a texel are not possible there.
- Soles: one face of each sole kept a pale picture of its own. The sole has one tone, the grain stays.
- Left cuff: no fault of the model, nothing changed. The line shows only in headless Chrome with the software renderer (SwiftShader): 86 pixels there, 0 on the graphics card with the same file and view (`work/claude/vw.sh`, `vwg.sh`, `vwline.py`). The two triangles at the join have bit-identical corners, weights and normals; the software renderer still leaves samples open and the pale arm inside the sleeve shows. Evening the edge texels was tried and taken out: it cut the pattern at the join.

## Known and left

- On the inner front edge of the mane beside the neck some places are flat and streaky from 30 cm: the edge moved (F71) but kept its UVs, so few texels cover much surface there. Only new UVs for the mane would cure it.
- By day the forehead and chest are brighter than the sprite (it is the price of the right tone in the dungeon and from behind); within the limit of the second review.
- The hands keep 80 and 78 % of their speed after the peak; the left hand holds its speed for one frame (7.4 to 7.5 m/s) before it falls.
- `look` limits in `actors.yml` belong to the actor, not to a clip. They cannot be smaller during Attack only.
- At Attack f11 one corner of the mane under the ear lies up to 37 mm in the raised shoulder; the pictures show the hair resting on it.
- In Attack and Fidget, with the head turned to its limit (35 / 15 degrees), one side of the mane goes 5 cm into the shoulder; straight ahead it does not. In Attack the chin meets the raised shoulder at the limit.
- With the head turned to its limit (35 / 15 degrees) the points under the ear touch chest or shoulder in Running and Sprint too; `headgap.py` gives about 10 mm. Straight ahead nothing touches.
- In the viewer at 1 m three or four single pixels at the hairline are still about 20 % darker than the skin; cause not found (no T-joints, no open edges, not the normal map). They do not show in the game by day. A pale speck of two pixels lies in the nose hole in the viewer. Two very small dots remain beside the nose in the game at 1 m.
- In the dungeon the suit is a little darker than the sprite; making it lighter would break the target by day.

## Kept (Astra's good work)

Heights and pose of the figure, skull face with teeth, ears and eyes, hands and claws, the 60-joint rig and its weights, the lunge and foot work of the
attack, Hit, Fidget, Walking, Sprint, the fall of Death, strides 1.55 / 2.21 / 3.919 m, look limits 35 / 15 degrees, the contact check itself.
- Left: about six triangles behind the left ear have texels 9 to 16 mm long in one direction. On the corpse they look like small flat tiles in the light; their colour is not paler than the mane (measured). Only new UVs would cure it.

## STOP E, lighter levels (27 December 2026)

- **F89** Bracers on the lighter levels: the skin of the arm came through as a white stripe. The arm is sliced behind both mouths and closed, its ends go towards the axis (`far_mesh.py`: `cut_arms`, `loop_lock`, `caps`, `tuck`).
- **F90** Claws floated beside shrunken fingers at LOD3: one corner of the finger is kept at the root of every claw (`TIPS`).
- **F91** Hair colour on face, ears and neck in colours b and c on every lighter level: the bake had taken the unused `Head_mask.png`. The head has no region now.
- **F92** The upper cross of the front lace was missing and the teeth were too light: rays start 36 mm over the chest; the gap round the teeth takes the dark of the mouth, never the lip.
- **F93** One looked behind the ring plates (1 ray in 20,000 on LOD1 and LOD2): they reach 15 mm deep and are closed below. Now 252 and 208 of 115 million rays.
- **F94** Arm, pelvis and hand up to 4 mm under the floor in Death and Dead at LOD2: `lift()` raises such corners. All levels are at 0.4 mm or higher there.
- Tried and taken out again: pulling the shadow meshes behind the colour mesh in the rest pose. In motion they stood out as much as before and lost 20 mm of height.
