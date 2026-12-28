# mm7_m430 (wight): what the Claude round fixed

Paths are relative to this project. Pictures: `review/claude/fixes/<place>_before.jpg` and `_after.jpg`. New scripts are in `claude/`; Astra's `scripts/` are untouched.
State: shape and clips (STOP A4), 82 entries: F1 to F18 from STOP A, F19 to F41 from STOP A2, F42 to F54 from STOP A3, F55 to F82 from STOP A4 (points 1 to 10 of lead F's A3 review and what came up on the way). F1 to F3 are found and measured; their repair is new UVs and paint and gets its proof at STOP B.

### F1. The robe looks smeared: the weave of the paint sheet is gone
- Seen: chest and belly from the front, `review_astra_vs_claude/`, `fixes/belt_before.jpg`      Severity: high
- Cause: `claude/weave_loss.py` follows the same texels through every step (`review/claude/weave_loss.txt`). Detail of the sheet `work/s4/cloth_paint.png` that is left: projection 86 %, mixed with the flat colour 58 %, after the generated grain still 58 %, but the correlation with the sheet falls to 0.67. Chest and belly: 64 % after the projection, 30 % at the end. Three causes, by size: (1) the sheet held four small pictures, front and back only, so 38.5 % of the outer cloth was seen by no camera and 65.6 % was weak (confidence below .35); (2) `finish_paint.py` mixed every texel with a flat colour, paint weight at most .85, mean .63; (3) generated grain, nap and mottle was laid over it to fill the loss. The sheet itself was small too: 668 pixels per metre on the upper and 556 on the lower half, the atlas has 775.
- Fix: planned for STOP B: one view per picture for every garment, no flat colour under the paint, no generated grain.
- Proof: open until STOP B; the same script measures it again.
- Rule: at least 85 % of the sheet's detail and a correlation of .9 in the final PNG for every garment, and no outer texel without a camera (limit 3 %). The sheet needs at least 1.2 times the pixels per metre of the atlas.
- Catch it earlier: run `weave_loss.py` after the projection and after the grade, not after the review.

### F2. The bottom 15 cm of the robe has no paint at all
- Seen: hem from the front, `fixes/hem_before.jpg`      Severity: high
- Cause: `finish_paint.py` line 57 multiplies the paint weight by `ss(.15,.295,Z)`. Below 15 cm the weight is 0.00 and 0 % of the sheet is left: a brown gradient into black with noise.
- Fix: the hem gets its own set of pictures (STOP B). Dirt becomes part of the paint, not a mask that removes it.
- Proof: open until STOP B.
- Rule: a mask for dirt, blood or wear may tint the paint, never replace it. Print the mean paint weight per 10 cm of height; no band below .9.
- Catch it earlier: STOP B, weight per part and height in the projection log.

### F3. The inside of the robe takes an eighth of the atlas
- Seen: atlas inventory in `review/claude/weave_loss.txt`      Severity: medium
- Cause: every part was packed at the same 770 to 800 pixels per metre; the lining, seen only in Death, holds 13.0 % of the used atlas.
- Fix: new outer mesh parts share one chart with their back faces (`twin()` in `claude/mesh.py`); the lining gets a small scale in the new UVs (STOP B).
- Proof: open until STOP B.
- Rule: linings and hidden surface at half the scale or less; together at most 4 % of the atlas.
- Catch it earlier: list pixels per metre and share of the atlas per part before the paint.

### F4. The hem ends in black spikes, the holes are polygons
- Seen: hem from the front and side, `fixes/hem_before.jpg`      Severity: high
- Cause: tears were cut into a coarse ring of triangles, so every tear is one triangle; the points lay on the floor and were darkened to black.
- Fix: `claude/cuts.py` draws the torn edge once as a map (0.5 mm per pixel: ripped line, tongues, slits, single threads, moth holes); `claude/mesh.py`, `skirt()`, is a new robe whose last rows carry that map as alpha (`alphaMode: MASK`, supported by the engine on skinned models and in shadows). The outer cloth has a back, set off by its own thickness. Levels without alpha follow the same line with their outline.
- Proof: `fixes/hem_after.jpg`. Pure black is a matter of the paint (STOP B).
- Rule: tears and threads finer than one triangle belong into alpha, not into the outline. No free corner of a cloth edge is a single triangle.
- Catch it earlier: STOP A, hem at 0.6 m, in grey.

### F5. Sleeve ends are pointed fingers
- Seen: left sleeve, `fixes/cuff_before.jpg`      Severity: medium
- Cause: same as F4, three hand-cut points per sleeve, cut from the sleeve's own coarse edge.
- Fix: `mesh.py`: hanging ends (LTails, RTails) as one curtain with its own cut map, and a frayed lip on the cuff (LFray, RFray).
- Proof: `fixes/cuff_after.jpg`.
- Rule: a hanging end is a sheet with a drawn edge and thickness, not a fan of points.
- Catch it earlier: STOP A, sleeve at 0.5 m from the side.

### F6. The belt is a thin wire with a ring for a knot
- Seen: belt from the front, `fixes/belt_before.jpg`      Severity: medium
- Cause: tube of even radius with a sine pattern as braid; the knot was a closed ring pressed on it.
- Fix: `mesh.py`: thicker rope that lies in the gathers of the cloth, a reef knot of two hooked bights with one turn round both, and two ends of different length that start inside the knot, each with a tuft. The strands of the rope are modelled in the detailed mesh (`claude/high.py`).
- Proof: `fixes/belt_after.jpg`.
- Rule: a knot must show where each end goes in and out. If you cannot trace both ends with a finger, it is a ring.
- Catch it earlier: STOP A, knot at 0.3 m.

### F7. The hair is a white plastic slab, with daylight at the nape
- Seen: head from the back and side, `fixes/hair_before.jpg`; Death 33 to 36      Severity: high
- Cause: ten even flutes of the same width that end on one line, standing 3 to 8 cm off the neck.
- Fix: `mesh.py`: a dark underlayer close to the skull and ribbons in uneven layers with cut-out strands over it (map from `cuts.py`), tapering towards the back; the underlayer ends in a tapered zigzag, not in a cut-off block.
- Proof: `fixes/hair_after.jpg`.
- Rule: hair needs at least three widths of strand, ends at uneven heights, and a dark layer below it that closes the nape in every clip.
- Catch it earlier: STOP A, head from the back and side, and the lying corpse from the head end.

### F8. One seventh of the triangles is never seen
- Seen: not visible; found with `claude/hidden.py`      Severity: low
- Cause: throat, ribs and arms were modelled complete under the robe and never cut.
- Fix: `hidden.py` casts 110 directions from four points of every face over all clips and head turns; faces that never see the open air are left out. Cloth with alpha does not count as cover.
- Proof: about 1,450 triangles gone (throat, ribs, arms inside the sleeves); they paid for hem, hair and knot. LOD0 has 10,803 triangles, limit 12,000.
- Rule: run the test after the last change of a clip, never before, because a new pose opens other views.
- Catch it earlier: before the UVs, so that hidden surface takes no atlas.

### F9. The attack is a poke: the blade never goes back, the wrist is locked
- Seen: Attack from the victim's eye and from the side, `fixes/attack_eye_before.jpg`, `attack_side_before.jpg`      Severity: high
- Cause: the hand went behind the head, but the blade kept pointing at the player: the wrist stood at the angle of Standing in all 46 frames. The tip was fastest two frames before the hit and pointed 41 degrees past the victim at the hit.
- Fix: four real blows were put on his own body and filmed side by side (`review/claude/attack_audition.jpg`); a two-beat downward chop won because it alone turns the whole body and brings the weapon far behind the shoulder. `claude/attack.py`, `solve()`: arms by direction, body turn from the lines hip to chest and shoulder to shoulder, blade in the plane of the forearm, wrist cocked by hand (`cock`), own stand at both ends. Settings in `claude/clipset.py`, `Attack()`. Donor names stay in `work/`.
- Proof: length 1.5 s and hit at .60 s unchanged. Speed peaks one after the other: hips frame 10, chest 10 to 11, upper arm 18, forearm and blade 19; tip 16.4 m/s on frame 18, the frame of the hit. `fixes/attack_eye_after.jpg`, `attack_side_after.jpg`, `review/claude/gates/energy.txt`.
- Rule: at the end of the wind-up the tip is behind the shoulder as seen from the side; the tip is fastest on the hit frame or one before.
- Catch it earlier: film from the victim's eye height (1.65 m, 2.6 m ahead) at the first stop with clips.

### F10. The robe is a rubber tube planted on the floor
- Seen: Attack, Hit, Death from the side, `fixes/attack_side_before.jpg`      Severity: high
- Cause: the hem joints were tied to fixed places on the floor, everything between was interpolated. The body moved, the cloth stretched.
- Fix: `claude/cloth.py`: `robe()` two chains with weight and a fixed length, softer towards the hem, floor as a limit; `sleeves()` and `cords()` pendulums that lie down on the floor or on the robe; `hair()` lifts when the back falls away; `ground()` tests the real hem mesh against the floor.
- Proof: hem never under the floor in Attack, Hit and Dead, at most 3.8 mm in Death (before: 63.8 mm).
- Rule: a long robe comes after the hips by 2 to 5 frames and its hem moves in every strong clip.
- Catch it earlier: strips from the side with the hem marked; if its outline is the same in all frames, it is planted.

### F11. The hit answers too late
- Seen: Hit from the side      Severity: medium
- Cause: frames 0 to 2 stood still, the peak came on frame 6 of 15.
- Fix: `clipset.py`, `Hit()`: same body motion, time warped so that the peak is on frame 4; robe, sleeves, cords and hair solved over it.
- Proof: length 0.5 s unchanged; `fixes/hit_after.jpg`.
- Rule: a hit moves in frame 1 and peaks by .15 s.
- Catch it earlier: strip of every frame from the side.

### F12. He dies like a plank that floats
- Seen: Death 20 to 34 from the side, `fixes/death_before.jpg`      Severity: high
- Cause: trunk, neck and robe were turned by one shared fall curve; the body lay flat in the air at frames 26 to 34 and the hem stood up as a plate.
- Fix: `clipset.py`, `Death()`: a real fall (thrown back, arms up) as donor, landing on the back at frame 19, hem down at once after it (frame 20), robe settled by frame 32; runs into the former corpse pose. Corpse: rope ends turned off the robe, everything set on the floor, front of the robe lifted off its lining.
- Proof: length 44/30 s unchanged; `fixes/death_after.jpg`.
- Rule: hips, shoulders and head must not lie on one straight line while he falls; the first part to land is the pelvis or the back, the cloth is last.
- Catch it earlier: strip from the side with every second frame.

### F13. My own trap: a new clip was read with the numbers of the old one
- Seen: Attack exploded after the export      Severity: high while it lasted
- Cause: `write.py` cut the binary at the first mesh accessor, but new clips are appended after the meshes.
- Fix: the exporter copies only accessors that skin and animations name, by index.
- Proof: `review/claude/gates/check.txt`; clips that were not replaced keep their values.
- Rule: never cut a GLB by position; follow the indices.
- Catch it earlier: compare joint tracks of the export with the source for one frame of every clip.

### F14. Arms, wrists, hands and shoulders thinner than the sprite, robe wider
- Seen: figure and sprite at equal height, `review/claude/limbs.jpg`, numbers in `limbs.txt`      Severity: high
- Cause: the body was built from the drawn masters, never measured against the sprite. Upper sleeve about 147 mm where the sprite has 226, wrists 30 to 35 % and fist 23 % too thin, free hand 13 % too short, blade 23 % too narrow; robe 9 to 18 % too wide and the hem 46 % too deep from the side; shoulder line 17 % too narrow.
- Fix: `mesh.py`: `plump()` (sleeves fuller round the arm bone), `bony()` (wrists, hands), `broad()` (cowl and sleeve tops at the shoulder line, the V opens half as much), new radii of the robe `RX`, `RY`; `dagger.py` (blade).
- Proof: `claude/limbs.py`, front: shoulders at 1,474 mm 325 / 328, sleeves at 1,334 mm 585 / 624, robe at 493 mm 421 / 450, hem at 72 mm 843 / 828 (sprite / model, mm). Bands still over 10 % are listed in `HANDOFF.md`.
- Rule: width of sprite and model per height band, front and side, limit 10 %.
- Catch it earlier: run `limbs.py` on the first grey body, before weights and UVs.

### F15. My own trap: the lining came through the hem, its lid was a flat disc
- Seen: hem from the front at 0.6 m, tears showed a grey plate      Severity: medium while it lasted
- Cause: the lining followed the old, wider robe and was closed by a flat face at floor height.
- Fix: `mesh.py`: lining drawn in between 60 and 170 mm and closed by a hollow (its own first rings again, turned inside, with a dome); 5 mm more room between 130 and 620 mm, because in the corpse the robe lies flat on it and grey polygons showed through (up to 1.1 mm).
- Proof: `fixes/hem_after.jpg`; seen from above no lining pixel in the corpse (43 before), `claude/lining.py`, `gates/lining.txt` (the counts at frames 20 to 24 are the open hem).
- Rule: after every change of the outer cloth, measure the lining against it; what is seen through a tear must be dark and deep, not a plane.
- Catch it earlier: hem picture with the lining in a strong colour.

### F16. My own trap: hair without a back, caps wound the wrong way
- Seen: `see_through.py` found 16,844 rays through the model (before: 0). My pictures did not show it, because Blender draws back faces and the game does not. From the front, left of the face, one looked through the side of the hair      Severity: high while it lasted
- Cause: only the lower half of the hair sheets had a back; the end caps of the underlayer were wound inwards (8 parts).
- Fix: `mesh.py`: backs for the sides of the sheet and for the whole side locks, 1 mm and 0.6 mm behind them; caps turned.
- Proof: `claude/cull.py` draws the model as the game does (front faces only, with alpha); left are lines one pixel wide at cut edges. `gates/cull.txt`, `gates/winding.txt` 0 inverted parts.
- Rule: every open sheet needs a back wherever a clip or a view shows its inside. `see_through.py` ignores alpha and counts the thickness of a double sheet, so its number alone says nothing on models with cut edges: look at `cull.py`.
- Catch it earlier: use the culled picture in the first grey round, never only Blender's.

### F17. The larger left hand held the corpse off the floor
- Seen: Dead from the side, a gap under the back      Severity: medium
- Cause: `corpse()` sets the lowest point on the floor; after F14 that was one fingertip.
- Fix: `clipset.py`: `LIFT`, left hand turned up at the wrist by 18 degrees.
- Proof: skull 6 mm, back 11 mm over the floor, `gates/contacts_all.txt`.
- Rule: the parts that carry a corpse are back, head and robe. Print the height of every part, not only the minimum.
- Catch it earlier: height per part after every change of hands or weapon.

### F18. The neck grows by half when he dies
- Seen: Dead from the head end, `fixes/corpse_before.jpg`      Severity: medium
- Cause: the former clip moved neck and head 83 mm away from the chest to make room; chest to neck was 221 mm where the standing figure has 150.
- Fix: `clips.py` `NECK` .083 to .015 (158 mm); head, neck and hair finish their turn when the back lands (frame 21) instead of at frame 30; the hair is led past the knife sleeve (`HAIRSIDE`).
- Proof: `fixes/corpse_after.jpg`, no contact of hair, chin or sleeve in Death and Dead.
- Rule: no joint of trunk, neck or limbs changes its distance to its parent by more than 10 % in any clip.
- Catch it earlier: print joint distances per clip against Standing.

### F19. An old man's head instead of a skull
- Seen: head beside the sprite, `fixes/head_before.jpg`      Severity: high (lead, STOP A)
- Cause: the head was a retouched living face: small round sockets, a nose, lips over the teeth, soft brow.
- Fix: `claude/skull.py` builds a skull as an implicit body in one piece with neck and collar bones (brow, cheekbones, angular sockets and nose hole cut out, narrow jaw, single teeth); `claude/skin.py` reduces it for every level.
- Proof: `fixes/head_after.jpg`, `stopA2/head.jpg` (same size beside the sprite in four views).
- Rule: a head is judged beside the sprite at the same pixel size, from four sides, before anything else is done to it. Wrong bone structure is rebuilt, not retouched.
- Catch it earlier: STOP A, head board with the sprite in the same row.

### F20. The hair is a slab with a blunt end
- Seen: side and back, `fixes/hair2_before.jpg`      Severity: high (lead, STOP A)
- Cause: one thick strip hung free behind the skull; it began in a step on the crown and ended in a straight edge.
- Fix: `claude/mesh.py`: closed body of hair that lies on skull and neck, rows sunk into the skull behind the crown, single clumps with their own points over it, strands from the temples in front of the ears, tail that ends in a point on the back; its last rows carry a cut map.
- Proof: `fixes/hair2_after.jpg`.
- Rule: hair starts inside the skull (first row 2 to 4 mm deep) and every lock ends in one point; no two neighbouring locks end at the same height.
- Catch it earlier: picture from the side and from behind at 0.5 m in grey.

### F21. The upper robe looks inflated, the armpits are open stars
- Seen: `fixes/robe_before.jpg`      Severity: high (lead, STOP A)
- Cause: chest and sleeves were smooth tubes without a direction of pull; the round sleeve met the chest in a fan of narrow triangles with weights that changed within one triangle.
- Fix: `claude/drape.py`: collar as a draped roll, folds that hang from both shoulders and meet on the breast, sleeves flat above and heavy below, 2,450 triangles of the game mesh spent on the folds themselves; weights round the armhole smoothed over the surface.
- Proof: `fixes/robe_after.jpg`; widths `limbs.txt`.
- Rule: folds deeper than 6 mm belong into the game mesh, not only into the normal map. A sleeve hangs from the upper side of the arm: seen from the front its upper outline is the arm, its lower one is cloth.
- Catch it earlier: grey picture of the chest at 0.8 m with light from the side.

### F22. The skirt is a column with even flutes
- Seen: `fixes/skirt_before.jpg`      Severity: medium (lead, STOP A)
- Cause: folds were a cosine round the body with one wavelength.
- Fix: `claude/mesh.py`, `skirt()`: fifteen folds listed one by one with their own angle, width, depth and lean; few reach the rope, three run out before the hem.
- Proof: `fixes/skirt_after.jpg`.
- Rule: no two neighbouring folds with the same width; at least a third of them start below the belt.
- Catch it earlier: a horizontal cut at knee height as a line; its peaks must not be evenly spaced.

### F23. The hem swings like the rim of a bell
- Seen: Attack and Hit from the side      Severity: high (lead, STOP A)
- Cause: hem rings turned with the solved robe, so one side of the hem dived under and the other rose off the floor.
- Fix: `cloth.py`, `robe(drag=)`: friction on the two lowest rings, both kept level; the solved chain starts exactly in the pose of frame 0.
- Proof: hem of Attack 0.9 to 6.4 mm and Hit 1.1 to 4.4 mm over the floor on every frame, `gates/contacts_all.txt`.
- Rule: a robe that touches the floor drags: its rings above the floor never tilt more than the floor.
- Catch it earlier: lowest and highest corner of the hem ring per frame.

### F24. In a walk he glides like a chess piece
- Seen: Walking, Jog, Running, Sprint from the side      Severity: medium (lead, STOP A; the native frames show the knees)
- Cause: the robe followed one slow wave per cycle.
- Fix: `clipset.py`, `step()`: the front of the robe is pushed out twice per cycle and turns towards the swinging leg, hem later than knee; the slow wave is reduced to a quarter.
- Proof: front edge at knee height moves 57 mm (sprite about 60) in Walking and 69 mm in Running, two peaks per cycle; `stopA2/walking_side.jpg`.
- Rule: under a closed skirt the knees must still be readable: two pushes per cycle, amplitude measured on the native frames.
- Catch it earlier: front edge at knee height as a curve over one cycle.

### F25. Throat flap and prong at the armpit of the corpse
- Seen: Dead from the head end, `fixes/corpse2_before.jpg`      Severity: medium (lead, STOP A)
- Cause: skin of the shoulders had the weights of the neck and came out of the collar when the head rolled; the sleeve seam had one-sided weights (F21).
- Fix: `skin.py`: shoulder skin follows the chest; triangles next to a visible one are kept by `hidden.py` (their removal had opened slits in the throat).
- Proof: `fixes/corpse2_after.jpg`.
- Rule: skin below the collar follows the chest only. Whoever deletes hidden triangles keeps one ring round everything that is visible in any clip.
- Catch it earlier: the corpse from the head end at 0.8 m, in every round.

### F26. One sleeve end carries the whole corpse
- Seen: Dead, 35 to 50 mm of air under the back      Severity: medium
- Cause: the body was lifted until its lowest point touched the floor, and that was the tip of a hanging sleeve.
- Fix: `cloth.py`, `sleeve_floor()`: soft parts are lifted by their own joints, only skull, back and skirt set the height.
- Proof: skull 14, back 8, skirt 18, hair 7 mm over the floor.
- Rule: soft parts adapt to the floor, hard parts decide the height.
- Catch it earlier: as F17, height per part.

### F27. Chin in the collar when the game turns the head
- Seen: Attack and Fidget with the look at 45 degrees to the side and 25 down      Severity: medium
- Cause: collar too high under the jaw, chest leaning forward in the wind-up.
- Fix: collar 22 mm lower under the chin (`drape.py`), head raised by up to 19 degrees for a few frames of the wind-up and 4 degrees in Fidget (`chin_up()`).
- Proof: `claude/chin.py`: 0 mm in all living clips at all four corners of the look.
- Rule: test the look at its four corners in every clip, not only in Standing.
- Catch it earlier: `chin.py` after every change of head, collar or clip.

### F28. Hair sinks into the robe or tears off the skull
- Seen: Attack frames 5 to 9, Sprint, corpse      Severity: medium
- Cause: the hair joints followed the head alone, while the back below them turns by itself.
- Fix: `cloth.py`: `hair_lie()` (roots follow the skull, tail follows the back, in between by share) and `hair_off()` (least movement that brings every corner out of the cloth).
- Proof: `gates/hair_in_cloth.txt`: 0 in Standing and all gaits, at most 3 corners by 4 mm in Attack, Hit and Fidget. Corpse: 34 corners under the back, unseen.
- Rule: long hair between head and back belongs to both. Test corners against the cloth, not joints.
- Catch it earlier: `hairdepth.py` after every change of a clip.

### F29. The hair does not notice that he runs
- Seen: Running and Sprint from the side      Severity: medium (lesson of the first final review)
- Cause: hair joints had no motion of their own.
- Fix: `clipset.py`, `lag()`: the tail is lifted by the speed and follows the body with a delay that grows towards the tip.
- Proof: `stopA2/other_clips_side.jpg`; contacts and hair in cloth stay 0.
- Rule: everything that hangs loose reaches its peak later than the body, the tip last.
- Catch it earlier: the same films.

### F30. He looks past his victim
- Seen: Attack from the victim's eye      Severity: high (lesson of the first final review)
- Cause: the head kept the turn of the source motion: 26 degrees in the wind-up, 10 at the hit.
- Fix: `face_him()`: the turn is reduced to 38 percent.
- Proof: 4 degrees at the hit, 10 at most in the wind-up.
- Rule: at the hit the face is at most 8 degrees off the victim.
- Catch it earlier: angle of the face per frame, next to the angle of the blade.

### F31. The stab stops dead and goes back the way it came
- Seen: Attack from the side, frames 19 to 30, `fixes/through_before.jpg`      Severity: high (lesson of the first final review)
- Cause: the source motion ends at the hit; the recovery ran the same path backwards. The last two native frames show the arm past the hip with the blade behind him.
- Fix: `clipset.py`, `THROUGH` and `PAST`: after the hit the arm swings on past the right hip, drifts, then comes home in front of the body. Hit frame unchanged.
- Proof: `fixes/through_after.jpg`; the blade points backwards on frames 22 to 32 like the sprite; no contact on any frame.
- Rule: a blow has a path after the hit, and it is another path than the wind-up. The native frames after the hit show it.
- Catch it earlier: film of the frames after the hit, not only up to it.

### F32. My follow-through turned the upper arm round by 170 degrees
- Seen: `gates/spin.txt`: 25 to 47 degrees per frame on five frames; in the film the sleeve twisted      Severity: high (own mistake)
- Cause: I gave the forearm a direction further back than the upper arm. An elbow does not bend that way, so the solver turned the whole arm over to make it possible.
- Fix: the upper arm goes back, the forearm stays 17 degrees or more in front of it.
- Proof: `gates/spin.txt`: at most 24 degrees per frame after the hit, swinging back again, sum 24 instead of 170.
- Rule: when arm directions are given by hand, the forearm is always in front of the upper arm. Print the spin of the upper arm along its own axis; more than 30 degrees per frame is a fault, however good the contacts are.
- Catch it earlier: `spin.txt` before looking at contacts.

### F33. He stoops; the sprite stands upright
- Seen: outline of the model over the sprite, side, `fixes/outline_before.jpg`      Severity: high
- Cause: the spine of the rig leans forward. Measured over the hem the chest was 34 mm, the hands about 60 mm and the head 84 mm too far forward. No width table shows this, all widths were right.
- Fix: `clipset.py`, `upright()`: 7.5 degrees back at the waist in all living clips; arms keep their direction, the head gives back 72 percent, the hair goes with the back. It fades out in the blow, in Hit and Death.
- Proof: `stopA2/outline.jpg`: head 31 mm and chest 8 mm off instead of 84 and 34.
- Rule: compare the position of head, chest and hands over the feet, not only the widths. One lean at the waist explains errors that grow with height; do not move the parts one by one.
- Catch it earlier: `claude/outline.py` at the first grey stop, front, three-quarter and side.

### F34. Traps of my own tools (nothing of this is in the model)
- A comment put into the middle of a line with several statements switched off the rest of the line: the sleeve in Death lost its floor and went 175 mm under it. Comments go on a line of their own; after every edit of a shared function run the contacts of ALL clips, not only of the one being worked on.
- `film.py` showed a clip without own tracks in the pose of the clip before. Bones are reset between clips now.
- Weights taken from the nearest point made spikes where two layers lie close together: take them from the same layer only.
- Forces that start at full strength made a jump of 20 mm from frame 0 to 1: every solved chain starts exactly in the pose of frame 0.
- The depth of the contact tool means nothing for open cloth (108 mm in a wrist); whether there is a crossing is right. Decide by crossings.
- Parameters of a clip can be searched in memory (`Attack()` returns the joints, 8 s each, 8 at a time) instead of build, look, guess.

### F35. Lessons of the first final review that needed no change here
- Blade at the hit: -35 degrees on frame 18 and -68 on frame 19; the native frame shows about -69. At -35 the point looks at the victim, so it stays.
- Lean in Hit: the native frames throw him back further than the clip does; it stays.
- Drag of the toes: he shows no feet.
- Lining under cuffs, collar and hem: to be painted 6 to 8 cm deep and matt, never flat black (STOP B).
- Colour is judged in the game beside the original sprite, not in the viewer (STOP B).

### F36. Checked for lessons 14 to 17 of the round
- Openings: `claude/openings.py` draws 24 views into sleeves, neckline and hem (standing, wind-up, hit, follow-through, Hit, Death, corpse) over magenta, front faces only and through the cut maps. Nothing behind an opening is empty; at most 1.6 % of a view are rays that meet only the back of a thread or shred. `stopA2/openings.png` (the magenta inside the fist is the grip of the dagger, a model of its own).
- Speed: `claude/speed.py`: the knife hand peaks at 8.8 m/s (accepted 7 to 10), the tip at 17.5 m/s. After the hit no frame stands still (F39).
- Left and right: knife in his right hand, as in the sprite.
- Marks of the sprite's head at 40 times, `stopA2/head_marks.jpg`:

| Mark on the sprite | On the model |
|---|---|
| Black sockets, high outside, running to a point towards the nose | there, shape |
| Small dark nose hole | there, a little wider than on the sprite |
| Hollow under the cheekbone with a cord of muscle to the jaw | there, shape |
| Ears, level with the lower half of the sockets | there, begin a little higher |
| Grey hair from the crown, a lock from the temple down behind the ear | there, shape |
| Three or four creases and pits on the forehead, stronger over his right eye | in the detailed mesh (bake, STOP B), paint |
| Dark crack from the outer upper corner of the socket back to the ear | in the detailed mesh (bake, STOP B), paint |
| Dark notch in the middle of the chin, ragged dark edge under the jaw | MISSING: detailed mesh and paint, STOP B |
| Neck paler than the head, almost white at the collar | paint, STOP B |
| Mouth is a dark closed slit | DIFFERENT: single bare teeth, as the lead asked at STOP A |
- Rule: the list of marks comes before the modelling of the head; every mark is ticked as shape, detailed mesh or paint.

### F37. A dark pocket in the raised sleeve
- Seen: Attack frames 9 to 18 from the front and from below, `fixes/pocket_before.jpg`      Severity: medium (found with lesson 14)
- Cause: the inside of the cuff was a funnel with weights of its own. The hanging part of a raised cuff is moved up to 156 mm by its own joint; with another share of that joint the lining ended up to 40 mm behind the cuff, and one looked at the back of the cuff into a closed dark hollow. New weights for the funnel did not cure it (nearest point: worse; cloth behind it: half).
- Fix: `mesh.py`, `line_cuffs()`: the inside of the cuff is now the cuff's own back, same corners and same weights, 3 mm in, joined at the lip and closed by a fan that ends inside the forearm. 162 triangles a side instead of 160.
- Proof: `fixes/pocket_after.jpg`; rays that see the back of the cuff at frame 14: 12 instead of 2,664; `gates/openings.txt`.
- Rule: cloth and its lining share corners and weights. A lining with its own rings is right only where nothing bends.
- Catch it earlier: `openings.py` with wind-up and hit, not only the standing figure.

### F38. A hole at the elbow after a clip was changed
- Seen: Attack frame 37, a black triangle on the forearm in the three-quarter film (that film was overwritten, no picture kept)      Severity: high (own mistake)
- Cause: `hidden.py` removes triangles that nobody can see in any clip. After the new follow-through its list was old, and the swing showed a removed place.
- Fix: `hidden.py` and `mesh.py` run again after every change of a clip; the chain does it by itself now.
- Proof: `fixes/elbow_after.jpg`.
- Rule: whatever was reduced with the clips in mind is only valid for those clips.
- Catch it earlier: film of the changed clip at every frame, from four sides.

### F39. He waited in the end position
- Seen: Attack frames 24 to 31 looked like one picture      Severity: medium (lesson 15)
- Cause: my hold after the swing had 8 frames; the number test (nothing below .15 m/s) passed it.
- Fix: `REST` and `THROUGH` in `clipset.py`: he starts to rise at frame 25, the arm drifts while the trunk already turns back.
- Proof: `stopA2/attack_ql.jpg`; `gates/speed.txt`.
- Rule: after the hit hand below .7 m/s and head below .9 m/s together for at most 3 frames.
- Catch it earlier: put frames 20 to 35 side by side; two neighbours that cannot be told apart are a hold.

### F40. The cuff of the raised arm was folded over and drawn black
- Seen: Attack frames 7 to 18 and Fidget around frame 56, hard-edged black patches in the knife sleeve, `fixes/turned_before.jpg`      Severity: high
- Cause: when the arm goes up, the joint of the lower cuff slid back along the forearm by up to .27 m without turning. The lip passed the rest of the cuff, so the lowest part folded over; its normals kept pointing the old way, and the light fell on the wrong side. 34 of 144 triangles, 35 % of the cuff's area.
- Fix: `clips.py`, `TURN`: the joint turns by up to 120 degrees while it slides, about the lowest point of the lip, which stays where it was. Only in Attack and Fidget: the sleeves of Hit and Death already swing, and the same turn on top made them worse (Hit 4 to 26 %). `mesh.py`: the lining has its own group of normals (at the lip it shared one with the cuff, and the two cancelled out).
- Proof: `fixes/turned_after.jpg`, `gates/turned.txt`.
- Not cured completely: folded share of the cuff in Attack 35 to 12 % at most (2 frames above 10 %), in Fidget 33 to 5 %.
- Rule: a joint that only shifts must not shift further than the cloth between it and its neighbour is long. Otherwise turn it too.
- Catch it earlier: `turned.py` compares posed faces with their own turned normals. `cull.py` and `openings.py` cannot see this fault: the folded face looks at the viewer and counts as good.
- Three wrong tracks: F37 blamed the pocket on the weights of the lining alone. And my first check of the normals gave 0 everywhere because it moved the points after the pose had been set up and measured nothing; a check needs one case that is known to be bad. And the search in memory promised 8 % for Hit where the real build gave 26 %, because it had replaced the swing of the sleeve instead of adding to it: always measure the built file.

### F41. The tail of the knife sleeve folded at its root and curled up
- Seen: Attack frames 6 to 23, black torn patch beside the knife sleeve and a tip that stood out level, `fixes/tail_before.jpg`      Severity: medium
- Cause: three faults of the tail's joint `ShredsR`, not its swing alone. (1) It did not follow the lip of the cuff, which slides and turns: at the hit its pivot was 235 mm away from the place where the tail is sewn on. (2) It took its roll from the forearm, not from the lip. (3) The pendulum let it swing sideways, in the plane of the cloth, up to level: no cloth does that, and the root had to fold.
- Fix: `cloth.py`: `lip_pose()` finds where the lip really is on every frame (best rigid fit of the skinned arc), `pin()` puts the joint there in all clips, `sleeves()` takes the roll from the lip, allows 13 degrees sideways and never lifts the tail higher than 53 degrees from hanging. `mesh.py`: the tail wraps 84 degrees of the lip instead of 142, and its weights pass over in the first 16 cm.
- Proof: `fixes/tail_after.jpg`; `gates/turned.txt`: folded share at most 2 % in Attack (was 41 %), 0 % in Fidget (16), 1 % in Death (26); no frame of any clip over 10 %.
- Rule: a hanging piece needs its pivot on the seam it hangs from, on every frame. Measure the gap between pivot and seam before you touch weights or swing.
- Catch it earlier: print that gap (mm) for each loose joint; over 20 mm is a fault.
- Wrong tracks: softer weights over a longer way (15 to 17 %) and a hinge right at the lip (18 %) were both worse than 16 cm (9 %) while the sideways swing was still there. The picture of the cuff alone from four sides (`work/tmp/cuffpic.py`) showed the cause in one look.

### F42. Bare teeth where the sprite has a closed mouth
- Seen: head from the front, `fixes/mummy_before.jpg`      Severity: high
- Cause: at 40 times the sprite shows a light line above a dark one. I built it as two rows of teeth with roots. It is the lit upper lip over a narrow dark slit.
- Fix: `skull.py`: slit 74 mm wide, slightly open, dark inside, thin shrunken lips, dried skin over the jaw; notch in the chin, open to below. The teeth mesh is gone (about 120 triangles, now in the face).
- Proof: `stopA3/head_marks.jpg`.
- Rule: a pattern of two or three pixels is read from every direction before it is modelled. Teeth would show in the side view as well.
- Catch it earlier: name each mark of the head in words for the lead first; that costs one minute.

### F43. The cheek was a ledge, the head a helmet with a visor
- Seen: head from the side, `fixes/mummy_before.jpg`      Severity: high
- Cause: cheekbone, temple and jaw were separate solids joined with a small radius, and the dome above was smooth.
- Fix: `skull.py`: `cheek()` is one slope from the bone into the hollow cheek; `relief()` lays soft folds on it: two crescents in the cheek, a furrow from eye to ear, broken and unequal wrinkles on brow and temple. Sockets black and slanted with rounder corners, nose narrower with a bit of ridge, ear closer to the head.
- Proof: `fixes/mummy_after.jpg`.
- Rule: wrinkles are soft valleys and ridges (Gauss profile, 3 to 6 mm deep, uneven length), drawn in the view in which the sprite shows them. Lines built as solids look like worms, lines placed by depth vanish.
- Catch it earlier: `headview.py`: sprite and head side by side in 45 seconds, without a mesh build.

### F44. The hair in front hung in thick sausages
- Seen: `fixes/strands_before.jpg`      Severity: high
- Cause: closed round tubes of 16 to 20 mm (`CLUMP`).
- Fix: `mesh.py`, `BESIDE`: six flat strips a side, 18 to 40 mm wide, 0.6 mm thick, uneven length, their ends torn by the cut map; behind them the closed body of the hair, so there is no view through.
- Proof: `fixes/strands_after.jpg`.
- Rule: fine hair is flat strips with a cut map in front of a closed body, never tubes.
- Catch it earlier: compare the width of the light and dark bands with the sprite at 40 times.

### F45. The tail of the hair ended in one point on a dark plate, its hairline was too low
- Seen: head from behind, `fixes/strands_before.jpg`      Severity: medium
- Cause: the sheet narrowed too early and had a solid dark underside, pushed out by 4 mm in the detailed mesh; the hairline started 4 cm below the crown, on the sprite almost at the crown.
- Fix: `cuts.py`, `tail_edge()`: a map of its own for the end, seven unequal points; `mesh.py`: 25 % wider at the shoulders, hairline 3 cm higher, underside cut by the same map; the step at the collar smoothed; `high.py`: the push is gone.
- Proof: `fixes/strands_after.jpg`, back view.
- Rule: front and back of torn hair share one cut map.
- Catch it earlier: look at the detailed mesh from behind before the bake.

### F46. The head stood 20 mm too far forward
- Seen: side outline, `fixes/outline3_before.jpg`      Severity: medium
- Cause: the skull was fitted to the neck joint of the former model.
- Fix: `skull.py`, `BK`: skull, sockets, ears and brow 20 mm back in the mesh, neck bent to meet it. The joint is untouched, so all clips keep working.
- Proof: `fixes/outline3_after.jpg`; head widths against the sprite within 10 % from 1,551 to 1,692 mm in front and three-quarter.
- Rule: place the head by the outline, not by the joint.
- Catch it earlier: `outline.py` right after the first head.

### F47. A thick rolled collar, like a bathrobe
- Seen: `fixes/collar_before.jpg`      Severity: medium
- Cause: my roll along the neckline was 15 mm high; the collar sat 35 mm above the sprite's and stood up to 25 mm off the neck, so one looked past the neck into the robe.
- Fix: `drape.py`, `neckline()`: collar 34 mm lower, V wider and up to 55 mm deeper at its flanks, one flat edge 4.5 mm thick that lies on neck and chest; the right side of the robe laps over the left. `skull.py`, `CHEST`: collar bones, breastbone and five ribs under the skin of the V.
- Proof: `fixes/collar_after.jpg`; `gates/openings.txt`.
- Own mistake on the way: the edge first followed every rib and crumpled into beads in the detailed mesh. The pull towards the skin is now smoothed along the edge over 22 mm.
- Rule: an edge of cloth ends on something. Measure its distance to the skin all round; over 8 mm needs a reason.
- Catch it earlier: view from above and from behind over the shoulder.

### F48. After the hit eight frames looked like one picture
- Seen: Attack frames 24 to 31, `fixes/afterhit_before.jpg`      Severity: medium
- Cause: the trunk rose, but the knife arm drifted back at the same rate, so the hand stood still in the picture (14 to 30 mm a frame).
- Fix: `clipset.py`, `PAST` and `REST`: the arm settles at frame 24 and comes forward from 25 on, the free arm starts home at 25 too. Length 1.50 s and hit at .600 s unchanged.
- Proof: `fixes/afterhit_after.jpg`; `gates/speed.txt`.
- Rule: check hands and head in the picture, not the joint angles: two motions can cancel each other.
- Catch it earlier: frames 20 to 35 in one row.

### F49. Outline: free sleeve too far out, knife sleeve too far in, hem too wide on the floor
- Seen: `fixes/outline3_before.jpg`      Severity: medium
- Cause: the whole pair of arms sat 34 mm too far to his left; the hem spread 50 mm too far at floor level.
- Fix: `clipset.py`, `ARMS`: free arm turned in by 6.5 degrees and forward by 7, knife arm out by 3.8, faded out in the hits; `drape.py`, `HEM_IN`: hem drawn in below 9 cm; `mesh.py`, `SLANT`: the knife sleeve's tail leans back as on the sprite.
- Proof: `fixes/outline3_after.jpg`, `review/claude/limbs.txt`: sleeves within 7 % in front.
- Not cured: three-quarter view between 780 and 880 mm is 19 to 29 % narrower. The sprite has rags hanging from the elbow there. They would need a loose joint of their own; the skeleton has none, and tied to the forearm they would stick out in the attack.
- Rule: when one side is too wide and the other too narrow, move the pair, do not scale it.

### F50. The free cuff cut into the robe after the arm was turned in (own mistake)
- Seen: `gates/contacts_all.txt`, Standing frame 69: 45 mm, Attack 27, Fidget 28, Hit 20      Severity: medium
- Cause: 8 degrees inwards alone brought the cuff into the flank of the skirt.
- Fix: `ARMS`: less in, 7 degrees forward; the sleeve tail swings aside on the way home; `tail_floor()` in `cloth.py` lays a tail on the floor instead of through it (Death: 110 mm below the floor).
- Proof: `gates/contacts_all.txt`.
- Rule: every change of the pose runs the contact test on all clips, idle included: the worst frame of Standing was number 69.

### F51. The test itself was wrong: hair "95 mm inside the cloth" (own mistake)
- Seen: `gates/hair_in_cloth.txt` after the collar changed; the tool that lays the hair on the robe moved it by up to 386 mm because of it      Severity: high
- Cause: "inside" was read from the side of the nearest triangle. Next to an open rim (neckline, wrist) every point has such a side, even far outside.
- Fix: `cloth.py` `hair_off()` and `hairdepth.py`: a point is inside only if the way to the cloth runs along its normal (cosine above .6). Largest move of the hair in Attack 48 mm now.
- Proof: `gates/hair_in_cloth.txt`: 0 in every clip but the corpse (13 mm, under the lying head).
- Rule: the sign of a distance means nothing at the edge of open cloth. A depth larger than the body part is thick is always a false reading ("blood 108 mm inside the wrist", `contacts.py`, is the same).
- Catch it earlier: read the size of a finding before you repair it.

### F52. Half the triangles of the face went into the chest (own mistake)
- Seen: `skin.py` report: skull 757, then 516 triangles      Severity: medium
- Cause: the cut line of the chest skin was frayed: 2,600 border edges. The reduction keeps borders, so they ate the budget.
- Fix: `skin.py`: the cut is smoothed along the mesh before the reduction, the shoulders under the robe are left out, the chest gets a small weight.
- Proof: skull 682 triangles in the final mesh with 1,650 for all skin.
- Rule: count border edges before a reduction with fixed borders.

### F53. A dark hole at the tip of the V in the corpse
- Seen: Dead from the head end, `fixes/corpse_v_before.jpg`      Severity: medium
- Cause: the chest skin ended just under the V of the standing pose. On his back the robe lifts off the chest and one looked past the end of the skin.
- Fix: `skin.py`: the skin runs 45 mm further down behind the cloth.
- Proof: none. The picture named here was never made, and lead F still saw the hole. Really closed by F61.
- Rule: skin under an opening goes on as far as the cloth can lift, not as far as one sees in the first pose.
- Catch it earlier: look into every opening in the last frame of Death, from the head end.

### F54. Black slits in the hair of the detailed mesh
- Seen: `fixes/slits_before.jpg`      Severity: medium (would go into the normal map)
- Cause: dark strands were pressed 2.4 mm into sheets that are 0.6 and 2.0 mm thick, so the back came through the front.
- Fix: `high.py`: strands rise as before, but sink at most 0.2 mm (strips) and 0.9 mm (closed body).
- Proof: the picture named here was never made; see the back view of the detailed mesh in `stopA4/head.jpg`.
- Rule: relief on a thin sheet goes outwards; inwards it is limited by half the thickness.

### F55. The profile stood upright: mouth and chin did not come forward
- Seen: `fixes/jaw_before.jpg`, `stopA4/profile.jpg`      Severity: high
- Cause: the skull was modelled as a clean skull and measured only at heights and widths; no line at the brow. Lips 12.5 and chin 7.0 mm before the brow, sprite 13.9 and 21.8; half width of the face at mouth and chin 72 and 67 mm, sprite about 62 and 50.
- Fix: `skull.py`: brow and nose bridge set back, one round tooth region in front, chin forward, thin jaw edge that rises to the ear, one skin from temple to jaw that narrows downwards.
- Proof: `fixes/jaw_after.jpg`, `stopA4/profile.jpg`: upper lip 15.8, lower lip 16.2, chin 21.3 mm (a first version had the lips at 21.8, a snout; lead F sent it back); half width at mouth and above the chin 62.6 and 47.
- Rule: a face is compared in profile against a vertical line first, then in width at five heights; every number of the profile stays within one native pixel (7 mm) of the sprite, also the ones that improved.
- Catch it earlier: `claude/headview.py <png> 1.8 x` prints both for sprite and model in a minute.

### F56. Splinters at the temples of the game mesh
- Seen: `fixes/temple_before.jpg`      Severity: high
- Cause: fine wrinkles (3 mm wide) were in the shape that was reduced to triangles of 15 mm.
- Fix: two reliefs in `skull.py`: SOFT (wide, low) for the game mesh, SKIN_ (sharp) for the bake; one oblique crease from the socket to the ear in both.
- Proof: `fixes/temple_after.jpg`.
- Rule: no relief narrower than two triangle edges in the mesh that is reduced.
- Catch it earlier: look at the game mesh, not at the dense one.

### F57. Hollow cheek as three short dents
- Seen: `fixes/temple_before.jpg`      Severity: medium
- Cause: dents placed by eye.
- Fix: two bent folds from the cheekbone to the corner of the jaw with the hollow between them, taken from the marks on the three-quarter sprite.
- Proof: `fixes/temple_after.jpg`.
- Rule: draw a fold as a curve measured on the sprite.
- Catch it earlier: outline of the model laid over the sprite (`headview.py`, third row).

### F58. Ear small, low and hidden from the front
- Seen: `fixes/ear_before.jpg`      Severity: medium
- Cause: size taken from an anatomy scheme.
- Fix: 19 % larger, turned out 25 degrees, upper edge at the upper third of the socket, lower edge at the nose hole.
- Proof: `fixes/ear_after.jpg`.
- Rule: measure ears on the sprite.
- Catch it earlier: half width at z 1620 with ear: 104 mm, sprite about 105.

### F59. Hair hung as a curtain over the neck
- Seen: `fixes/nape_hair_before.jpg`      Severity: high
- Cause: strips and closing sheets reached 30 mm in front of the neck joint.
- Fix: `mesh.py`: NAPE, narrower rows, four strips behind the ear; an underlayer from the ear down, so that a hole in the hair map shows hair and not black.
- Proof: `fixes/nape_hair_after.jpg`.
- Rule: judge hair from the side first.
- Catch it earlier: side view beside the sprite.

### F60. Mouth like a knife cut
- Seen: `fixes/jaw_before.jpg`      Severity: low
- Cause: straight slit 80 mm wide.
- Fix: 68 mm, corners 3.8 mm lower, soft notch in the upper lip, V-shaped notch in the chin.
- Proof: `fixes/jaw_after.jpg`.

### F61. Jagged lobes at the V, dark hole behind it in the corpse
- Seen: `fixes/vedge_before.jpg`, `fixes/corpse_v_before.jpg`      Severity: high
- Cause: the old rolled collar was reduced to a few triangles; nothing lay behind its edge, and cloth and chest moved with different bones.
- Fix: `drape.py`: the cloth is cut along two straight lines that cross in a V, laid 4.8 mm over the skin, gets a 4 mm edge, an inner side of 50 mm and the weights of the skin below; loose threads along the edge (`mesh.py`, vee).
- Proof: `fixes/vedge_after.jpg`, `fixes/corpse_v_after.jpg`.
- Rule: cloth that lies on skin shares its weights; every opening gets an inner side.
- Catch it earlier: look into the V in the last frame of Death.

### F62. The skin under the collar was crumpled (own mistake)
- Seen: skin.py: throat 755 triangles that no reduction could remove, skull 673      Severity: high
- Cause: Astra's neck closes on itself under the robe. When I asked for skin 4 cm under the collar I got its underside as a second sheet, and a filter against it cut holes.
- Fix: `skull.py`: shoulders of their own that bury the underside.
- Proof: throat 422, skull 906 of 1,700; far levels reach their numbers again.
- Rule: a part that does not get smaller in the reduction is broken, not detailed.
- Catch it earlier: read the triangle numbers per part after every `skin.py`.

### F63. The neckline was only half a ring (own mistake)
- Seen: black gap round the neck, threads across the V      Severity: high
- Cause: the ring was found by the height of the cut. After the cloth had been laid on the skin that height was wrong; the code took the front part twice. At his right side the cloth did not even reach the cut, a bridge to the old inner side stayed.
- Fix: `drape.py` rim(): the longest open border, with a test that it runs once round the neck; the cloth is lifted above the cut first; the cut keeps to 108 mm round the neck.
- Proof: 71 points, 4 to 9 mm above the skin everywhere.
- Rule: find a border by topology, never by position, and stop when it does not close.
- Catch it earlier: the test in rim().

### F64. Pictures of an old mesh judged as the new one (own mistake)
- Seen: -      Severity: medium
- Cause: `skin.py | head -2` and `drape.py | head -1` killed the scripts after the first level; the next steps ran on old files.
- Fix: `work/tmp/quick.sh` writes logs and stops at the first failed step.
- Proof: -.
- Rule: never pipe a building script into head.
- Catch it earlier: time stamps of all npz files before a picture is opened.

### F65. Sleeves smooth from behind
- Seen: `fixes/sleeves_before.jpg`      Severity: medium
- Cause: folds only in front and at the elbow.
- Fix: `drape.py`: three hanging folds per sleeve at the back, two crescents behind the elbow, elbow drops 40 mm.
- Proof: `fixes/sleeves_after.jpg`.
- Rule: check cloth from the back as well.

### F66. Pointed belly folds
- Seen: `fixes/belly_before.jpg`      Severity: medium
- Cause: every V fold was made of two arms that met in the middle: twice the height there.
- Fix: one curve from shoulder to shoulder per fold, low in the middle; the same in the detailed mesh (`high.py`).
- Proof: `fixes/belly_after.jpg`.
- Rule: never let two folds end on each other.
- Catch it earlier: side view.

### F67. Cloth folded over itself beside the V (own mistake)
- Seen: small black holes in the chest      Severity: medium
- Cause: lifting and pushing the cloth onto the skin turned faces over.
- Fix: relaxed within 75 mm of the edge after every push.
- Proof: `fixes/vedge_after.jpg`.
- Rule: count turned-over faces against a smoothed copy after each deformation.
- Catch it earlier: same script.

### F68. Black pieces in the left sleeve of the corpse
- Seen: `fixes/corpse_v_before.jpg`      Severity: medium
- Cause: the cone that closes the sleeve turns over when the sleeve lies flat, and faces are one-sided.
- Fix: `mesh.py`: both sides of the cone.
- Proof: `stopA4/corpse.jpg`.
- Rule: a closing surface in moving cloth needs both sides.
- Catch it earlier: look into both sleeves in Dead.

### F69. Hair jittered while walking and running (own mistake)
- Seen: `robe_wobble`: locks jump up to 25 mm between two frames in Walking, 1.1 in A3; no picture showed it      Severity: high
- Cause: the new inner side of the collar has the label of the robe, so the step that keeps hair off the robe (`cloth.hair_off`) pushed the hair away from a face that looks at the neck, in turn to one side and the other.
- Fix: `drape.is_band()` names those faces; hair is kept off the outside only (`cloth.py`, `mesh.py`, `hairdepth.py`).
- Proof: `review/claude/gates/robe_wobble.txt`.
- Rule: a new inner surface is named to every step that measures against the cloth.
- Catch it earlier: compare the gate files of two states line by line.

### F70. The cloth beside the V bunched and closed it (own mistake)
- Seen: two black pieces at the V, dense cloth already folded      Severity: high
- Cause: the edge was pulled to the nearest point of the skin; neighbouring points went to different places.
- Fix: `drape.py` hug(): the cloth moves along one smooth field only (forward at the chest, up on the shoulders), its outline stays.
- Proof: `fixes/vedge_after.jpg`.
- Rule: lay cloth on a body along one direction field, not to nearest points.
- Catch it earlier: rays on the dense cloth before the reduction (`back faces seen`).

### F71. A bar and black teeth across the tip of the V, game mesh only (own mistake)
- Seen: chest view of the game mesh, dense cloth clean      Severity: high
- Cause: the inner side of the collar took its direction from the 30 nearest cloth points; on the coarse mesh some lay across the V and single points turned round. After that its flat triangles still stood 0.5 to 1.5 mm in front of the cloth.
- Fix: one sign for the whole ring, taken from the triangles at the edge; every triangle of the inner side is sampled and pushed behind the cloth that is really there.
- Proof: `fixes/vedge_after.jpg`.
- Rule: test a thin inner layer against the reduced cloth, not the dense one.

### F72. Seam between robe and sleeve stood up like a zip
- Seen: teeth over both shoulders in the dense cloth      Severity: medium
- Cause: robe and sleeve get different folds, the common row of corners got both.
- Fix: relaxed within 30 mm of the seam.
- Proof: `fixes/sleeves_after.jpg`.

### F73. Black triangle between ear and temple
- Seen: three-quarter and side view      Severity: high
- Cause: the reduction left triangles folded over, they look into the head.
- Fix: `skin.py` unturn(): a corner moves or is merged until the turned area is gone; also used for the cloth.
- Proof: `fixes/ear_after.jpg`.
- Rule: after each reduction count triangles that look against the dense normals.

### F74. Black gap in the hair beside the ear
- Seen: side view      Severity: medium
- Cause: the outer lock reached past the side line of the hair, where the shape runs back on itself.
- Fix: the lock is moved in as a whole (`mesh.py`).
- Proof: `fixes/ear_after.jpg`.

### F75. Sleeve of the corpse through its lining
- Seen: dark patch in the left sleeve; came and went with each reduction      Severity: medium
- Cause: the closing cone reached deep into the sleeve, which lies flat there.
- Fix: cone flat at the seam of cuff and sleeve, and the sleeve corners within 30 mm of the seam get the cuff's weights: they followed the upper arm and folded into the cuff.
- Proof: `stopA4/corpse.jpg`.
- Rule: close a hollow where it is still open in every pose.
- Catch it earlier: `work/tmp/cone.py`.

### F76. Black strip under the hem of the corpse
- Seen: corpse from the feet      Severity: medium
- Cause: the ring between inner shell and robe kept to the troughs of the hem, and single triangles of it turned over when the robe lay flat.
- Fix: its outer edge has the hem's own corners, and it has a back.
- Proof: `stopA4/corpse.jpg`.
- Catch it earlier: render the same crop as the ray test.

### F77. Pictures showed a pose the game never shows (own mistake, since STOP A2)
- Seen: black strip under the corpse although the ray test found it covered      Severity: high
- Cause: `shots.py` did not reset the bones between clips; a bone without a track kept the pose of the clip or import before (hem of the corpse 26 mm off). `film.py` was right.
- Fix: reset to the rest pose before each clip; Blender and the glTF rule then agree to 0.00 mm in Dead, Standing, Walking and Attack. The A3 pictures on the boards of STOP A4 were made again.
- Proof: `stopA4/corpse.jpg`.
- Rule: a picture script is compared once with the ray pose, corner by corner.
- Catch it earlier: `work/tmp/bcmp2.py`.

### F78. The corpse floated
- Seen: `fixes/floating_before.jpg`; trunk 45, pelvis 84, robe 60, skull 24 mm over the floor since STOP A2. The shadow gap was in every picture of the corpse, nobody named it      Severity: high
- Cause: `clipset.py` corpse() put the lowest of all points on the floor, and that was a sleeve tail; in Death the back landed at frame 22 and rose again by 37 mm.
- Fix: `cloth.py` settle(): upper back, pelvis, skull and five pieces of the robe are laid down by their own joints, each at its own time; arms turn about the shoulder until the hand rests, fist rolled and bent by 10 degrees so that hand and dagger both lie; cuffs, tails and hair sink or are pushed up one by one.
- Proof: `fixes/floating_after.jpg`, `stopA4/fall.jpg`, `review/claude/gates/floor.txt`.
- Rule: a body is set on the floor by its heavy parts, soft parts give way.
- Catch it earlier: `claude/floor.py`: lowest point of every part on every frame from the landing on.

### F79. Pinched elbow and a step in front of the cuff of the corpse (own mistake)
- Seen: `work/tmp/seamview.png`, last row: a slit at the elbow      Severity: medium
- Cause: to calm the seam the change of the weights from cuff to upper arm was spread over 20 cm; the measure (folded area) fell, but the sleeve shrank to a neck at the elbow.
- Fix: 12 cm (`drape.py`, SEAM), and the change round the armhole over 11 cm instead of 7.5 (ARM); folded sleeve area over ten poses 71,500 to 61,200 mm2.
- Proof: `stopA4/corpse.jpg`, first and third picture.
- Rule: a variant is chosen from a picture of all candidates side by side, not from the lowest number.
- Catch it earlier: `work/tmp/seamview.py`, `work/tmp/armview.py`.

### F80. Sleeve tail inside the skirt while the robe sinks (own mistake)
- Seen: `contacts_all`: LTails/Skirt 64 mm at frame 22 of Death, 36 in A3      Severity: medium
- Cause: the arm was laid down beside the robe while the skirt still stood as a tube.
- Fix: `cloth.py` tail_aside(): the tail turns outwards about the lip until no corner is inside, and stays there.
- Proof: `stopA4/fall.jpg`; 0.0 mm.
- Rule: compare the contact gate after every change of a clip, also of parts that were not touched.
- Catch it earlier: `contacts.py Death Dead`.

### F81. Sleeve tails of the corpse stood on edge
- Seen: ends 47 and 70 mm over the floor since STOP A2, although the gate printed 6 and 7 mm: one corner touched      Severity: medium
- Cause: the gate knew only the lowest point.
- Fix: `cloth.py` tail_lay(): rolled on to the flat side and sloped from the lip to the floor, ends now 17 and 18 mm.
- Proof: `stopA4/corpse.jpg`, `review/claude/gates/floor.txt`.
- Rule: thin parts need a second number: middle height of their free end.
- Catch it earlier: end of tail in `claude/floor.py`.

### F82. Rope ends in the air after the robe sank, then tufts in the robe (own mistake)
- Seen: free halves 53 and 72 mm over the robe; after the first repair the tufts were 15 mm inside it      Severity: low
- Cause: the rope hung on the old height of the robe; the repair measured the cords without their tufts.
- Fix: `cloth.py` settle(): each end is turned down until cord or tuft rests on the robe.
- Proof: `stopA4/corpse.jpg`; cord gate 0.0 mm in Dead, 1.2 mm at frame 31 of Death.

### F83. Outlines of arms, sleeves and hair printed on robe and forearms (own mistake, before painting)
- Seen: dark shapes of the part in front on the part behind      Severity: medium
- Cause: occlusion was baked with the whole figure in the bind pose.
- Fix: `paint.py` ao: occlusion per garment only.
- Proof: `stopB/close_ups.jpg`, robe behind the arms.

### F84. Blue ground of the pictures in hair, tufts and slits
- Seen: blue specks at the sides of the hair and at the hem      Severity: medium
- Cause: thin strips take the ground of the painted picture at their edges.
- Fix: `paint.py` project: texels with the hue of the ground get no weight; hair saturation 0.4.
- Proof: `stopB/close_ups.jpg`.

### F85. Skin of the face looked like fur
- Seen: short parallel strokes over brow, lip and chin      Severity: medium
- Cause: the painter drew dry skin as fibres.
- Fix: brief for set `face` says parchment, cracks, no strokes; the four pictures painted once more.
- Proof: `references_repaint/face_front.png`, `stopB/close_ups.jpg`.
- Catch it earlier: open the first picture of a skin set at full size before the others are painted.

### F86. The light of the painted render stayed in the colour
- Seen: one side of head and robe darker in every light      Severity: medium
- Fix: `paint.py` project divides the known light of the render out again.

### F87. Far too bright and crumpled in the game
- Seen: beside the original sprite skull 2.0, robes 1.3 to 1.5, hair 1.35 times too bright; the white robe like foil      Severity: high
- Cause: targets were the sprite's own colours, which the game's light raises; fold relief 2.2.
- Fix: `tune.json`: darker targets, wool relief 0.7, baked folds 0.6, contrast 0.8, white ramp gamma 0.75.
- Proof: `stopB/game_board.jpg`, `claude/gamelum.py day`: robes 1.00 to 1.25, hair 1.08, skull 1.4 to 1.5.

### F88. Holes in the hem did not read
- Seen: lining almost as light as the robe; the sprite shows dark holes      Severity: medium
- Fix: lining at less than half the brightness of the wool, matt, not black.
- Proof: `stopB/game_board.jpg`, behind.

## Final review, 27 December: F89 to F98 (`review/final/merged_1.md`)

- **F89 hem without a plate (must 1).** The lining ran down to the floor and closed the hem with a smooth edge. Its shell now ends at 165 mm and a funnel joins the robe above the deep cuts (`FOOT` in `mesh.py`); same triangles and UV places (`final1_mesh.py`). Air between the points, also in Death and Dead.
- **F90 attack (must 2).** Whole body leans back (`LOAD`), hips go forward, the lower robe streams back and up along a drawn curve (`cloth.fly`, `STREAM`), free arm forward in the draw and level to his side at the blow (`FREE_U`, `FREE_F`, `open_hand`). Tip at the hit within 1 cm of before, .60 s.
- **F91 hit (must 3).** Peak on frame 4 instead of 6. Free hand before the face, then up; dagger arm low; the robe swings up to the front and shows its dark torn inside (`SWING`).
- **F92 idle (must 4).** Dagger out beside the body at belt height, point down; head tilt kept.
- **F93 claws (must 5).** Five new three-sided hooked points, 36 mm, on the free hand, black, finger ends run into black; nails of the dagger hand painted dark. First try had blunt tips (faces turned in).
- **F94 sleeves (must 6).** Paint only: lining runs into black towards the arm on all tiers (region mask lowered there, so the white robe does not lift it), shadow on the wrist. The openings are as wide as before.
- **F95 death (7).** Both arms and the hem fly up for a moment; fringe no longer dips under the floor when the cuff lands; the corpse's hem keeps more depth.
- **F96 hair and nape (8).** Nape evened, tail lit like the rest. A short dark edge at the hair line stays in the fall.
- **F97 far levels.** `mesh.py 1 2 3`: body and robe reduced (`FAR`, `DEAR`), sleeve ends put on the cuff's edge (`cuff_seam`), collar closed by a cone (`collar`), slivers of the throat merged (`melt`), hair pushed out of the coarse robe (`hair_out`). One atlas per level, 1024 / 512 / 256, baked from the near model (`uv_far.py`, `far.py`).
- **F98 shadows.** Two smallest reduced. `claude/export.py` hid `scripts/export.py`, so `mesh.py 4` to `7` had stopped without notice; now loaded by path.

### F99 Sleeve lining is cloth again, not a black hole (colour only, 27 Dec)
- Fault: F94 had painted the lining pure black. By day, worst on the white robe, the openings read as two holes.
- Now (`sleeve_lining` in `claude/compose.py`): all lining texels are dark, and the region mask carries the brightness, so every look keeps its own hue. It falls smoothly from the edge of the cuff to the forearm, with the wool grain in it. The shadow on wrist and forearm goes down to 42 % instead of 12 %. Hem lining untouched.
- Measured in the texture, against the middle of the robe: edge (under 2 cm) brown 42 %, white 52 %, red 42 %; at 5 to 9 cm 23, 32, 23 %; round the forearm 5, 13, 5 %. In the game by day, one spot in the opening: white 44 % (was 9 %), brown 34 % (was 3 %).
- Not met: brown and red are at 5 % round the forearm instead of 10 to 15 % (about 4 grey steps of 255), and white is above 45 % at the edge in the texture. One mask serves three ramps, and the white one starts higher. Left after one try.
- Proof: `claude/same_as.py` compares all 829 accessors (levels, shadows, skins, clips) byte for byte with the accepted file: PASS. Only base colour and mask of the body and of LOD1 to LOD3 differ.
- Seen, not new, needs shape: with the knife arm raised a small sliver of the outer sleeve pokes through the lining (bright on the white robe); LOD1 has a dark mark on the crown from behind.
- Board: `review/claude/stopE/lining_board.jpg`. State before: `work/before_final2/`.

## Kept
- Both hands and the dagger: shape and the fist round the grip are Astra's; hands, wrists and blade only resized (F14).
- All joints and the bind pose; the ratio of the body; all clip lengths and the hit moment (.60 s).
- The corpse pose, but for the left hand (F17), the neck (F18) and the sleeves (F26).
