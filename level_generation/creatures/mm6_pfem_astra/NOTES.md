# New Sorpigal • PeasantF1

Astra, 18 December 2026. The review export is `export/mm6_pfem_astra.glb`. The packed master
`work/pfem_astra.blend` uses the two Meshy-7 draws. The accepted temple removal, frozen UVs and
settled skirt are intact. See `review/STAGE4_REPORT.md` and the lead review fixes at the end of
`review/STAGE3_REPORT.md`. Earlier versions are in `work/stage1/`, `work/stage1b/`, `work/stage2/`
and `work/stage3/`. The lead's accepted export and its earlier review records are in `work/before_light/`.
The current file is a distance-level revision for review. See `review/LIGHT_LODS_REPORT.md`. This project has no installation step.

The editable A-pose in `work/model.blend` faces −Y with Z up and its origin between the feet.
I drew the facial sections and landmarks from the HD busts, with concentric loops around each eye
and both lips sharing a closed central edge. The exposed eye surfaces terminate at the lid margins.
The headband, centre part, nape and plait continue the head surface. The temples sweep back above
the ears. The earlier geometry and paint are archived in `work/stage3_before_curls/`.
The crown and sides have curved cosine ridges with nominal peak-to-trough relief of 5.44 and 5.14 mm
before smoothing. The band rises about 2.7 mm at the centre of its cross-section. The braid is one
surface tracing the lobes of the three strands. I constrained adjacent triangle angles with
`fairing.py` and kept the same diagonals through skinning and UVs. The hands branch from
the wrist loft through the thumb web and four finger bases. Each digit has its own joint rings.

I built only the visible figure. The square neckline, vest, sleeves and cuffs meet the exposed skin
along common edges. The bodice contracts at both belt edges. The clasp bridges into the leather.
The lining turns up from the hem and joins the calves below the knees.
The model and rig use named material regions. The textured master has a face attribute `part`
and a comma-separated key `parts` on the mesh. Its first material slot takes `pfem_a`, `pfem_b` or
`pfem_c` and the second stays `pfem_head`.
I checked the A/B/C sprite records at byte 50 in MM6's dsft.bin and found 786, 787 and 788.

## Lighter distance levels · 18 December 2026

The current GLB has 11,476 / 5,200 / 2,400 / 1,250 triangles. Each shadow has the same count
as its colour mesh. LOD0, its shadow, the rig, clips and full-size paint are byte-identical to
`work/before_light/mm6_pfem_astra.glb`. The worst posed outline changes from LOD0 at the switches
are 0.447%, 1.373% and 3.328%. The lower trials cut through the hand clasp, sleeves or lining,
or left too little shape for the shoes and shadow. The new meshes preserve the floor contacts
and keep both hands distinct at 180 px. All four levels passed the eight-clip contact check.

To reproduce this export, run `bash level_generation/creatures/mm6_pfem_astra/scripts/stage6.sh`
from the repository root with the archived source and the existing bind, pose and texture files.
The script compiles the intersection test, reduces each level directly from LOD0, insets the
shadow meshes and transfers the far maps. It then renders, checks the candidate, writes the
review export and checks the viewer. Use `contacts gate check review` as arguments to repeat just
the final checks and viewer build from `work/light/final/`. The older Stage 4 build below
recreates the earlier levels and would overwrite this review export. Run stage6 last.

## Replay

Run `bash level_generation/creatures/mm6_pfem_astra/scripts/rebuild.sh` from the repository root.
It runs the eight Cycles batches for the model, rig, gates, clay review, saved Meshy paint, export and viewer checks.
Use `stage2` for the rig and animation checks from the current `work/model.blend`, surface and digit rings.
Use `stage3` for the frozen UV check, AO, processing of downloaded maps, material setup, re-open checks and lit review.
Use `stage4` to build the runtime GLB, LODs, audits and browser review from the packed master and matching maps.
With frozen UVs, the build reuses `work/sculpt_mm.npy` to preserve the original vertex coordinates
through smoothing and reduction. The paint scripts use the saved layouts and static uploads. They never submit jobs or spend credits.
The chain uses the Blender snap, repository memory guard, system Python with Pillow, NumPy and SciPy,
the local animation libraries and g++ for the review rasterizer. Stage 4 also uses the shared glTF and LOD repair environments, ImageMagick, Node and Chrome.
The `gate`, `bust` and `hands` preview modes work in `work/quick/`. For a model-only rebuild,
run `batch1` through `batch8` in order. The first saves the A-pose and the last evaluates all views.
The `before_1c` and `before_s2` pictures are snapshots from the Stage 2 archive.

The finger test cuts each proximal ring in a temporary adjacency graph. Each of the ten tips must
belong to a different small connected component. The matching close-ups show the entire digits.
The mesh checks use Blender's evaluated triangles, edge incidence, shell volumes and a BVH for
intersections. Silhouette and landmark results come from the full-size renders and the geometry
of those same cameras. The head checks before tailoring are in `review/nocurls_gate.json`. The lead allows up to 13,000 triangles for this revision.
The weighted master is below 12,000 triangles. I measure the research guide's body symmetry without
the alternating plait. The JSON also includes all vertices for comparison with the old gate.

The rows with absolute width error above 3% are listed here in master pixels. See `rows` in the
gate file for all 24 width samples per view, including the thin crown and toe rows.

| View | Rows |
|---|---|
| Front | 32, 225, 290, 354, 483, 612, 805, 1385, 1514 |
| Back | 52, 115, 177, 240, 303, 365, 491, 804, 1368, 1430, 1493 |
| Left | 47, 174, 300, 364, 427, 553, 680, 743, 807, 1376, 1440, 1503 |
| Right | 37, 230, 294, 359, 423, 487, 552, 616, 745, 1195, 1260, 1453, 1517 |

## Motion choices before rigging

I compared 18 clips on their original joint trees and on a volume proxy with Astra's shoulder span, limb
lengths and skirt flare. See the pairs in `review/G1_candidates_1.png` through `G1_candidates_3.png`.
The original MM9 GLB has a hair mesh and a dummy triangle. The joint drawing includes the skirt chains.
The 140 speed value in all three monster_data rows (595–597) is below the run threshold of about 248
at the current binding scale. The walk is the everyday gait.

- Standing uses the quiet 2.5 s breath of MM9 stand1. RelaxIdle bends the knees and spreads the feet.
  The source hands hang wide. I placed the left hand over the right, as in 05 and pfemsta0.
- Walking uses Walk with reduced shoulder spread. RelaxWalkFemale crosses the feet and Female2 takes
  over two seconds with a large lateral sway. MM9 has the more purposeful foot roll.
- Running keeps the MM9 heel recovery and bent elbows. The revised 22-frame cycle samples
  the whole source motion. A periodic ankle track extends the step and carries the supporting
  foot backwards through the loop boundary. See the gait check in `review/STAGE4_REPORT.md`.
- Fidget uses Fidget4's short head dip and raised left arm. Fidget3 is a broader conversation gesture
  and Yawn opens both arms too far. Keep the accent near the face.
- Attack uses a hand-authored right-arm sweep. Conv2 has a useful open reach but a long talk lead-in,
  Conv1 uses both arms, and RelaxTalk3 starts with both hands already raised. Keep the native
  pfematc0–d0 turn and use the palm as requested. Astra reaches full extension at 0.500 s, frame 15.
- Hit takes the first recoil from Wince1 with a short return. Wince2 takes a step and cowerstart
  turns into a held guard. Both winces exceed the hit window unedited.
- Death takes Die1's backward fall timing and a shorter slide with a bent-knee catch. Die2 folds the legs
  under the bell and RelaxFall stays airborne. Dead holds the final floor pose.

## Reviewing the master

`work/pfem_astra.blend` opens at frame 0 in the bind pose. With Astra selected, pick a named
action in the Action Editor. Set playback to the frame range in the report. The loops include their
closing keys. The Attack action carries the `impact` marker on frame 15 and the property `impact_s`.
Reopening the saved file and switching actions reproduced the measured first, middle and last poses
to within 0.002 mm. The final check covers all 622 samples in the textured file. All 103 bones deform
one 5,738-vertex mesh. Its 11,476 triangles include all 2,892 facial triangles and 890 per hand.

I used the authored joint locations, digital ring centres and the source skeleton registered at the hips
for G3. MM9 parents its calves straight to the pelvis. I fitted thighs inside the skirt and solved each leg
towards the moving ankle. I copied world rotations through the fitted source frames and levelled the
stand1 reference. The arm reach, finger curls, knee bend, planted tracks and torso accents are edited.
The resulting actions use linear keys in the armature's local bone frames at 30 fps.

The belt and buckle follow the pelvis. The sleeve boundary stays intact during reduction, and the cuffs
follow the upper arms. The forearm helper takes 60% of the wrist roll with a 15–85% ramp. Each of the
56 skirt strips keeps its angular position through the hem bands. The upper strips share thigh motion
and eight three-bone chains move the skirt. The lining blends back to the calves during the fall.
I kept the accepted fall. Extra joints along the side folds and hem let the front drop down over the
shoes and meet the floor in Dead. The lower band stretches during the fall. The nine 1.55 m cameras in
`scripts/hem.py` see zero pixels of lining or calf cuts, including at the two oblique angles.
A four-bone chain trails the head with small baked offsets. I adjusted the plait swing and inner sleeve
weights to keep the new silhouette clear in motion. The contact audit checks the whole mesh without
any exceptions for hair.

The half-frame tests read Blender modifier output on the reduced mesh. For hand containment the
audit closes the wrist cuts and takes majority parity from three ray directions. It also checks
nonadjacent triangle pairs and signed leg distances to the robe. The 14 mm sole probe is a contact diagnostic.
For both binding strides, `gate4.py` applies `stride_audit.measure` to the export, including all visible
foot-dominated vertices inside the house contact band in consecutive samples. The independent
foot-joint estimate must agree within 12%. The 48 Hz rotation check resamples world keys on the head, upper arms, forearms,
hands and feet. I used the larger of 1.5 times the source peak and the source peak plus 2° as a
review threshold for each clip's step and change in step. The per-bone values are in `review/gate_s2.json`.

`scripts/review.py` draws the evaluated Blender vertices with the bind triangles, smooth normals and
grey region values at double resolution. The contact strips use a 1.55 m camera height. The close-ups
show the clasp and sleeves. The Standing comparison uses the lower camera angle in HD 05. The
60-frame WebP decodes pixel-for-pixel to the five full-size inspection sheets in `work/turn0.png`
through `work/turn4.png`. See the report for remaining differences in the clay.

## Stage 3 inputs and checks

I used `scripts/atlas.py` once per set in Blender on the reduced bind, then `scripts/static.py` for
neutral uploads. The head includes ears, eyes, hair, ties, braid and the band. Each set occludes the other
in the 72-view seam pass. PartUV at 1.25, six seam rounds and Sparrow packing gave 27 body and 50 head
charts with a 2 px margin and no fallback. Deleting the four strands retired 40 head charts and
left 10 at the same coordinates. The layouts in `work/body_uv.npz` and `work/head_uv.npz`
contain the triangle numbers, Blender UVs, positions, tags and indexed weights. `freeze.py` checks
the original upload against `bound.npz` and applies the same UVs to the tailored rig, then saves `work/uv.blend` and separates bake targets.
`uv_check.py` calls the house `texture_quality.py` on the actual neutral GLBs and again on static
probes with the finished base colours. Both runs agree. These probes are for UV tests only.

## Meshy paint

After the plan upgrade I claimed `mm6:pfem_astra` as `astra` with budget 60 and used
`tools/run_creature_meshy.sh` to submit the two unchanged requests. The first draws cost 10 credits
each. Keep `meshy/body_curlfree/`, `meshy/head_curlfree/` and the download records in
`creature_3d_progress.json`. The two earlier rejections cost zero. The packed local paint study
and its sources are archived separately in `work/local_fallback/`.

`scripts/paint.py` checks the returned GLB UVs against the uploads and checks download hashes.
It uses the frozen upload coordinates and both 4K Meshy base colours. The head pass cleans the temple
wisps and ear edges, adjusts the irises, lids and brows, blends the jaw colour and defines the braid
crossings. The body pass unifies exposed skin over fine Meshy detail, restores nail beds and creases,
and uses the cloth seams to correct colour spill at the neckline and around the two stripes.
Each colour gets one Lanczos reduction to 2K body or 1K head. Both AO bakes include the other
set at 35 mm. `finish.sh` grades with AO strength 0.50, local contrast 0.20, contrast 1.045 and
saturation 1.06, then fills gutters on all seven images.

The 4K normals measured −0.9956 and −0.9964 with `normal_map_convention.measure`. I flipped green,
attenuated the relief by material and normalised the 1K normals. The 1K ORM maps have class-based
specular red and roughness green with detail from the returned roughness. Metallic blue stays zero.

The 1K mask separates the bodice (red) and both hem bands (green). `scripts/tier_ramps.py` found
169,279 changed pixels across 59 matched sprite triples. The 16 bodice stops sample ranks 0.09–0.40
of the native palette with frequency smoothing and 1.40× albedo. A has a warm adjustment before
linearisation. The 786 bands use 10,420 lower-skirt samples with median RGB 56/70/40. B and C retain
their bodice ramps on the bands, giving 90/53/43 and 49/81/87. See `review/maps.json`,
`review/palettes.json` and `review/lit_distance.png`.

## Changes after paint review

The fitted mesh keeps the head vertices and all UV corners. The neck tapers to 92.5 mm and the
eight hem rings follow a common arc. The original static uploads remain the Meshy reference.
`scripts/static.py` writes separate fitted probes for the texture checks. The jaw blend runs after
AO and grading, before gutter fill. I softened the brow shading, lifted the copper shadows, reshaped
the leather highlights and reduced the contrast of finger creases. The new grasp uses an inward
wrist arc and individual finger flexion. The five pad edges clear the back of the other hand by
0.225–0.352 mm. `review/gate_s2.json` records the revised animation checks.

## Runtime review

`scripts/build_runtime.sh` uses sampled Blender actions and embeds the seven final PNGs. The GLB is
in metres, Y up, facing +Z. One mesh node has two colour primitives, body and head. A separate 1K
head is part of this brief. The 2K body colour and 1K auxiliary maps need different atlas transforms
if joined to the head, so the single-layout head merge does not apply. This costs a second colour
draw. Shadow levels each have one primitive. The head shares one material across all three variants
at each level. Only the browser copies bake each tier into its own base colour.

The working binding in `work/scratch_bindings.json` is for the floor audit. Standing is 1.661291 m.
The 253 px native frame at scale 0.699997 gives 106.6034 world units per metre. The tested offset
is zero. Use `Walking` with 1.2003 m stride, `Running` with 1.5961 m, `Attack` with 0.500 s impact
for both attack roles, `Death` and `Dead` for the fall and remains. The other roles are `Standing`,
`Fidget` and `Hit`. Look joints are `Neck` and `Head`, with `Ribs` as the upper-body root.
The scratch yaw and look settings still need a game check if installation is approved.

The review page is `review/viewer/index.html`. Serve the repository root over HTTP for its shared
three.js imports and native sprite views. On the usual repository server the path is
`/level_generation/creatures/mm6_pfem_astra/review/viewer/`. Pick a tier, clip and view, or step
through 30 fps keys and 60 Hz samples. `scripts/check_review.py` uses a temporary loopback server
and the project’s review wrapper. The saved URL in `review/viewer_check.json` records that test only.
The model selector includes all three colours at LOD0–3. Earlier LOD0 shots and playback
are in `review/shots/` and `review/playback/`. In `review/lods/`, the `light_final_*` sheets
pair the installed level on the left with its replacement on the right. The `switch_*` sheets
compare adjacent levels of the current file. See `light_clips.png` for the fall and remains
and `light_tiers.png` for all three colours.

Remaining differences include angular shading near an inner brow, more open lower fingers,
squarer shoes, a broader plait without a rear ribbon knot and some stretching of the bottom band
over the shoes in Dead. The two far levels simplify fingers and facial detail. Head coverage stays
at 64.2% with the removed charts vacant. See `review/STAGE4_REPORT.md` for runtime measurements.
