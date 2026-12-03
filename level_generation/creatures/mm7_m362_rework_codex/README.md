# MM7 Human2 male townsfolk on MM9 PeasantMale

Installed A1 rollout for the nine Human2 male descriptors, IDs 367–375. The interactive comparison opens on the revised walk. The phase-locked movie shows the December 2 baseline on the left and the installed revision on the right, with both boots in frame. [Compare viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m362_rework_codex/review/installed/viewer/?role=walking&view=three-quarter#mm7_m362) · [Walk at normal speed](review/motion/walk-phase-locked.mp4) · [Eight phases](review/motion/walk-eighths.jpg) · [Review report](review/report.md)

## Compare the nine skins

Each row covers one native descriptor family. Within each family the palette suffix advances from A through C. The game photographs use the same camera and actor marks in both builds. Indoor families each have their own game session. Outdoor tours park the map’s roaming villagers before spawning the three subjects. Indoor and outdoor sheets pair the baseline and reviewed groups in Standing, Walking, both bound attack roles and Hit.

| Family | IDs and palettes | Face, chest and body | Walking, aliases and Hit | Indoor game | Outdoor game |
|---|---|---|---|---|---|
| MaleA | 367–369 · 363–365 | [Looks A](review/sheets/looks-367.jpg) | [Poses A](review/sheets/gaits-367.jpg) | [Indoor A](review/sheets/in-367.jpg) | [Outdoor A](review/sheets/out-367.jpg) |
| MaleB | 370–372 · 366–368 | [Looks B](review/sheets/looks-370.jpg) | [Poses B](review/sheets/gaits-370.jpg) | [Indoor B](review/sheets/in-370.jpg) | [Outdoor B](review/sheets/out-370.jpg) |
| MaleC | 373–375 · 369–371 | [Looks C](review/sheets/looks-373.jpg) | [Poses C](review/sheets/gaits-373.jpg) | [Indoor C](review/sheets/in-373.jpg) | [Outdoor C](review/sheets/out-373.jpg) |

The boot, belt, fidget, jog and falling poses use AA, BB and CC. The outdoor LOD comparisons hold the camera fixed across four forced levels. The separate distance run uses normal LOD selection at 290, 720 and 1,800 game units. [Hands, boots and reactions](review/sheets/hands-boots-reactions.jpg) · [Forced LODs](review/sheets/game-lods.jpg) · [Nine actors at three distances](review/sheets/game-distance.jpg) · [Full game captures and tours](review/game/)

## Model and binding

The source is the verified November model, including its painted face, five-finger hands, turned cuffs, puffed sleeves, shoulder rolls, pants and hair. The original belt furniture and sheathed left rapier rotate together on a fitted hanger. The mirrored MM9 PeasantMale hierarchy uses the man's own joint positions and finger chains. Neck and head look around independently of the upper arms. The geometry, vertex weights, UVs, winding, palette ramps and twelve embedded images are preserved across the four colour and four shadow meshes. Only the weapon's rigid joint assignment changes. [Installed backup and hashes](work/before_rework/) · [Fitted source](export/mm7_m362.glb) · [Private cooked model](work/cooked/worlds/mm7/models/mm7_m362.glb) · [Appearance proof](review/gates/appearance.json)

The nine MM7 bindings keep scale 91.3, the original yaw and skins m362_aa through m362_cc. The only binding changes are the two measured strides and fitted upper-body and look nodes. Both attack roles play Walking, cast plays Standing, and run plays Jog. Xeen street villagers inherit these MM7 descriptors. [Binding fragment](integration/mm7_actors.yml) · [Source and cook receipt](review/receipt.json)

## Motion and timing

Mirrored walk3 uses uniform source phase, hemisphere-aligned quaternions, 48 intervals and an exact loop closure. The stance solve follows the supporting boot and the fitted knee plane. Jog uses the donor run. The two independent-clock movies place the December 2 baseline, mirrored MM9 donor and installed revision alongside one another. Each MM7 build uses its own bound stride at the measured speed. The grey donor mesh plays at authored speed. The viewer raises its native origin to put its standing soles on the shared floor. [Walk comparison](review/motion/walk-real-speeds.mp4) · [Jog comparison](review/motion/jog-real-speeds.mp4) · [Donor viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m362_rework_codex/review/installed/viewer/?role=walking#donor)

The phase-locked movie aligns corresponding stance feet and plays both models on the candidate clock. The independent-clock walk shows their original difference in cadence.

The local groups m363w–m371w each use eight frames held 125 ms apiece. Walking lasts 1.000 s, Jog 0.720 s, Hit 0.750 s, Fidget 1.250 s and Death 0.625 s. Standing holds a three-second neutral loop and Dead holds the final falling pose for one second. The timing file separates scaled donor events from measured sole contacts. [Native frames](review/motion/native-walk.jpg) · [Clip and event times](integration/timings.json) · [Runtime traces](review/gates/trace/summary.json) · [Gait contracts](review/gates/gait.log)

## Measurements

| Measurement | December 2 baseline | Installed revision |
|---|---:|---:|
| Lowest surface in Standing | −13.06 to −12.93 mm | 0.00 mm |
| Lowest surface in Walking | −15.66 to +14.64 mm | −0.46 to +0.90 mm |
| Walking upper-face vertical travel | 77.93 mm | 27.17 mm |
| Walking forefoot stance drift, left / right | 19.67 / 33.72 mm | 7.53 / 5.79 mm |
| Jog forefoot stance drift, left / right | 14.04 / 33.35 mm | 8.24 / 5.61 mm |
| Worst regional deformation beyond Standing | Fidget hand 9.7% | Jog leg 4.7% |
| Walking against the attack reference | 0.54 | 0.42 |
| Atlas occupancy / fragment area | 60.5% / 0.9% | 60.5% / 0.9% |

The private cook contributes 577 idle, 513 walk and 515 jog samples, including every stored key. Walking knee flexion spans 28–74° left and 23–79° right. The jog has a 75 mm flight phase. The deepest sampled boot penetration is 0.89 mm in Jog. The independent head-look test moves an eye vertex by 140 mm while the hands, cuffs, boots and rapier stay fixed.

All seven clips have zero hand penetration and zero tested triangle crossings. The stock signed-side probe reports up to 56.4 mm on the right forearm in Walking. Its sampled sleeve point is 58.5 mm outside the closest garment shell. The corresponding Fidget point is 59.0 mm outside. The independent shell test uses triangle intersection, bidirectional surface distances and winding at the flagged points. The all-clip minima are 14.3 mm for left hand to weapon and 8.7 mm for sheath to leg. [Stock arm probe](review/gates/arms.log) · [Flagged vertices and physical distances](review/gates/arm-surfaces.json) · [Garment and weapon surface pairs](review/gates/clearance.json)

The private engine accepted all 276 MM7 descriptors and all 342 Xeen descriptors. The MM6–MM8 actor-binding regression passed 647 descriptors on 185 models. The viewer completed 72 switches across all nine looks with zero console errors. The receipt pins the source, desktop cook, nine-row fragment and 210 review images and videos. [SHA-256 receipt](review/receipt.json)

## Evidence and reproduction

[Skinned floor, head, knees and stance drift](review/gates/dense.json) · [Contact phases and head acceleration](review/motion/contact-timing.json) · [Cyclic joint measurements](review/motion/temporal.json) · [Exact garment and weapon clearances](review/gates/clearance.json) · [Arm and hand measurements](review/gates/arms.log) · [Shoulder jitter](review/gates/jitter.log) · [Winding](review/gates/winding.log) · [Face seams](review/gates/face.log) · [Atlas](review/gates/texture.log) · [LOD switch scores](review/gates/lods.tsv) · [Viewer check](review/gates/viewer.json) · [MM7 validator](review/gates/validator.log) · [Xeen validator](review/gates/xeen-validator.log) · [Actor regression](review/gates/regression.log)

The model reuses the five approved HD references and head set, the reduced Smart Topology mesh, and the November body and head paint with the clean-shaven undershirt correction. The earlier body and head retexture cost 20 Meshy credits. This rollout spent **0 of its 35 Meshy credits**. [Design references](review/design.jpg) · [Original creature](../mm7_m362_claude/README.md) · [Reduced source](../mm7_m362_reduce_claude/README.md) · [Texture revision](../mm7_m362_texpass_claude/README.md)

From this project, run `scripts/run.sh 4 scripts/build.sh`, followed by `scripts/run.sh 4 python3 scripts/stage.py` and `scripts/run.sh 4 python3 scripts/view.py`. The stage script uses a project-local source, desktop cook, mount and binding fragment. The signed private review remains archived in this project.


## Installed verification

The installed source and desktop cook match the reviewed files byte for byte, including all 12 external textures. The install changed four binding fields on each of the nine MM7 descriptors. Their civilian melee and ranged roles still play Walking. [Installation receipt](review/installed/receipt.json) · [Installed rows](review/installed/installed-rows.yml)

All nine live floor and Standard/MAW gait checks passed. The measured walk and jog strides are 1.5518 and 2.3081 m. MM7 accepted 276 descriptors and Xeen accepted 342. The shared regression passed 647 descriptors on 185 models. The Xeen generator found zero differences or stale outputs. [Floor, gait and stride](review/installed/installed.json) · [Test logs](review/installed/verification.log)

The installed game captures show all nine skins on Emerald Island and the existing Vertigo street villagers using rows 371 and 368. The live-source viewer passed all 72 tier and clip selections. [Emerald Island captures](review/installed/mm7/) · [Vertigo villagers](review/installed/xeen/vertigo-371-368-standing.png) · [Viewer check](review/installed/viewer.json)
