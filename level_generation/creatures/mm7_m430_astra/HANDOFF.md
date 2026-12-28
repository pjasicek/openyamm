# Hand-off of mm7_m430_astra

## NOW: STOP E accepted, last colour correction done (27 Dec)
- Sleeve lining is dark cloth in the colour of each look instead of black (F99), on all four levels. Mesh, weights and clips are byte-identical to the accepted file (`python3 -B claude/same_as.py work/before_final2/mm7_m430.glb ready/mm7_m430.glb`).
- `ready/` is complete with new `sha256.txt` and `INSTALL.md`; not installed. Board: `review/claude/stopE/lining_board.jpg`. Private game copy (`claude/cand.sh` rebuilds it) and the scratch files of this round are removed; the older ones in `work/tmp` (Astra, first Claude round) are kept.
- Nothing left to do for the worker. Known leftovers: F99 and "Known" in `README.md`.

## BEFORE: STOP E (27 December, night), waits for lead F

- `ready/` is complete: model with three far levels and four shadow meshes, dagger, `actors_rows.patch` (clean on today's file), `sha256.txt`, `INSTALL.md`. Not installed. State before the final review: `work/before_final1/`.
- The six must points of `review/final/merged_1.md` are repaired; boards `review/claude/stopE/point_1_hem.jpg` to `point_6_sleeves.jpg`, `game_board.jpg`, `level_switches.jpg`; gates `review/claude/stopE/gates/` and `review/claude/gates/`.
- What still shows: `README.md`, "Known". How to rebuild: `README.md`. Reasons: `CLAUDE_FIXES.md`, F89 to F98.
- Next (lead F): look, show to the user, install by `ready/INSTALL.md`.

## STOP B (27 December, evening)

- `ready/` holds the painted near model (11,948 triangles, three tiers, ten clips, the four old-style shadow meshes, NO far levels) and the dagger; hashes in `ready/sha256.txt`. Not installed. The pair before this round: `work/s6/`.
- Pictures: `review/claude/stopB/game_board.jpg`, `close_ups.jpg`; gates `review/claude/stopB/gates/` (final file) and `review/claude/gates/` (frozen grey; `same_shape.py` proves that triangles, weights and clips are the same).
- Shape and UVs are frozen in `work/claude/frozen/`: do not run `drape.py`, `clipset.py`, `mesh.py`, `uv.py`.
- Rebuild and known small faults: `README.md`. Reasons: `CLAUDE_FIXES.md`, F55 to F88.
- Next (lead F): one Astra review, its high and visible medium points, then LOD1 to LOD3 and shadows, last. `claude/export.py` writes no far levels yet.

## Claude round, STOP A3 (26 December): head and hair, waits for lead F

The model is `work/claude/clay.glb` (11,517 triangles near), the detailed mesh `work/claude/high.npz`. No UVs, no paint, nothing installed.

- Look at `review/claude/stopA3/head.jpg` and `head_marks.jpg`. The rest of that folder shows the body points 5 to 9: `five_views.jpg`, `outline.jpg`, `robe.jpg`, `corpse.jpg`, the films `attack_*`, `hit_*`, `walking_*`, `other_clips_*`. Reasons: `CLAUDE_FIXES.md`, F41 to F54.
- Rebuild, in this order, each with `python3 -B claude/<name>`: `cuts.py`, `skin.py`, `skin.py high` (10 minutes), `drape.py` (needs the skin), `mesh.py 0`, `clipset.py`, `hidden.py`, `mesh.py`, `dagger.py`, `write.py`, `high.py`. After a change of a clip: `hidden.py`, `mesh.py`, `write.py`. After a change of the skin: everything from `drape.py` on.
- Next: UVs in two sets. Body 2K: robe, sleeves, rope, hands, linings (at half scale), tails and hem with alpha. Head 1K: skull, neck, chest and all the hair, with alpha, so the body does not wait for the head. Then bake, paint (at least 28 pictures of one part and one view), projection, grade, game pictures of the near model beside the sprite: STOP B. Far levels and shadows last.
- For the bake: in the detailed mesh skip hits on back faces (sheets of hair and collar are thin).
- Points 3 to 5 of "Before the bake at STOP B" below are still valid; 1 and 2 are done.

## Claude round, STOP A2 (26 December): grey pictures, reviewed by lead F

The model is `work/claude/clay.glb` (11,982 triangles near, dagger apart in `work/claude/mm7_m430_dagger_astra.glb`). No UVs, no paint. `ready/`, `export/`, `scripts/` and `work/before_claude/` are untouched, nothing is installed.

- Look first at `review/claude/stopA2/`: `head.jpg`, `outline.jpg`, `five_views.jpg`, `robe.jpg`, `corpse.jpg`, `openings.png`, then the films `attack_*`, `hit_*`, `walking_*`. Before and after of every fault: `review/claude/fixes/`. Reasons and rules: `CLAUDE_FIXES.md`, F19 to F41.
- Rebuild, in this order, each with `python3 -B claude/<name>`: `cuts.py` (edges as alpha maps), `skin.py` and `skin.py high` (skull, neck, chest), `drape.py` (upper robe), `clipset.py` (all ten clips), `hidden.py`, `mesh.py` (all levels), `dagger.py`, `write.py` (grey GLB), `high.py` (detailed mesh for the bake). After a change of a clip run `hidden.py`, `mesh.py` and `write.py` again (F38).
- Checks: `bash claude/gates.sh all "Standing Walking Jog Sprint Running Attack Hit Fidget Death Dead"`, then `chin.py`, `hairdepth.py`, `speed.py`, `openings.py`, `lining.py`, `cull.py`, `turned.py`, `limbs.py`, `outline.py <picture>`, `same_clips.py`. Results are in `review/claude/gates/`.
- All ten clips are new now, lengths and the hit moment (.60 s) are unchanged.

The root of the knife sleeve's tail (F41) was repaired at STOP A3.

Before the bake at STOP B
1. Detailed mesh of the hair: the underside stands out as a dark rim round the tail, and there is a step where the cut map begins at the collar. Both would go into the normal map.
2. Tail of the hair: its outline is one smooth triangle; the cut map should break it into single points.
3. Notch in the chin and ragged dark edge under the jaw are still missing (list of marks, F36).
4. Direction of green in the normal map (lesson 13), lining of cuffs and hem matt and not black (lesson 5), colour beside the original sprite in the game (lesson 8).
5. The points 1 to 3 of STOP A below stay open (UVs and paint, far levels last). Its points 4 and 5 are done.

## Claude round, STOP A (26 December): grey pictures, reviewed by lead F

The state of the model is `work/claude/clay.glb` with `work/claude/mm7_m430_dagger_astra.glb`: new shape and four new clips, no textures. `ready/`, `export/`, `scripts/` and `work/before_claude/` are untouched, nothing is installed.

- Read first: `CLAUDE_FIXES.md` (what was wrong, why, the rule), then the boards in `review/claude/stopA/`. Start with `five_views.jpg`, `close_cloth.jpg`, `close_head.jpg`, `attack_eye.jpg`, `attack_side.jpg`.
- Rebuild, in this order, from the repository: `python3 -B claude/cuts.py` (edges as alpha maps), `claude/hidden.py` (also builds LOD0), `claude/mesh.py` (all levels), `claude/dagger.py`, `claude/clipset.py` (Attack, Hit, Death, Dead), `claude/write.py` (clay GLB), `claude/high.py` (detailed mesh for the bake). After a change of a clip run `hidden.py` and `write.py` again.
- Checks: `bash claude/gates.sh all "Standing Walking Jog Sprint Running Attack Hit Fidget Death Dead"` writes `review/claude/gates/`; `claude/limbs.py` compares widths with the sprite; `claude/cull.py` draws the model as the game does; `claude/same_clips.py` shows which clips are unchanged. Films: `claude/film.sh`.
- Clip lengths and the hit moment (.60 s) are unchanged. Standing, Walking, Jog, Sprint, Running and Fidget still have their former bytes.
- `work/claude/donors/` holds the clips the new ones were taken from. Their names stay out of tracked files.

Open after STOP A
1. STOP B: UVs (`claude_shared/uv_atlas.py`, body and head apart, hair and all alpha parts on the body sheet, lining at half scale or less), bake from `work/claude/high.npz`, at least 28 pictures of one part and one view, projection without flat colour and grain, tiers, game pictures of the near model, comparison with the Claude models. `claude/weave_loss.py` after the projection and after the grade.
2. Far levels and shadows: only outlines so far, built last, after the final review of the near model.
3. Bands of `limbs.txt` over 10 %: front 1,685 mm -12 % (the sprite number includes the ear), 563 to 703 mm +14 to +53 % (sleeve ends; the tool counts them without their cut edge); three-quarter 984 to 773 mm -11 to -16 %; side 1,334 mm -13 %, 1,194 to 984 mm and 843 to 773 mm +10 to +14 % (sleeve and hand held a little further forward).
4. Eye sockets smaller and rounder than in the sprite; upper sleeves smooth at the back; crease at the right armpit of the corpse.
5. Attack with the look turned 45 degrees to the side and 25 down: chin 8.2 mm in the collar at frame 7.

## S6 · STOP B3 on 26 December (before the Claude round)

Start with `review/stopB3/REPORT.md`, `head_1m.jpg` and `day.png` in the same folder. The ready pair and actor proposal match `ready/sha256.txt`. Only `Head_BaseColor` changed. `proof.txt` verifies every other binary payload and the GLB metadata. The GLB check passed. The side mean remains 140/144/132.

The neck side of the jaw seam is on the frozen body map. S6 blends the head into that colour. A tiny pale spot on the tendon remains at high magnification. The old S5 pair, actor proposal, manifest and original colour PNG are preserved in `work/s6/`. Follow the S6 section of the README for reproduction. The private game mirror was removed after capture. Nothing was installed or staged.

## S5 · STOP B2 on 26 December (historical)

Review `review/stopB2/REPORT.md` first. The ten requested boards and all verification logs are alongside it. Inspect the front and rear of `sprite.jpg`, both wrist strips at Attack 8–18, `hair_Death.jpg` at 33–37 and the last row of `switch.jpg`. The colour table includes both the lead's figures and fixed-box repeat measurements on S4 and S5. Median saturation at the front fell from .208 to .109. Side luma moved from 111 to 153 and hem luma from 45 to 94.

Use the S5 rebuild section in `README.md`. Keep `work/s5/` for the verified S4 pair and proposed actor patch. `export/` is the frozen S4 source for the UV layouts. `scripts/retouch.py` applies only allowed lock and rim offsets. The first placement caught a lock below the floor, then the all-key test caught a small gap in Death 37. The final placement turns each rigid pair inward and seats the right root more deeply. `strands.txt` verifies all 3,312 contact tests, minimum clearance 4.8315 mm. `frozen.txt` records the S4 equality checks. `work/wight_s5.blend` is the inspection scene reimported from the final pair.

The final pair, unchanged nine-line actor proposal and verified manifest are in `ready/`. `review/stopB2/receipt.txt` checks the frozen inputs, actor proposal, cooked source hashes and 106 private screenshots. The temporary game mirror was removed. The installed models and actor rows are unchanged.

The LOD3 face is still coarse when enlarged. The 24 existing adjacent-level colour warnings, sparse throat and finger samples and transient gap at the nape in profile are recorded in the report. The accepted motion, triangle counts, UVs and index buffers remain unchanged. No Meshy or new image generation was needed. No install or Git write.

## S4 · STOP B on 26 December (historical)

**Wait for the lead's review.** Start at `review/stopB/REPORT4.md` and the S4 section in `README.md`. The shape boards are `review/stopB/a4_hair.png` and `a4_head.png`. Final pictures and tables are under `review/stopB/final/`. Look first at `sprite.jpg`, `head_1m.jpg`, `hair_Death.jpg` frames 32–35, `visibility.jpg`, `switch.jpg`, `day.jpg`, `dungeon.jpg` and `game_fight.jpg`.

`ready/` contains the two checked source GLBs, a nine-line binding change and `sha256.txt`. The body has 11,944 / 3,908 / 1,578 / 898 triangles, the shadows 1,189 / 986 / 579 / 329 and the dagger 354 / 176 / 88 / 42. There are ten actions and 85 joints. The package checksums match the files used for private captures. The patch was applied only to a scratch copy and verified against the private mount. No install or Git write. No Meshy calls. The mirror was removed after the screenshots. `scripts/final_game.sh` recreates it through the wrapper documented in the README.

The bend limits pass. The remaining daylight occurs during the fall. The last levels simplify the face, hands and hair, with a higher colour change than the installed switches. The official hole counts are all zero. The double precision follow-up confirms a few subpixel samples on the lower throat at LOD1 and fingers at LOD3. The detailed findings are in the report. The regular wax probe misses green skin, so check `final/skin.txt` as well.

Keep `work/frozen/`, `work/s4/`, `work/wight_s4.blend`, `work/sculpt.blend`, `textures/` and the clay pair in `export/`. Keep the old Rise of Baa weapon bindings and the lead's `work/film/lead/` untouched. Earlier notes below are historical.

## S3 · stopped before UV freeze on 26 December

Point 3 of `lead_briefs/S3.md` is still open. Start at `review/stopB/REPORT.md`, `nape.jpg` and `a3_head.png`. The standing nape bridges from the skull to the collar. The nearest point sampled on the complete cross-section at Standing 57 was 31.055 mm from the body, above 20 mm. The profile of the tips swings 36.21° in Sprint and 51.43° during the dive. Relative to the moving upper back, the Sprint change is only 7.714°. The gap independently requires the stop. Read `nape_detail.txt` as well as `a3.txt`. The latter samples the rings and misses the bridge.

The current GLBs in `export/` and both `work/wight.blend` and `work/sculpt.blend` are the S3 clay pair. All six requested boards, the ten film strips and the gate logs are in `review/stopB/`. The cowl through both turned cuffs is one closed surface. The two wrists and six hanging strips stay attached. The dagger and active bindings are unchanged in the game. The official four visibility counts are zero. `coverage.txt` lists five isolated extra raster samples on lining, throat or wrap. See README for the build and the two checks of the hair.

No UVs, painting, Meshy spend, actor patch, game capture, ready package, installation or Git writes. Keep `work/film/lead/` untouched. Wait for the lead's next brief. The following A2 text is historical.

## STOP A2

S2 implements the 16 points in the lead message. The review starts at `review/stopA2/REPORT.md` with the open visual issues, motion tables, gate logs and full paths. Compare the native, installed and revised Wight on `comparison.jpg`. Use `head_before_after.jpg`, `shoulders_before_after.jpg`, `detailed.png`, `clip_Death.jpg` and `attack.mp4` in the same folder. The historical S1 evidence remains in `review/stopA/`.

The current clay exports are `export/mm7_m430.glb` and `export/mm7_m430_dagger_astra.glb`. Inspect the combined rig in `work/wight.blend`. It opens on Attack with frame 18 marked. The detailed and reduced pair is in `work/sculpt.blend`. Reduced starts hidden. Each surface has a Bind basis and a Standing key. Preserve the lead’s session files and the private donor key map. The S2 reproduction commands and donor choices are in README.

The cowl, hands and chest through crown each form a single closed skin. All 414 contact poses, 3,312 strip attachments, 1,352 look samples and 21,252,822 rays passed. Both Standard and MAW pass for the active mapping and spare run. The checker calls out nine small material patches. The wax probe found no embedded textures. Check the forearm reach and lifted hair in profile, cuff volume on the corpse and fast skirt pull during the dive. The head rests 1.07 mm above ground and the cord tips come within 0.7 mm of the cloth.

Hand speed is 7.8 head heights/s. Proposed strike at 0.600 s with 1.20× wind-up reaches the native 0.500 s mark. Current bindings use 0.862 s and the old shared knife. The lead still needs to judge a full-body attack against the upper-body mask. Keep the existing knife for Rise of Baa.

Stopped for lead review before UV freeze. No paint, game run, actor edits, ready package, installation or Git writes.
