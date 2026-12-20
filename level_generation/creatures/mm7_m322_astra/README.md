# A06 · MM7 elven woman with staff

One body for 331–339 with the original crooked staff in the left hand on Sword.
Astra session `01a28d7e-e7fa-7251-944c-cb091ed8c349`. Resume this session only, through claude_shared/codex_slot.sh.
Project identity mm7:m322. See creature_3d_progress.json for selected inputs and the 60-credit cap.

| Step | State | Evidence |
|---|---|---|
| Baseline | Captured 117 images, nine looks | review/ingame/before_* with VSync on |
| Masters | Five body and four head views verified. The profile faces right. | references_hd/, review/inputs/native.png |
| Motion choice | MM9 female commoner FHP, Wince2 recoil and Die1 backward fall | review/inputs/donor.png, BRIEF.md |
| Model | 11,974 triangles, reviewed | review/STAGE1_REPORT.md, lead_briefs/LEAD_REVIEW_S1.md |
| Rig and seven clips | Approved after deeper finger wrap and grounded fall, 58 joints | review/STAGE2_REPORT.md, review/s2/ |
| UVs and paint | 72.2% and 74.9% packed. Two successful jobs, 20 credits spent | review/STAGE3_REPORT.md, review/s3/ |
| Private LOD0 check | All nine in game, warm skin and darken some crowns | review/ingame/s3_*, lead_briefs/LEAD_REVIEW_S3.md |
| Paint corrections, LODs, viewer | Approved, 11,974 / 4500 / 1900 / 1000 and matching shadows, 280 viewer checks | review/STAGE4_REPORT.md, lead_briefs/LEAD_REVIEW_S4.md |
| Install | Installed mm7_m322.glb, updated both strides on 9 base and 9 infected rows | work/before_install/, export/mm7_m322_astra.glb |
| Runtime review | All nine variants, four levels, head turns and movement reviewed | review/ingame/, review/sprite_comparison.png |
| Actor validation | 1382 base descriptors, 1645 with Rise of Baa, none refused | review/validation/all_worlds.log, layer.log |
| Regression | Focused 647 passed. Full suite 191 passed, 2 failures outside this model | review/validation/binding.log, actors.log |
| User review | Requested less clay-like skin and hair | lead_briefs/LEAD_REVIEW_S4_PAINT.md |
| Stage 5 | Skin and hair revision installed, user flagged a shadow above the lip | review/s5/portraits.png, review/s5/hair_grip.png |
| Stage 6 | Upper lip corrected and installed | review/s6/faces.png, review/s6/lips.png |
| Stage 7 | Jaw and facial shading corrected and installed, pending user review | review/s7/game/faces.png, review/s7/game/ears.png |

## Current installation · stage 7

The user marked a ledge below one ear and asked for a symmetry check. Both sides had the same
geometry. The lighting difference was painted into the face. The same Astra session adjusted the
contour under both ears and the shading around the eyes, nose and mouth. No additional credits.
See `review/s7/REVIEW.md` and `NOTES.md`. The PID file was `astra_s7.pid`. The stage 6 backup
is in `work/original_s6/`.

I previewed the export privately and installed it with `tools/install_model.py`. The runtime file
and 24 texture maps match the preview. The staff, bindings, skin weights and clips are unchanged.
Gait, the focused actor binding case and all-world validation including Rise of Baa passed.
See `review/s7/validation/`. The full regression run below belongs to stage 4.

In `review/s7/game/`, compare stage 6 above and the installed correction below in `faces.png`,
`ears.png`, `light.png` and `white.png`. The flat comparison `balance.png` has the new face on the right.
The values in `balance.json` are mean left and right brightness, absolute difference of those means
and standard deviation of paired differences (0–255). See `heads.png` and `all_nine.png` for all nine
looks, `distances.png` for detail levels and `fight.png` for movement.

## Previous installation · stage 6

The user marked a grey triangle above the upper lip. The same Astra session corrected the skin on each
side of the central groove (last PID file `astra_s6.pid`). The source is `export/mm7_m322_astra.glb`,
the editable rig is `work/m322_astra.blend`, and the backup is `work/original_s5/`. No credits spent.
See `review/s6/REVIEW.md` for offline evidence and `NOTES.md` for replay.

I installed the export with `tools/install_model.py` and matched all 24 runtime maps against the private
preview. Only the three head colour maps changed. The 361 non-image buffers are unchanged.
The top rows of `review/s6/faces.png` and `review/s6/lips.png` show stage 5, with the live correction
below. Same camera, three angles and two lighting directions on 331. The other eight use the same head.
Gait and the focused actor binding case passed. The wider validation below belongs to stage 5.

## Previous installation · stage 5

The user found the original finish too clay-like. The same Astra session completed the offline texture
revision (last PID file `astra_s5.pid`). The lead installed the reviewed source through `tools/install_model.py`.
This pass reused the two 4K Meshy returns and HD references. No additional credits were spent.
The four distance levels share the new skin detail, local highlights, softer roots and more varied locks.
See `review/STAGE5_REPORT.md` and `NOTES.md` for the offline work and replay.

The source is `export/mm7_m322_astra.glb`, the editable file is `work/m322_astra.blend`, and the previous
installation and scripts are backed up in `work/original_s4/`. All 361 non-image buffers are identical.
21 of 24 image payloads changed. Both sets of actor bindings, ramps and the staff are unchanged.
The installed model and all 24 cooked textures match the private preview exactly.

### Stage 5 game review

Use `review/s5/` for the revision. The comparison sheets put the previous textures above the revision.

- `portraits.png` shows front, three-quarter and profile views. `hair_grip.png` shows the back, shoulders and neck.
- `lighting.png` shows the opposite daylight direction, Agar's Laboratory and the Rise of Baa infected 14182.
- `heads.png` shows all nine head turns. `all_nine.png` shows all outfits, with 3, 2, 1 from left to right.
- `before_after.png`, `fight.png` and `distances.png` show the live install. Only group A repeated the fight.
- `ingame/base5` is the matched baseline. `ingame/s5` used the private cook. `ingame/live5` used the installed asset.
- `validation/` has the gait, byte comparison, all-world, scenario and binding results. The full actor suite
  below ran on stage 4. We repeated the focused binding test for this texture-only revision.

The skin is warmer at the cheeks and has visible collarbone and shoulder shading. The ear and hair
silhouette still show the same angular edges at close range. Detailed strands fade at distance.
The user requested the stage 6 upper lip correction.

## Prior installation · stage 4

The lead approved the candidate for installation on 2026-12-19. The user requested the stage 5 paint revision.
The previous stage 4 source is archived in `work/original_s4/mm7_m322.glb`.
The corresponding packed file is `work/original_s4/work/m322_astra.blend`.
The original GLB and the two sets of binding rows are in `work/before_install/`.
The source, cooked model and all 24 referenced textures matched the private preview byte for byte.
See creature_3d_progress.json for paths, hashes and job receipts. Two successful retextures used 20 credits.
Meshy rejected the first body request before creating a task. The unchanged retry succeeded.

Adapted the MM9 female elf commoner FHP chains to fitted legs, fingers and the staff arm. Used stand1, Walk,
run, Fidget4, Wince2 and Die1 with a hold on the last fall frame. Kept the original roles, the 45°/25°
look limits, Sword attachment, scale 99.97 and 175-unit target from 485dfdbb58e. The archived sprites are
shorter. Jog is 23 frames at 30 fps (0.767 s). Walking and Jog now use 1.5367 m and 2.0086 m strides on
331–339 and Rise of Baa's 14182–14190. The scenario retains its Jog melee role and 0.29 s impact.
Only the base civilians were visually tested in game. They flee from the party.

## Stage 4 runtime review

`review/before_after.png`, `review/all_nine.png`, `review/portraits.png`, `review/hair_grip.png` and
`review/fight.png` contain native-resolution crops from the Emerald Island captures. Full frames and tours
are under `review/ingame/`. Variant 1 is on the right, 2 in the centre and 3 on the left.
`review/sprite_comparison.png` shows New Sorpigal and Agar's Laboratory. The sprite captures used the
archived MM7 sprite folder as an extra mount. The main asset tree stayed in 3D mode.
The installed model retains the soft jaw transition, copper hair strands, panel lacing, asymmetric folds
and grip through movement. The stand, head turns, backward fall, remains and fleeing jog read clearly. The nonlethal hit tour
captured damage and flight. Use the half-speed viewer recording to inspect the brief recoil. At forced LOD3 close up, the waist, fingers and lip line simplify. Check this level at 72 px.
Long hair bends at the shoulder on the 60° stress turn, beyond the game's look limit.

| Group | Installed trouser luma | Installed crown luma |
|---|---|---|
| A | 70, 42, 44 | 118, 57, 89 |
| B | 202, 34, 31 | 216, 232, 179 |
| C | 167, 129, 76 | 145, 57, 224 |

Measured with review/inputs/measure.py. Cheek saturation is .27–.30. The chin moved, so the neck
measurement uses y=505–511 on the close shot. It gives .29–.30 saturation.

## Stage 4 regression findings

`review/validation/actors.log` records 191 passes and two failures. The map check loads the MM6–8 actor
manifests and visits maps outside those manifests. Its 107 reports cover 42 MM9, 14 Hesper and 51 Xeen
maps. None concern MM7. The long-distance hostile acquisition check uses monster 184, a Regnan
Crossbowman. Neither failure warrants edits to this elf. There is no separate m322 case in the suite.

