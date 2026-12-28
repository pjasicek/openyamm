# mm8_m632 (MM8 dark dwarf): what the Claude round fixed

Up to STOP A: animation and mesh in clay. UVs and paint follow after the lead's word. Pictures are pairs `review/claude/fixes/<name>_before.jpg` / `_after.jpg`,
made by `scripts/claude/ba.py`: Astra's frozen model (`work/before_claude/`) and the present export, same clip, frame, camera and light.
Numbers "before" come from Astra's GLB with the same scripts (`gates/before_sway.log`, `gates/widths_before.log`).

## Animation

### F1. He aims like a statue: for a third of a second not one point moves
- Seen: Attack .75 to 1.05 s, side. `F01_aim_statue_before.jpg`      Severity: high
- Cause: the held aim was one pose keyed twice; no layer of breath or settling (`pose.py`, `aim` = 1 between the keys).
- Fix: `scripts/shot.py` gives the hold its own curves: he sinks behind the stock, breathes out, the head goes to the wood, the trigger finger tightens just before 1.05 s.
- Proof: largest travel in the hold: crossbow 0.0 -> 47 mm, head 0.0 -> 50 mm, pelvis 0.0 -> 17 mm; muzzle stays within 1 degree of the target. `F01_aim_statue_after.jpg`
- Rule: in a held aim every joint of the trunk travels at least 10 mm and the muzzle turns at most 1 degree.
- Catch it earlier: STOP A, print the travel of hips, head and weapon between first and last key of every hold.

### F2. Hips and legs take no part in the shot
- Seen: Attack, side. `F02_weight_before.jpg`      Severity: high
- Cause: one step at the raise, after it only arms and trunk were keyed; nothing carried the recoil down to the feet.
- Fix: `shot.py`: dip and small turn away first (0 to .2 s), rear foot steps back with the raise, he leans into the bow in the hold, the shot rocks hips and trunk back and down into the knees, the rear foot steps in again in the recovery. Skirt panels follow through `sway.py` (`hem`).
- Proof: pelvis sideways 8 -> 39 mm, up and down 33 -> 51 mm; rear foot lifted 45 -> 126 mm in its step; after the shot the hips go 63 mm back and 43 mm down, the chest leans back 15 degrees. `F02_weight_after.jpg`
- Rule: a shot moves the pelvis in all three axes, at least 3 % of the height each, and after the release the hips go back and down before they come forward.
- Catch it earlier: STOP A, pelvis path of the attack as numbers per axis.

### F3. The recoil lifts the bow in two frames, then it sinks evenly like a barrier
- Seen: Attack 1.05 to 1.5 s. `F03_recoil_before.jpg`      Severity: high
- Cause: linear easing between few keys, the bow moved about the wrist alone.
- Fix: recoil with a fast rise and a slower crest, carried by shoulder, chest and head; the bow drops with its own weight, the right hand turns it into the carry. Three library shots were put on his body first (`review/claude/films/donors.mp4`); the clip takes the raise of one and the recoil of another, and is keyed by hand because none had both.
- Proof: muzzle 0 / 16 / 32 / 43 / 48 / 40 / 17 / -8 degrees at 1.05 / 1.083 / 1.117 / 1.15 / 1.20 / 1.30 / 1.40 / 1.50 s (before 0 / 16 / 28 / 37 / 44 / 28 / 5 / -19). `F03_recoil_after.jpg`
- Rule: after the crest the muzzle's speed must grow (fall) before it slows; an even speed over more than 0.1 s is a barrier.
- Catch it earlier: STOP A, muzzle angle per frame as a curve.

### F4. The left hand opens stiffly in the air
- Seen: Attack 1.08 to 1.4 s. `F04_left_hand_before.jpg`      Severity: high
- Cause: all fingers on one opening value, wrist frozen, palm staying where the stock had been.
- Fix: `FIST` curve in `shot.py`, fingers one after the other; the hand is thrown up by the leaving stock, turns, drops past the beard and closes to the fist of the sprite. Before the shot it reaches under the stock open and closes round it.
- Proof: grip gate left: 0 mm while he holds, 5.0 / 9.4 / 6.0 mm on the three frames of letting go. `F04_left_hand_after.jpg`
- Rule: a hand that lets go moves the wrist within two frames, and no two fingers share one angle.
- Catch it earlier: STOP A, close-up strip of the free hand at one fifth speed.

### F5. The beard hangs like a plate during the aim
- Seen: Attack from the front. `F05_beard_aim_before.jpg`      Severity: medium
- Cause: probably beard turns keyed with the head; it moved 0 mm in the hold.
- Fix: `scripts/sway.py`: beard, two side strands and braid are chains of points on springs, solved at 240 steps a second, kept off breast, arms and stock. The stock pushes the beard aside, the recoil throws it, it settles in the standing pose.
- Proof: stock to cheek 23.9 to 27.6 mm at look 0; beard tip travels 51 mm in the hold (0 before). `F05_beard_aim_after.jpg`
- Rule: hair that touches a weapon needs the weapon as a collision body in its solve.
- Catch it earlier: STOP A, front view of the hold and the recoil at one fifth speed.

### F6. Beard and braid ignore gravity in Hit, Death and on the corpse
- Seen: Hit .10 to .27 s; Death; corpse. `F14_hit_beard_before.jpg`, `F15_death_hair_before.jpg`, `F16_corpse_before.jpg`      Severity: high
- Cause: Astra's beard turned with the head (links 64 and 50 degrees from the vertical in Hit, 112 and 89 at Death .60 s). My first spring version still let it float to 72 degrees at Death .35 s, and the braid crept sideways under the finished corpse (tip from -223 to +297 mm) because "behind the back" and "above the floor" contradicted each other.
- Fix: `sway.py`: `hang()` bends every link back to a largest angle from straight down unless the breast carries it; `ground()` lays the braid along the floor towards his feet; the rule "behind the back" ends once he lies; the side strands may sink beside the neck.
- Proof: Hit beard links at most 48 and 27 degrees while the chest leans 23; Death .35 s 40 / 29 / 35 degrees; from .95 s on neither beard nor braid moves; braid tip constant to 1 mm. `F14_`, `F15_`, `F16_..._after.jpg`, numbers `gates/gravity.log`
- Rule: no hanging link beyond 50 degrees from straight down while nothing lies under it; on the corpse 0 mm of travel after the last bounce.
- Catch it earlier: any stop, `scripts/claude/gravity.py`.

### F7. The arm cuts through the shoulder plate
- Seen: Attack 1.05 to 1.2 s and the runs, close up. `F13_plate_arm_before.jpg`, `_after.jpg`      Severity: medium
- Cause: rigid plate over an arm that rises to eye height; in my rebuild the wider plate made it worse.
- Fix: the rim of the lowest course is bound 25 % to the upper arm, the middle one 10 % (`gear.py`, `give`); in the recoil the plate tips 16 degrees back (`pose.py`).
- Proof: looked at in Attack .3 to 1.35 s, Running at four phases, both sides, from four directions; what is left is a contact line where the arm leaves under the rim.
- Rule: a stiff plate over a joint gets 10 to 30 % of the limb at its rim, and is judged with the arm at its highest.
- Catch it earlier: STOP A, plate and armpit close up at the highest arm of every clip.

### F8. Right wrist and stock in the carry
- Seen: Standing. `F18_wrist_before.jpg`      Severity: medium
- Cause: short forearm, the hand turned into the stock's direction by the wrist alone.
- Fix: forearm hinge and carry angles in `pose.py`; the stock lies along the palm, back of the hand outside as on the sprite.
- Proof: wrist bend 48 to 53 degrees Standing, 22 to 47 walking, 5 to 40 running; grip right 0.33 mm. `F18_wrist_after.jpg`
- Rule: wrist below 55 degrees in every carried pose.
- Catch it earlier: STOP A, wrist bend per clip.

### F9. Gaits: trunk swings sideways
- Seen: Walk and run from the front. `F19_gait_front_before.jpg`      Severity: low
- Cause: hip and chest sway added without counter roll.
- Fix: counter roll in `pose.py`.
- Proof: side sway walk 3.6 -> 2.5 %, run 4.1 -> 3.3 %; pelvis 2.3 -> 1.3 and 1.9 -> 1.4 %; gait gate passed, strides unchanged. `F19_gait_front_after.jpg`
- Rule: limits of the gait gate, aim for two thirds of them.
- Catch it earlier: STOP A, `gait_gate.py`.

## Shape

### F10. Beard, moustache and hair are folded paper; sideburns like boards; gap beside the neck
- Seen: head from 1 m; nape with the head turned. `F06_hair_beard_before.jpg`, `F17_nape_before.jpg`      Severity: high
- Cause: a handful of flat strips per piece; hair that ended in the air behind the jaw.
- Fix: rebuilt in `scripts/claude/gear.py`: one closed beard of overlapping locks with uneven ends, moustache of two rolled strands, temple hair growing into the beard, two thin side strands, hair cap under the helmet, braid as one closed skin over three strands, collar reaching inside the neck. Ears are modelled.
- Proof: `F06_hair_beard_after.jpg`, `F17_nape_after.jpg`; no background visible between hair, neck and collar at look 0 and all four look corners (`stopA_head_looks.png`).
- Rule: hair is a closed body that reaches 10 mm under its neighbour, checked with the head at every look corner.
- Catch it earlier: STOP A, `scripts/claude/headturn.py`.

### F11. Brows are blocks, the eyes sit in grooves
- Seen: `F07_brows_lids_before.jpg`      Severity: high
- Cause: lids as two ring grooves round a flat eye, brows as boxes.
- Fix: new face (`scripts/claude/head.py`, `eyelid.py`): cheek bones, a nose with wings, lids that lie on a round eye, brows as tapered tufts that come out from under the helmet; hairs in the detailed mesh.
- Proof: `F07_brows_lids_after.jpg`, `stopA_head_1m_detail.png`
- Rule: the lid edge touches the eyeball everywhere and casts one shadow line, not two.
- Catch it earlier: STOP A, eyes from 1 m, front, 35 degrees and from below.

### F12. Shoulder plates like crumpled bark, spikes stuck on
- Seen: `F08_plates_before.jpg`      Severity: medium
- Cause: three wavy bands without thickness at the edge; spikes placed on the surface.
- Fix: three overlapping courses with a hard, turned-under lower edge, fibres running round the shoulder in the detailed mesh, spikes rooted 22 % of their length inside the hide, out of a swollen ring.
- Proof: `F08_plates_after.jpg`, `stopA_detail_shoulder.png`
- Rule: every plate edge shows its thickness and throws a shadow on the course below.
- Catch it earlier: STOP A, plate from below and from the side.

### F13. Fingers like sausages, the left hand hangs open
- Seen: `F09_hands_before.jpg`, `F10_fist_before.jpg`      Severity: high
- Cause: tubes of one thickness on a mitten.
- Fix: new hands (`flesh.py`): knuckles, tapered fingers, thumb ball; creases and faint nails in the detailed mesh (the nails need the paint to read); fist at rest.
- Proof: `F09_hands_after.jpg`, `F10_fist_after.jpg`, `stopA_hands_shot_detail.png`
- Rule: each finger has three thicknesses and a knuckle row that is not straight.
- Catch it earlier: STOP A, hands at 0.4 m.

### F14. Rear lining in stiff shards; no light cloth beside the front point
- Seen: `F11_skirt_before.jpg`      Severity: medium
- Cause: lining cut in triangles independent of the mail's edge.
- Fix: the lining follows the hem as a soft torn edge; light cloth on both sides of the point.
- Proof: `F11_skirt_after.jpg`, `stopA_skirt.png`
- Rule: a lining shows 10 to 40 mm below its garment, along its whole length.
- Catch it earlier: STOP A, skirt from behind in the run.

### F15. Mail like pangolin scales
- Seen: Astra's `review/b/mail.jpg`      Severity: medium
- Cause: large single scales as pattern (`material.py`, one casting per scale).
- Fix: the game mesh is smooth there; the detailed mesh (`sculpt.py`) carries a regular mail of 17 mm rows for the bake, on trunk, skirt and boot tops. The bronze patches belong to the paint.
- Proof: `stopA_detail_mail_boots.png`
- Rule: count the rows on the sprite between two known heights, then set the row.
- Catch it earlier: STOP A, detailed mesh at 1 m.

### F16. Limbs of the wrong thickness
- Seen: `F12_limbs_before.jpg`      Severity: medium
- Cause: Astra's limbs bulge and pinch (upper arm 186 mm deep, thigh cut by a groove, calf 200 mm). My rebuild then made elbow, knee and wrist rim too thin, and I had accepted that by eye.
- Fix: measured on cross-lines (`widths.py`) and on the native bitmap (`ruler.py`), scaled per height in `gear.py` (`full`).
- Proof: table in README.md, "Limb thickness"; `F12_limbs_after.jpg`
- Rule: measure limbs on the native bitmap before the first clay picture; 10 %.
- Catch it earlier: STOP A table, front and side.

### F17. Belt folds through the disc in the ring when he falls
- Seen: Death .64 to .8 s      Severity: low
- Cause: ring, disc and pin hung on one weight, the belt behind them on a blend.
- Fix: `model.py`: the belt's front takes the same weight as the ring.
- Proof: looked at Death .5, .64, .76, 1.5 s from both sides.
- Rule: parts that lie on each other share their weights.
- Catch it earlier: STOP A, belt close up in the fall.

## Second look (lead's eight points after STOP A)

Boards beside the native bitmap: `review/claude/stop_a2/` (made by `scripts/claude/stopa2.sh`).

### F18. Shoulder plates read as a ruffled frill
- Seen: `stopA_detail_shoulder.png`      Severity: high (lead)
- Cause: I had modelled the pelt as tiers of equal hair tufts; equal teeth at even distances read as cloth.
- Fix: one thick piece; the relief is torn flakes of uneven size (`cells()` in `gear.py`), grain down and outwards, rim torn at uneven depth.
- Proof: `1_shoulder_plates.png`
- Rule: no detail repeats at one distance unless the thing itself is regular (rings, studs).
- Catch it earlier: STOP A, detailed mesh beside the sprite at 1 m.

### F19. Front skirt too narrow, light lining missing at the corners
- Seen: 170 mm of mail at z 450      Severity: high (lead)
- Cause: I measured the skirt's length and never its width.
- Fix: apron and mail wider, lining folded out at both lower corners, top ring tucked under the belt. At mid-thigh, mail / with lining: front view native 211 / 388 mm, model 295 / 436; half view (aa1) native 127 / 203, model 172 / 261 (`skirt_width.py`). In aa0 the raised thigh covers half of the skirt: not usable for the width.
- Proof: `2_skirt_front.png`
- Rule: width and length of every hanging part, on two bitmaps.
- Catch it earlier: STOP A, table.

### F20. Mail like scales
- Seen: `stopA_detail_mail_boots.png`      Severity: medium (lead)
- Cause: one raised arc per ring makes a scale; on the boot tops the fine grid had under four points per ring and drew columns.
- Fix: `mailrel()`: rows of rings that lean the other way on every row, each half hidden by the next; boot tops with 15 points per ring.
- Proof: `3_mail.png`, `3_mail_close.png`, `6_boots.png`
- Rule: at least ten points per repeat before judging a pattern.
- Catch it earlier: look at every surface that carries the pattern, not only the largest.

### F21. Chin block, slits under the moustache
- Seen: head from below      Severity: medium (lead)
- Fix: the beard grows out of the chin; the moustache ends lie on the beard.
- Proof: `4_chin.png`, `4_chin_close.png`, `7f_moustache_looks.png` (seven looks from six sides)
- Rule: look at the face from 30 degrees below: small people are seen from above, but he also stands on hills.

### F22. The left hand crosses the face after the shot
- Seen: 1.10 to 1.30 s from the victim's eye      Severity: high (lead)
- Cause: the hand opened on its way up from the stock.
- Fix: it lets go downwards in one frame and is then thrown outwards below the chin (`LET`, `FREE`, `PATH`). My first version opened it through the stock (17 mm); found in the grip log.
- Proof: `5_left_hand_victims_eye.png`, `7c_fingers_after_release.png`; deepest finger in the stock after the release 0.6 mm, 0 from 1.067 s on.
- Rule: film a free hand from the victim's eye, frame by frame.

### F23. Boots too wide, spike with a broken base, gap at the butt, sliver and open corpse sleeve
- Severity: low to medium (lead)
- Fix: rim and toe after the bitmap; spike roots 11 to 17 mm inside the hide; butt closed; sleeves closed by a lining that stays on the arm; the mail body drawn in under the armholes, where it came through the lining in the gaits.
- Proof: `6_boots.png`, `7a` to `7e`
- Rule: open tubes on limbs need a floor that follows the limb.

### F24. The right hand held too high; then the knuckles in the thigh (found by me)
- Seen: heights against the native bitmap: right wrist 562 mm, sprite 508; elbow 760, sprite 700      Severity: high
- Cause: the pose, not the bones: he carried the crossbow with a bent arm. My first correction lowered the hand into the thigh (17 mm in Standing, 29 mm in Fidget): no board showed it, the contact list did.
- Fix: hold solved again (`REST_BOW` and its four angles in `pose.py`), return of the attack too. Now wrist 516, elbow 726, lowest finger 380 (sprite 398); hand to thigh at least 6 mm, stock to bracer at least 4 mm in all clips.
- Rule: heights of all joints against the bitmap at the first pose; after a new hold, measure hand, stock, belt, thigh and bracer against each other in every clip.
- Catch it earlier: STOP A table; `lengths.py`.

## UVs and paint, up to STOP B

### F25. Left bracer rim in the belt while the hand travels to the stock (found by me)
- Seen: contact list, .33 to .37 s of the attack, 15 mm      Severity: medium
- Cause: the new, lower carry of F24 changed where the hand starts; the arc to the stock was still the old one.
- Fix: wider and lower arc (`pose.py`, the `catch` term). Rim to belt at least 11 mm, stock to sleeve at least 25 mm.
- Rule: a new hold means a new start for every movement out of it; run the contact list again over the attack, not only over Standing.

### F26. Half the atlas spent on surface nobody sees
- Seen: 830 px/m instead of 1,000 in my first layout      Severity: high
- Cause: thighs under the skirt, mail under the plates and the insides hang in the same charts as the visible part, and a density per chart averages the two.
- Fix: the hidden surface (seen from fewer than 1.6 % of the directions) is cut off into its own charts at a third of the density (`scripts/paint/uv_in.py`).
- Rule: cut visible from hidden before the charts are made; a weight per chart afterwards does nothing.

### F27. Astra's plastic bracers, clay skin, wood-coloured hair, clean steel (points 7, 12 to 15)
- Seen: `compare_*.png` of 26 December      Severity: high (lead)
- Cause: 1,024 atlas at 447 px/m, most surfaces computed.
- Fix: 94 paintings in 23 sets, one view of one material group each, projected on frozen UVs; computed pattern only as the relief of the regular rings.
- Proof: `review/claude/stop_b/`
- Rule: paint one material group per picture. With several in one picture the small ones get too few pixels (my first shoulder plates: 995 px/m) and the painter carries one material's pattern to the next.

### F28. Paintings I sent back
- Shirt mail read as knitting: repainted with the skirt's painting as pattern.
- Arms had a "knee cap" on every side, because the brief said "elbow" without saying where the elbow is: three views painted again, each told what this side shows.
- Rule: say in the brief of every view which side of the body it shows and what must not be on it.

### F29. Eye whites brown, skin tone different from view to view
- Cause: the lid's paint fell onto the eyeball at its rim; the levelling between views was free (up to 1.4 times) and took a shaded rim for a darker paint.
- Fix: dark paint near the rim of the eyeball is dropped (`merge.py`), levelling limited to .9 to 1.12 (`project.py`).
- Rule: correct tones between views only a little; a large gain means that the views see different things.

### F30. My own accidents
- 65 temporary pictures deleted by time stamp in a clean-up. Rule from the lead: delete only files that I can name as my own.
- A stopped lane job went on running on the server and overwrote the new body pictures with the old layout; one set was already being painted from them and had to be repeated. Rule: after TaskStop of a `server` job look on the server for the same script and end exactly that process.

### F31. Left hand inside the beard while he strokes it
- Seen: Fidget 0.60 to 1.90 s, from his right and from below, `fixes/F31_hand_beard_before.jpg`      Severity: middle
- Cause: the path of the hand was set against the middle line of the beard, not against its painted surface.
- Fix: `pose.py`, Fidget, curve `room`: the hand is carried up to 26 mm outward, most at 0.95 s.
- Proof: `scripts/claude/beardhand.py`: deepest point of the hand 37.2 -> 19.9 mm, points inside 188 -> 44 at most, bracer rim 6.7 -> 0.0 mm. What stays inside are finger tips combing the hair. `fixes/F31_hand_beard_after.jpg`
- Rule: "touches" and "goes through" need a number. Count ray crossings; the sign of the nearest normal gave nonsense in the folds of a beard.
- Catch it earlier: run the depth check on every clip in which a hand comes near hair or cloth.

### F32. Too light in the game beside the original sprite, mail plain grey
- Seen: `review/ingame` by day, in the shade and in a dungeon beside the sprite; `fixes/F32_tones_before.jpg` is the paint of 26 December      Severity: high
- Cause: tones were judged in Blender only. The bronze rings that carry a quarter to a third of the sprite's mail had been taken for light on steel.
- Fix: `tune.json` (hide, horn, boots, helmet, belt, skin, bracers darker), `compose.py`: bronze rings mixed in ring by ring, in rows, dense on belly, lower skirt and boot tops, thin on breast and back.
- Proof: `scripts/paint/tones.py` -> `review/claude/gates/tones.log`, `stop_b/game_day_shade_dungeon.png`, `fixes/F32_tones_after.jpg`
- Rule: aim between sprite and installed model: by day a little lighter than the sprite, in a dungeon not darker than about half of it. Small colour patches average out at 5 mm a pixel; they need twice the contrast that looks right from 1 m.
- Catch it earlier: put the original sprite into the same game picture before the first grade.

### F33. Belt like wood with one row of studs, boots like smooth leather
- Seen: 1 m pictures, `fixes/F33_belt_boot_before.jpg`      Severity: middle
- Cause: the brief for the painter named neither the small studs nor the hair of the hide.
- Fix: belt and boots painted again (9 pictures); `nails.py` draws the two rows of small studs into the renders so that all views agree on their places.
- Proof: `fixes/F33_belt_boot_after.jpg`
- Rule: small regular things are placed by a script and only painted over by the painter.

### F34. Bracer rims silver in all three looks
- Seen: board of the three looks beside their bitmaps      Severity: middle
- Cause: the rims were not in the region mask. On the sprite they share the palette rows of the lining: white, orange, yellow.
- Fix: `compose.py` puts them into the lining's region.
- Proof: `stop_b/three_looks.png`
- Rule: compare the looks part by part, not only the largest dyed surface.

### F35. Dark wedge in the violet hem, dark dot inside the front flap
- Seen: from behind and from below, on magenta, `fixes/F35_hem_before.jpg`      Severity: low
- Cause: pits in the baked relief and shade where two cloth layers touch (cavity 0, normal tilted away). No holes in the mesh. Lifting the colour alone did not help: the normal map kept the place black.
- Fix: `compose.py`: in those pits of plain cloth the normal is laid flat and the baked shade lifted.
- Proof: `fixes/F35_hem_after.jpg`
- Rule: look at openings once on magenta: it separates holes from paint in one picture. A black place that stays black in lighter paint is the normal map.

### F36. Face turned 13 degrees past the victim in the aim
- Seen: `scripts/claude/face.py`, Attack 0.6 to 1.1 s, whole angle 13.6 to 14.9 degrees (limit 8)      Severity: middle
- Cause: the head took over a quarter of the chest's turn and was nodded to the stock.
- Fix: `shot.py`, `LOOK` and `NOD`: head turned back by 8 and lifted by 3 degrees.
- Proof: `review/claude/gates/face.log`: 6.7 degrees at the release. The cheek stays 20 mm from the stock, as before. Price: the inner spikes of the left plate touch hair and helmet studs a little more in the aim (`contact.log`).
- Rule: measure the head against the victim, not against the chest.

### F37. Toes drawn over the floor
- Seen: `toe_drag.py`: Walking 20, Walk2 22 to 28, Running 18, Sprint 26 cm a step (accepted models 4 to 13)      Severity: middle
- Cause: the lift of the foot followed a sine; at the start of the swing it is almost zero while the foot already moves forward.
- Fix: `pose.py`, `rise`: the foot leaves the floor at once.
- Proof: `review/claude/gates/toe_drag.log`: Walking 13, Walk2 13 right and 20 left (one frame more or less at 30 pictures a second is 7 cm), Running 9, Sprint 13 cm. Numbers only, no picture.
- Rule: a sine is the wrong lift curve for heavy boots.

### F38. The painter reported pictures as saved that were not
- Cause: it copied without overwriting, so the four old belt pictures stayed.
- Rule: move old pictures away before a repaint and look at the time stamps after it.

### F39. Tip of the braid between the legs of the corpse
- Seen: game picture of the corpse, and from his feet: a light drop inside the skirt, `fixes/F39_braid_before.jpg`      Severity: middle
- Cause: the floor pushes the braid towards his feet; it lay inside the back and ended in the open skirt.
- Fix: `sway.py`, `TUCK`: from 0.5 to 0.8 s of Death the lower half of the braid turns 30 degrees aside and ends in the trunk.
- Proof: `fixes/F39_braid_after.jpg`; views from the feet, from above and from both sides
- Rule: look at every corpse from the feet: that is where the player stands.

### F40. Slit between the lips
- Seen: STOP B, level from 1 m in front, a see-through line of 23 by 1 mm      Severity: middle
- Cause: edge of the lower lip ended below the edge of the upper one.
- Fix: `gear.py`: the 11 open edge points of the lower lip 1.5 mm up, nothing else; mesh frozen again (`geo.py refreeze`), UVs as they were.
- Proof: `fixes/F40_lip.png`, `stop_b2/face_front_1m.png` (magenta behind the mouth shows nowhere)
- Rule: put a bright colour behind the head and look level into the mouth.

### F41. Sleeves folded over themselves, and open towards the trunk
- Seen: `folded.py` at STOP B: 12 % in Attack, 19 % in Death; views from below: in the aim the inner upper edge stood up to 100 mm clear of the mail      Severity: middle
- Cause: one share of the upper arm all round each ring. Low share at the top: the raised arm pushes the hem through it. High share: no folds, but the sleeve leaves the trunk. My first cure (0.5 or 0.41 at the top) had this second fault in Death too; the folding gate alone did not see it.
- Fix: `gear.py`, `go`, `sew`: the outer side of the upper edge follows the arm (0.9), the inner side stays with the chest (0) and is sunk 28 mm into the mail, like a sewn-in sleeve. 20 points moved, at most 92 mm, all under the shoulder plates; UVs as they were.
- Proof: `fixes/F41_sleeves.png`, `folded.log`; distance of the inner edge to the mail 23 to 28 mm inside in every sampled frame
- Rule: with every folding gate measure the gap at the seam as well. Look at the armhole from below, from the front and the back, in the highest arm pose.

### F42. Trunk and belt too wide
- Seen: lead's reading of STOP B; outline over the bitmap: 490 mm at the belt against about 420      Severity: middle
- Cause: the trunk was fitted to the sprite with the arms in front of it.
- Fix: `model.py`, `waist()`: width times .865 at the belt, running out to 1 at chest and hip; studs follow in `gear.py`. Depth fitted already and stays.
- Proof: `stop_b2/trunk_overlay.png`, `scripts/claude/overlay.py`, `overlay.log`
- Rule: lay the model's outline over front, side and back of the bitmap before the mesh is frozen.

### F43. Light lining round the whole front point of the skirt
- Seen: lead, STOP B      Severity: middle
- Cause: the lining ran as one band under the mail; the sprite has two folded corners and mail down to the tip.
- Fix: `model.py`, `MAIL` and the rows of the front sector: mail to the tip, lining behind it there, two corners running out narrow.
- Proof: `fixes/F43_skirt_point.png`, `stop_b2/skirt_front.png`

### F44. Loose left hand at rest
- Seen: lead, STOP B: half open, light      Severity: middle
- Cause: one curl value for all fingers, thumb beside them.
- Fix: `scripts/claude/fist.py` solves the fist once (tips into the palm, thumb across the fingers), `pose.py` blends to it wherever the left hand hangs free.
- Proof: `fixes/F44_fist.png`, `stop_b2/left_hand.png`. 120 by 129 by 149 mm; about 175 by 156 in the sprite, which draws the hand larger than any finger length of ours allows.
- Rule: solve a fist by contact, then look at it from the thumb side.

### F45. Shoulder spike in the hair in the aim
- Seen: `contact.log`, Attack 0.52 to 1.10 s      Severity: low
- Cause: STOP B said "left plate". Wrong: it is the rear inner spike of the RIGHT plate, 9 mm deep in the hair; those of the left plate stay more than 120 mm away.
- Fix: `gear.py`: rear inner spikes of both plates moved out and turned outwards.
- Proof: `fixes/F45_spikes.png`
- Rule: take the side from the signed x of the vertex, not from the picture.

### F46. Bracers pale, Walk2 sole near the floor
- Seen: lead, STOP B      Severity: low
- Cause: the highlight of the colour ramp was desaturated by up to 35 %. In Walk2 the sole slipped at 1 to 3 mm above the floor at both ends of the step.
- Fix: `compose.py`: at most 10 % for the bracers; `tune.json`: fuller green, blue and red of the same luminance. `pose.py`, `reachy`: 10 mm more height at both ends of the Walk2 step.
- Proof: `stop_b2/three_looks.png`, `toe_drag.log`

### F47. Shoulders hollow under the raised plates
- Seen: reviewers 1, 2 and 3, final review      Severity: high
- Cause: the plate was an open shell over an open sleeve, with no shoulder under it; the first daylight test did not drop back faces, so it saw nothing.
- Fix: `gear.py`, `cap()`: a closed shoulder of three rings inside the sleeve, on the weights of chest, collar bone and upper arm; the inner ring of the plate goes in as a roof; the underside of the yoke goes into the chest. `scripts/paint/addpaint.py` gives the new pieces their colour.
- Proof: `fixes/F47_shoulders.png`; `daylight.py shoulder`: largest patch seen from its back 668 mm2, before 11,728.
- Rule: a raised plate needs a shoulder under it, and see-through is tested with back faces dropped, from all sides, in the aim and lying down.
- Catch it earlier: look at the aim from behind and from below at STOP A.

### F48. Left elbow flips round the fist in Running and Sprint
- Seen: reviewers 1 and 2, final review      Severity: high
- Cause: the guide direction of the elbow lay almost along the hanging arm, so the solved elbow jumped from one side to the other twice in every stride.
- Fix: `pose.py`: one direction behind the fist for both gaits.
- Proof: `fixes/F48_elbow.png`; `forearm_turn.log`: 8.2 and 11.1 degrees per 1/60 s, before up to 56 and 73.
- Rule: the guide direction must stay at least 40 degrees away from the line shoulder to wrist through the whole clip.
- Catch it earlier: `forearm_turn.py` and `turns.py` on every clip.

### F49. Side spike level and too long
- Seen: reviewers 1 and 3, final review      Severity: high
- Cause: modelled along the shoulder line; the sprite turns it up.
- Fix: `gear.py`: shorter and turned up.
- Proof: `fixes/F49_side_spike.png`; width over the spikes 364 px, sprite 356, before 425.
- Rule: measure the outline with the spikes, not only the shell.
- Catch it earlier: `widths.py`.

### F50. Support hand closes through shaft and string
- Seen: reviewer 2, final review      Severity: medium
- Cause: the hand used the tight fist, opened a little.
- Fix: `scripts/claude/support.py` solves a hand of its own against the wood: palm below, finger tips and thumb on the sides, nothing above the rail. `pose.py` moves the open hand in from below and off again.
- Proof: highest skin 26 mm in the frame of the bow, underside of the shaft 30 mm; deepest skin in the wood 2.1 mm over the whole clip (`grip.log`, before 6.5).
- Rule: a hand that holds something is solved against that thing.
- Catch it earlier: `support.py`, then the four views of the picture it writes.

### F51. Left wrist drops after the release
- Seen: reviewers 1 and 2, final review      Severity: medium
- Cause: the path of the free hand began at the old hand place, 98 mm lower, while the stock kicks up.
- Fix: `shot.py`, `PATH` and `FREE`: up with the stock, then one arc outwards and down.
- Proof: largest turn of the forearm after the release 15 degrees per 1/60 s, before 26.
- Rule: a hand leaves with the motion of what it held.
- Catch it earlier: `turns.py Attack`.

### F52. Legs above the boot cuffs, upper arms and ankles against the sprite
- Seen: reviewer 1, final review      Severity: medium and low
- Cause: thickness was measured at the calf and at the biceps only.
- Fix: `gear.py`: legs, arm depth and ankles after the sprite; `pose.py`: right boot turned out 45 degrees, left 27.
- Proof: `widths.log`: leg 78/75 px (sprite 84/80, before 60/56), upper arm 79/78 in profile (80), ankle 72/70 (72/60), toes 124/103 (132/104).
- Rule: measure every limb at both ends of what covers it.
- Catch it earlier: `widths.py`.

### F53. Boot cuffs and bracers without an inside
- Seen: reviewers 2 and 3, final review      Severity: medium
- Cause: single open bands.
- Fix: last ring of the cuff turned in to the boot; both rims of the bracer lined inwards to the arm; dark leather on the linings; studs seated 2.2 mm deeper.
- Proof: `daylight.py cuff` and `boot`: 0 mm2 of a back side.
- Rule: every open end of a tube gets a lining that reaches what is inside.
- Catch it earlier: `daylight.py`.

### F54. Mail through the belt
- Seen: reviewer 3, final review      Severity: medium
- Cause: the top rows of the skirt followed the thighs.
- Fix: `model.py`, `under_belt()`, `inside_belt()`: what lies under the belt moves with the pelvis only.
- Proof: `beltmail.py`, worst frame, both states measured again on the final clips: Running 27,648 to 16,288 mm2, Sprint 27,308 to 16,752, Attack 19,308 to 12,208, Standing 12,244 to 3,080. An earlier note here (8,496 and 4,332) was from an older state of the clips.
- Rule: cloth under a rigid band has the weights of the band.
- Catch it earlier: `beltmail.py`.

### F55. Daylight through the nostrils
- Seen: reviewer 2, final review      Severity: medium
- Cause: the nose was open at the bottom.
- Fix: four triangles close it, painted dark.
- Proof: `daylight.log`, nose.
- Rule: look up the nose.
- Catch it earlier: `daylight.py nose`.

### F56. Left fist shows its narrow edge
- Seen: reviewer 1, final review      Severity: medium
- Cause: the forearm hung with the thumb forward.
- Fix: `pose.py`, `FIST_IN`, `FIST_DOWN`: back of the hand and knuckles to the front; `fist.py`: thumb across the fingers. The size stays.
- Proof: `handsize.py`: 0.99 x 1.03 of the sprite on sa0, 1.02 x 1.07 on sa1.
- Rule: turn a hand before you scale it.
- Catch it earlier: `handsize.py`.

### F57. Right hand turns round the stock
- Seen: reviewer 2, final review      Severity: low
- Cause: the roll of the hand followed the aim.
- Fix: `pose.py`, `HOLD_ROLL`: one place on the wood in every clip but the gaits; the elbow rises 18 degrees with the aim.
- Proof: constant by construction; the price is a stronger bend of the wrist (`wrist.log`, Attack 52 to 80 degrees).
- Rule: fingers never turn on what they hold.
- Catch it earlier: `turns.py`.

### F58. Stock through the beard
- Seen: reviewer 2, final review      Severity: low
- Cause: the butt came down inside the outline of the beard.
- Fix: `shot.py`, `OUT`: up to 72 mm outwards on the way up and down.
- Proof: `stockbeard.py Attack`: 3.7 mm for one frame in the raise, clear in the descent, before 20.
- Rule: test the way up and down as well as the aim.
- Catch it earlier: `stockbeard.py`.

### F59. Weapon hand and bow above the floor in Dead
- Seen: reviewer 2, final review      Severity: low
- Cause: the arm ended in the air.
- Fix: `pose.py`, `DEAD`: elbow, hand and stock settle on the floor in the last third of Death.
- Proof: `floor.log`.
- Rule: the lowest point of every piece that lies down is measured.
- Catch it earlier: `floor.py`.

### F60. Braid too thick, hair through the ear
- Seen: reviewers 1 and 3, final review      Severity: low
- Cause: one thickness for the whole braid; the cap of hair ran through the ear.
- Fix: `gear.py`: thinner by height; a recess behind the ears.
- Proof: `widths.log`: 33 and 27 px, sprite 28 to 32 and 24 to 28.
- Rule: -
- Catch it earlier: `widths.py`.

### F61. Thigh and lining through the top of the apron
- Seen: own last look at the finished build, Running 0.0 and 0.36 s      Severity: medium
- Cause: made by F54. Under the belt the front of the skirt stood still over 90 mm, the raised thigh did not, and came out between belt and apron.
- Fix: `model.py`, `under_belt(..., 42)` for the front panels: the still part ends 42 mm below its start. The back keeps 90.
- Proof: `legmail.py`: thigh through the apron at the start of Running 932 to 96 mm2, of Sprint 1,788 to 8. `folded.py`: apron in Running 13 to 9 %, in Sprint 15 to 11 %. `cover.py thigh`: less bare thigh than the reviewed candidate in all 55 frames.
- Rule: cloth over a joint that bends goes with the limb, right up to the band that holds it.
- Catch it earlier: `legmail.py` after every change of skirt or thigh weights, not only `beltmail.py`.

### F62. Holes in the far levels, braid in pieces on LOD2
- Seen: lead, `see_through.py`: LOD1 1,144, LOD2 4,211, LOD3 17,319 rays; braid from behind      Severity: high
- Cause: hidden faces were dropped before the collapse, so closed pieces became open; the smallest pieces lost their share to the large ones; tubes (bracers, spikes, helmet, boots, sleeves) had no end.
- Fix: `levels.py`: on LOD3 every piece has its own budget (`OWN`), on LOD2 the braid, spikes, bracers, cuffs, helmet, hair and apron; dark lids on open tubes (`lids()`); a corner thrown more than 15 mm off its piece goes back (`back()`). Then a lining, the same triangles turned round on the same joints, where rays still met a back face: 112, 84 and 43 triangles, chosen by `scripts/claude/lining.py`.
- Proof: `see_through_lods_after.log`: 191, 180 and 437 rays (LOD0 585, unchanged). `levels_unchanged.log`: LOD0, four shadows, ten clips, joints, materials and pictures are the same data. Braid closed on LOD2 and LOD3. Outline of LOD3 14 to 20 % off before, 9 to 11 % now; LOD2 6 to 9 % before, 8 to 11 % now.
- Rule: a closed piece is collapsed as a closed piece, with a budget of its own. Close the ends first, line what is left.
- Catch it earlier: `see_through.py` on every level before the level board; the board shows holes only from seven sides.

## Checked and found by my own tools only

- Brows, sleeve lining: faces turned inside out in my rebuild; the game and the renderer hide back faces (an earlier note here called the material double-sided; it is not). `winding.py` counts pixels seen from behind per piece. Rule: run it after every rebuild.
- `clay.py` at 1 m chooses front faces by a parallel view, so a spike near the camera can look hollow. It is not: closed, positive volume.

## Kept from Astra

Outline and crouch, helmet with horns and nose guard, open front skirt with its point, belt with ring, braid with tie, the whole crossbow, contact of stock, cheek and right hand,
clip lengths and release moment, strides, look limits, packed metal map, three verified palettes, all joint and clip names.
