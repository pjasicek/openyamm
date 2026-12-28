# mm6_natf handoff

## Claude round, 27 December 2026: last round, final candidate (this section is the newest)

* `ready/` holds the final candidate: body, blade and shield with LOD1 to LOD3 and shadows, `actors_rows.patch` (new strides 1.48 / 2.65 / 3.41, new blade and shield), `INSTALL.md`, `sha256.txt`. **Nothing is installed or committed.** Next step: check by lead E, then `ready/INSTALL.md`.
* Work list was `review/final/merged_1.md` (14 points) and the lead's four points. All done; two rests are allowed by the review (below). What was wrong and why: `CLAUDE_FIXES.md` Q9 to Q21.
* Pictures: `review/claude/final/00_before_after.png`, `01_five_views.png`, `02_attack_film.png`, `03_hit_beside_native.png`, `04_game_day.png`, `04_game_dungeon.png`, `05_levels.png`. Gates: `review/claude/final/gates/`.

### Gates on the final files

| Gate | Result | File |
|---|---|---|
| See-through rays LOD0 / 1 / 2 / 3 (targets 50 / 300 / 400 / 800) | 42 / 283 / 296 / 489 | `see_through_LOD0..3.txt` |
| Triangles body, shadows | 12,000 / 3,989 / 1,600 / 900, shadows 1,195 / 996 / 594 / 348 | `check_glb.txt` (no FAIL) |
| Contact of blade, shield, arms, cloth, floor in 447 frames | 0 faults; grip 7.3 mm in the palm as accepted | `contact_summary.txt` |
| Head turned to four corners | 0 crossings, 38 mm at the closest (Hit) | `corners.csv` |
| Cover, same poses, 16 directions, LOD0 | less bare hip and breast than STOP B2 in every clip; single frames at most 15 px more (Death 14) | `cover.txt` |
| Cover of every level | no frame below STOP B2, except Death (0.5 %) and Dead (0.3 %) on LOD0 and two frames of Death on LOD3 (0.7 %): on LOD0 the wider feet stand before the pelt | `cover_lods.txt` |
| Forearm turn, degrees per frame | Attack 18.0, Hit 19.2 at most | `forearm_turn.txt` |
| Strides, gait window, floor | passed with the values of the rows | `stride.txt` |
| Same for the clips `Walking`, `Running` | **FAILED**: tier C would chase at 1.57 times. No row binds these clips | `stride_alias.txt` |
| Height of the three tiers in the game | passed | `../../../stop_b/height.log` |
| Texture | body 1,174 px per metre in the middle, islands 1,232 (658 at STOP B2: undersides) | `texture_quality.txt` |

### Remaining flaws

1. 42 rays on LOD0: undersides of the cuff and the ankle cords.
2. Hit: she ducks less than `natfwid0`, and the blade passes over the hair, not before the brow (it cut the hair there with the head turned).
3. Attack: the blade is 41 and 29 mm off its accepted path in keys 1 and 2 (start of the lift), 4 mm at the hit.
4. In the Attack, keys 18 to 24, the outer corner of the right cup is pressed in; its rim shows a small crease under the arm.
5. Small dark flecks in the lowest gap of the belt at the back, seen from half a metre.
6. Crown of the hair a little flat; rim of the collar bright in close-up; the shield shows its dark back in the stand (accepted).
7. Far levels: the lower rods of the necklace are gone, cape a little spiky on LOD1, belt wider at its lower edge on LOD3.
8. Allowed by the review: neck under the jaw, width of the kneecaps.

### Rebuild

Order and commands: README.md, first section. Do not run `chest_joint.py` twice (it refuses). `scripts/release.py` writes `ready/` in one go and refuses files the gates did not see (`work/tmp/final_sha.txt`).

* **Way back:** `work/stop_b2_keep/` (STOP B2: `ready/`, clay `export/`), `work/last_in/` (its rig, clips, geometry: input of `last_shape.py`, do not delete), `scripts/last_shape.json` for every measure of the shape.
* `work/tmp/exp_oldshape/` is STOP B2's shape in the new clips, made by `work/tmp/cov.sh`: the "before" of `cover.py` and `cover_lods.py`.
* `levels.py` uses `../mm8_m632_astra/work/claude/meshopt.so` read-only.

## Claude round, 27 December 2026: STOP B2 (accepted)

* `ready/` is the painted model after the seven corrections, LOD0 only, `sha256.txt` beside it. Clips are those of STOP B, bit for bit. Nothing installed or committed.
* What changed and why: CLAUDE_FIXES.md Q1 to Q7. Boards, gates and game pictures: `review/claude/stop_b2/`.
* Rebuild after a change of shape: `scripts/mesh.sh`, `scripts/shape_gates.sh`, `scripts/exposure.py`, `scripts/unwrap.sh Head Gear Body`, rename `work/frozen`, `scripts/freeze.py --freeze`, `scripts/chain.sh bake`, `scripts/candidate.sh`, `scripts/same_shape.py`, `scripts/gates_b.sh`, `scripts/stop_b_boards.py ready`, `scripts/game.sh ...`. All through `../opus_wave/lane_e.sh`.
* After a change of `paint_tune.json` only: `compose.py`, `export.py`, `candidate.sh`. After a change of feathers or pelt colour: `plume_paint.py` first.
* `work/frozen_4/` holds the layout of STOP B. The parts that did not change are still projected from its pictures (`KEPT` in `psets.py`): do not delete it.
* `work/clips.npz` was not to be rebuilt up to STOP B2; the last round changes it.
* `work/tmp/before_under/` holds the frozen files before Q8. The bake was not repeated after Q8: feathers and pelt take neither relief nor occlusion from it.

### Known and left as it is

* `see_through`: 1,301 rays (STOP B 14). 49 triangles are free up to 12,000; `scripts/undersides.py` lists removed undersides that show.
* The shield has 2,302 triangles, 655 more than at STOP B: `drop_hidden_gear.py` was left out of the rebuild. They are backs nobody sees; take them off in the level round, UVs stay.
* Skin and cloth 974 px per metre (STOP B 1,012), whole body 950 (912).
* The right upper arm passes through the breast piece in Attack 19 to 23, up to 44 mm, as at STOP B (accepted clip, hidden by the cape).
* Crown of the hair a little flat, some locks of the pelt look like satin at 0.5 m, rim of the collar bright yellow in close-up.

### Next, after the lead's word (shorter order, `opus_wave/lead_messages/leade_shorter_20261227.md`)

1. One review pass, then only High and Medium findings.
2. In the same round LOD1 to LOD3 and shadows by `REDUCTION_BATCH4.md`, gates once, `INSTALL.md`.

## Claude round, 27 December 2026: STOP B (reviewed)

* `ready/` is the new painted model, LOD0 only. Shape, rig and clips are those of STOP A3 (`scripts/same_shape.py`). Nothing installed or committed.
* Read README.md "Claude round, STOP B" for the rebuild and CLAUDE_FIXES.md P1 to P9 for what was wrong in the paint.
* Colour is set only in `scripts/paint_tune.json`. The dyed parts (cloth, cords, breast piece, headband, shield) get their hue from the ramps through their brightness.
* Judge colours in the game beside the original sprite (`game_colour.py`), never in the own renderer alone.
* The layout in `work/frozen/` is final. The previous one is `work/frozen_3/`.
* `contact.py` ends with an assertion that the side cloth may not touch the hip it is sewn to (`panel_x`). It has done so since STOP A3; read its numbers, not its exit code.

### Next, after the lead's word

1. Corrections from the review of STOP B.
2. LOD1 to LOD3 of body, blade and shield, then shadows.
3. FINAL_REVIEW.md, then the user decides about the installation.

## Claude round: at STOP A2, waiting for lead E

Read README.md "Claude round, STOP A2", CLAUDE_FIXES.md and the last section of ../opus_wave/lead_messages/mm6_natf.md.
Nothing is installed or committed. Writes only inside this project, heavy work only through ../opus_wave/lane_e.sh.

* `export/` is the model to judge. `ready/`, `work/frozen/`, the `work/uv_*` and `work/bake_*` files belong to the old mesh.
* Do not run `prep.sh`, `finish.sh`, `shape.sh`, `verify.sh`, `boards.sh`, `repaint.sh` or `final_gates.sh`: they expect the old
  mesh. `sculpt_views.py`, `review.py`, `measure.py`, `roots.py`, `far.py`, `lods.py`, `bake.py` and `paint.py` still have to be
  adapted to the new parts.
* `scripts/strike.txt` is rewritten behind the hit; up to the hit it is the accepted path.
* The triangle budget is nearly used up: 11,986 of 12,000. `skin_low.py` moves by up to 30 triangles after any change of the
  face; correct it with its second default number (half of the head, now 602).

### Next, after the lead's word (BATCH8_NOTES.md, STOP B)

1. New UVs: body 2048, head 1024, body median at least 1,000 px per metre, even density on the head.
2. 28 or more painted pictures, one part and one view each: skin with pores, darker knees, elbows and knuckles; hammered gold with
   wear; bone with cracks and a yellowed root; stitched dyed hide; feathers with barbs, no repeated leaf; lips, brows and lids.
3. The border of the dark hip lining is an edge in the mesh; the paint only has to follow it.
4. Bake the normal map from `work/detail_*.npz` (`detail.py`). The face already carries the sculpt's normals (`face_normals.py`).
5. Pictures in game light, table beside `mm6_dwa1`, then FINAL_REVIEW.md. Far levels and shadows last.

### Watch

* Death and Dead: pelt and loin cloth lie on her through `SINK` and `settle()` in motion.py; look at the hip from the feet side.
* Both walls of a cloth must split their quads along the same diagonal (`patch()`, `HipFur.Under`).
* Skin under torc and breast band has the weights of the metal and the band (`rig_mesh.py`).
* `anatomy.py`, `lengthen()` alone sets the heights of the body. Garments built before it pass through it; the bone rods and
  what lies on the finished body do not. After any change of it look at collar, cups, rods, cape, waist cords and elbow plumes.
* Coverage: `scripts/bare.py` compares the uncovered skin with the model before the round. No number may rise.
* `scripts/face_free.py`: the shield hides the face in no frame of Attack and Hit. Lowest point of the shield per clip: printed
  by `motion.py`. A higher shield hand makes the leaf steeper and does not lift its foot.

### Open, for the lead

* The blade is about 10 % shorter than on the sprite (tip at 25.5 % of body height, sprite 22.5 %). Not changed, because a
  longer blade changes the accepted blow.
* The shield ends a little higher than on the sprite (17.5 % against about 11 %).

# Handoff of the Codex round (history)

STOP B, round 5. The five Review 4 corrections are in the frozen, painted candidate. Stop here until
lead E replies. Nothing is installed or committed. Read ../opus_wave/lead_messages/mm6_natf.md from
Review 4 onward, ../opus_wave/BATCH5_NOTES.md, README.md and STOP_B.md. STOP_A.md describes earlier clay.
Keep all writes inside this project, run heavy work through ../opus_wave/lane_e.sh, use work/film and
work/tmp. No other agents, shared edits, game builds or changes in either assets tree.

## Start here

* ready/ holds three GLBs, actors_rows.patch and sha256.txt. Verify with sha256sum --check sha256.txt
  from that directory. The patch changes only the six paths to the two new props in 604–606. The main
  model name, sockets, events, scale and clip assignments stay. Recheck the patch against live rows before
  any future release. Exact counts and all picture paths are in STOP_B.md.
* In review/stop_b start with game_tiers, game_face0 through game_face2, game_family, game_materials and
  game_gold. Compare to review/lead_native and to head_605, turn_605 and finish. The woman has a softer
  finish than the man. The texture RGB medians match. Daylight forehead RGB 130/91/70 is just under target.
  The brow arcs and lighter lower lip carry the expression. Check the temple line, the colour step low
  on the neck and the angular edge of the bob where it meets the jaw. Preserve the approved proportions.
* game_day and game_dark show the victim's view. See their _fall companions, victim, trajectory, hands,
  film_*, look and look_check. The game used held keys on a private copy for reproducible action images.
  A live AI fight with Swarm effects and blends remains untested. Test the fast recovery, the change to
  the low guard and the reversal in Sprint at 0.467 s if asked for another tour.
* switch_1 through switch_3 and shade_0 through shade_3 show each change at scale and enlarged.
  See far_* for motion and game_lod2 and game_lod3 for old and new. Preserve the alignment of the two
  cloth faces. Check the waist at Walk2 f23, the shoulders and left elbow, the projected jaw and collar,
  and the thin blade at range. The full four-level ray scan has zero background leaks but nonzero depth
  warnings in holes_*.txt. The separate Blender scan reports 0 / 0 / 3 / 14. See STOP_B.md for limits.

## Rebuild and validation

Use the lane commands in README.md. The seven work/frozen inputs are immutable. Leave export/ as the
matching clay and retain work/base.npz, work/donor_clips.json, scripts/strike.txt, the design views,
the work/detail_*.npz sculpt sources, bakes and work/lod. Keep the existing Codex portrait used in
paint.py available at its original path. Never repack these UVs to make a paint edit. For a body/head
paint edit use transfer.sh Head Body with the existing bakes. A gear change also needs transfer onto
both prop reductions. Follow the complete recipe in README.md and check ready/sha256.txt again.

* All 36 commands in final_gates.sh must finish and write fresh logs. Also run physical.sh for surface
  contacts and proof.sh for coverage and pictures. Preserve the export/ to ready/ identity assertions
  in receipt.py. Physical checks on ready use NATF_DIR=ready NATF_REPORT=stop_b and the part maps from
  export.py. Examine proximity.csv, contact.csv and the individual arm traces together. arm_in_body uses
  nearby planes and can report points far off the finite triangles. Preserve the elbow bisector and three
  twist joints per side. widths.txt should stay above 80% of bind width at each of seven cuts per arm.
* If the lead explicitly reopens shape, form.py, skel.py, rig_mesh.py and anatomy.py own the surfaces.
  The two mouth perimeter loops in close_lips depend on body.npz and q.npz order. Keep the edge check.
  Rebuild detail.py as well. face_section.py must run after sculpt_views.py. Check the profiles and the
  83.89% jaw and 32.92% chin widths against natfsta0. Keep ±25° yaw and ±12° pitch. Hair clears the
  cap by 8.276 mm and the necklace and collar by 21.408 mm. The knob and wrist ring overlap the cuff.
* The game lane uses work/private_game. It contains hard links. Replace by rename only. Use game.sh
  and gallery.py as in README.md. Clear that exact private directory only after game exit. Preserve
  the work/film audition sources. The final game regression on the private rows passed 1/1.

## Preserve in later rounds

* The revised leaf span comes from the walk frames. Two wide loops hold it to the left arm.
  Grip and hooks share the shield socket. The blade rides the right forearm with the hand free.
  B_R_Hand is the release joint at 0.430 s. Keep the two new prop filenames.
* The lead approved the direction, pace and path of the first cut. The 29 physical tip samples
  are its reference. measure.py asserts the path after export. Retain the 0.543 s marker in
  28/30 s and the separated pelvis, chest, arm and blade peaks. Check the fast recovery in play.
* The dark hip lining shares the skin surface. The two hip rows start under the lowest cord.
  Keep the V in front. The long point follows the upper pleats of the loin cloth, leaving B_Fringe
  in the rig without skin weights. The left vanes sweep with the thigh above its panel. Shortening
  the backing on that side lets the whole fold keep pelvis weights. Binding only its bottom edge to
  the leg opened a hole in Dead. Check the fall, the left hip at Walk2 f19 and the small patch of pale backing at the right hip at Attack f19.
  The rear knee drops close to the floor in Attack. Preserve the 0.75 radian roll and 0.54 radian diagonal fall
  into the shield landing in Death. Read the fall from the feet as well as the side. (Out of date: the held guard is now frame 0.) The attack must keep its tip positions and the right-to-left transfer of support.
  At 240 Hz the supporting sole ranges from −1.4709 to +0.7680 mm in f21–25 (revision.txt).
  Keep the right foot fixed through f22 and look for the small dip between keys in game.
  Dead must continue the last pose exactly.
* Keep Walk2, Jog and Sprint bound. Walking and Running remain separate compatibility clips.
  Preserve the 177.1 live-unit target for PeasantF4 A/B/C. Repeat the native height regression
  in the private game after any export or binding change. Preserve the man’s skin medians and the
  separate feather and shield materials.
