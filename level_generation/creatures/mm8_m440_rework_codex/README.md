# MM8 Ogre Warrior · A8 pilot

**Ready for coordinator and user review, December 3, 2026.** This private pilot fits the MM9 Trellborg club rig to the MM8 Ogre Brawler, Ogre Warrior and Ogre Warleader. They occupy merged rows 31–33 and use native sprite groups m441, m442 and m443. The [candidate source](export/mm8_m440.glb), [private desktop cook](work/stage/cooked/worlds/mm8/models/mm8_m440.glb), [three binding edits](integration/actors.patch) and [original snapshots](work/before_rework/) are local to this project. Meshy spend for the pilot was **0 credits**.

## Review

[Open the before/after viewer](http://127.0.0.1:8912/level_generation/creatures/mm8_m440_rework_codex/review/viewer/). The December 2 installed snapshot is on the left and the candidate is on the right. The tier control switches the whole actor, including its attached club. The view control includes face, grip, free hand, feet and overhead corpse views.

| Matched playback at 24 fps | Game captures | All ten clips from four directions |
|---|---|---|
| [Attack](review/Attack.mp4) · [Walk](review/Walking.mp4) · [Running](review/Running.mp4) · [Jog](review/Jog.mp4) · [Sprint](review/Sprint.mp4) | [Dagger Wound](review/sheets/game-out.jpg) · [Agar’s Laboratory](review/sheets/game-in.jpg) | [Green Brawler](review/sheets/poses-a.jpg) · [Blue Warrior](review/sheets/poses-b.jpg) · [Red Warleader](review/sheets/poses-c.jpg) |
| [Tier details](review/sheets/tiers.jpg) · [Five-digit grips](review/sheets/grips.jpg) · [Corpse](review/shots/a_corpse.png) | Forced LOD 0–3 at [505 units](review/sheets/lod-505.jpg) and [2,500 units](review/sheets/lod-2500.jpg) | [Full-resolution comparisons](review/shots/) · [Uncropped engine screenshots](review/game/) |

The attack movie uses each clip’s actual duration on a shared clock and fixed camera. The Walk movie uses each binding’s Standard Brawler wander rate. Running, Jog and Sprint play at their authored rates. The in-game tours use three bound actors, an outdoor lane on Dagger Wound and a torchlit laboratory. The outdoor comparison hides grass and decoration layers so palm fronds clear the actors at both distances. The [full-scenery capture](review/game/candidate/island-with-foliage.png) shows the original sight line. They play each slot through the engine’s clip override so the identical camera catches all three tiers together. Both attack slots resolve to Attack. The native ogre has no ranged AI attack.

## Identity and rig

The [native attack](../mm8_m440_claude/references_native/a_v0_0_native.png) supplies the high right-hand club, rising left knee and low follow-through. The [native turnarounds](../mm8_m440_claude/references_native/identity_native_3x.png), [approved HD views](../mm8_m440_claude/references_hd/selected_views_review.png), [head](../mm8_m440_claude/references_hd/head_quarter.png) and [club](../mm8_m440_claude/references_hd/club.png) establish the silhouette and material detail. The broad brown body, tusks, black helm with cheek flanges, crossed chest straps, two shoulder spikes, back mail, front apron and coloured wrist wraps use the MM8 mesh and [November paint](../mm8_m440_texpass_claude/README.md). The four original embedded near images and tier material settings pass byte/content checks. Each lower level has new baked maps for its own UVs.

The [native Trellborg ABC](../../../mm9/extracted/MODELS/MODELS/TRELLBORG.abc) has a 32-joint club rig. The fit reads the [handedness-corrected donor conversion](../mm9_trellborg_claude/source/true/trellborg1_true.glb). Its converted right wrist measures +0.598 m in X. The handedness correction places it at −0.598 m, beside the MM8 right wrist at −0.560 m. The [fit](scripts/fit.py) translates and reorients the donor core to the native body, then retains the weighted MM8 five-digit chains and forearm twists. The resulting skin has 57 joints. The donor weapon axis drives the wrist. The original wooden club follows the right-hand Club socket. The closed hand has separately weighted contact surfaces for the palm and every finger. The free fingers animate with the action. [Fitted joint pivots and axes](work/rig-fit.json)

All three bindings use scale 153.013565 for a 229.6-unit actor, yaw −1.570796327 and the original 0.955 s impact in both slots. The upper-body override starts at B_Spine1 to exclude the fitted legs. Head look uses B_Head to spare the shoulder branches under B_Neck. The binding selects Walking, Jog and Sprint with strides of 1.59, 1.81 and 2.12 m. Running remains available at 1.84 m per cycle. [Exact staged rows](integration/mm8_actors.yml)

## Attack

| Same-method measurement | Installed MM8 | Raw Trellborg | Fitted MM8 |
|---|---:|---:|---:|
| Attack ratio relative to 67 MM9 biped clips, target ≥0.90 | 1.184 | 0.968 | 0.996 |
| Worst regional deformation above Standing, target ≤12% | 7.8% Hit, spine | 27.1% Attack, tail group | 11.5% Attack, spine |
| Fraction of body surface moving in Attack | 99.9% | 79.0% | 95.2% |
| Forward/downward club-head speed peak | 0.850 s | 0.333 s | 0.950 s |
| Actual club-head speed at the relevant marker | 7.34 m/s | 26.20 m/s | 11.82 m/s |
| Club-head height at marker · total vertical travel | 0.23 · 1.80 m | 1.89 · 3.01 m | 1.19 · 2.14 m |

The raw marker is 0.333 s. A smooth monotone retime gives the fitted lift and recovery room on either side of the MM8 hit. At 0.955 s the club head travels 9.94 m/s downward and 5.38 m/s forward. The installed club has already passed its low point and is retracting. The older blow moves more of the torso and reaches lower at the marker. The fitted blow earns its place on impact timing and the direction of load, with only 0.5 percentage points of margin on the spine deformation limit.

The body-only comparison uses the same Standing normalization and 30 Hz surface sampler for all three models. Trellborg contributes its actual ABC mesh and seven matching source roles. Its braid falls into the audit’s tail group. A uniformly slowed donor control at 1.45 s scores 0.802. Independent measurements sample the distal 15% of each real club at roughly 60 Hz. The recorded peaks are nearest sampled times. [Body comparison](review/metrics/comparison.json) · [Installed trajectory](review/metrics/before-strike-track.json) · [Raw donor trajectory](review/metrics/donor-strike-track.json) · [Fitted trajectory](review/metrics/candidate-strike-track.json)

## Geometry and paint

| Draw mesh | Installed triangles | Candidate triangles | Switch diagonal | Candidate outline change | Candidate colour difference |
|---|---:|---:|---:|---:|---:|
| Near | 12,678 | 9,888 | — | — | — |
| LOD1 | 7,219 | 4,926 | 450 px | 0.7% | 4.4 |
| LOD2 | 5,032 | 2,439 | 180 px | 4.2% | 13.0 |
| LOD3 | 3,609 | 1,541 | 72 px | 9.4% | 14.1 |

The near mesh saves 22.0%. It sits 888 triangles above the usual clothed-humanoid range, under the 15,000 ceiling. The simplifier reached that count with the face, finger contacts and near UV boundaries protected. The new near atlas covers 55.9%, with 0.5% surface in small fragments, versus 56.2% and 0.1% installed. P90 stretch is 1.17. The three baked levels use 1024, 512 and 256 px maps. Their separate UV layouts cover 46.9%, 37.9% and 29.8% of those maps. The same small-fragment metric rises to 8.3%, 34.2% and 59.2% as resolution falls. The 55% fill and 5% fragment targets apply to the near paint. The distance renders below show what survives the far bakes. No triangle escapes its measured UV chart and the winding check reports zero inverted closed parts. [Atlas audit](review/metrics/texture.json) · [UV audit](review/metrics/uv.json) · [Winding](review/metrics/winding.log)

The far mesh saves 57.3%. At 72 px the installed outline changed only 2.5% and its colour score was 7.0. At forced close range the far replacement has a visibly angular helmet and simpler fingers, shin guards and crossed straps. All three ogres remain identifiable in the normal-distance captures. A 1,319-triangle trial exceeded the far limits at 19.6% outline change and 24.2 colour difference. Restoring those regions brought the final level inside the 13% and 19.5 limits. The 180 px limits are 6% and 16. [Full switch scores](review/metrics/lod-switch.tsv)

## Physical checks

The shared gate runner passed **8,228** checks with 160 informational measurements, 64 inapplicable palm-direction rows and zero unverified rows. The [project profile](gates.json) allows the native outward stance, deep knee bend and wrist and upper-arm roll during the overhead blow. The largest measured foot yaw was 11.72°, signed elbow-plane deviation 18.41°, wrist roll 69.51° and upper-arm roll 101.05°. Maximum joint acceleration was 19,459°/s² during Death, below the shared 20,000°/s² default. [All individual measurements and limits](review/gates/gates.json)

Across ten clips, the greatest finger-to-haft gap was 2.03 mm and the greatest grip penetration was 0.191 mm. The shaft cleared the body in every measured pose. The exact second arm/hand audit checks both sides against body geometry. Maximum floor penetration across the draw and shadow meshes was 0.731 mm. Sprint spent 85.5% of its cycle in shared-gate contact and rose at most 32.6 mm above the floor, within the 40 mm limit. Jog and Running met the configured contact test throughout. [Skinned hands](review/metrics/hands.json) · [Floor](review/metrics/candidate-floor.json)

## Asset identity

| Body/attachment | Captured source SHA-256 | Desktop SHA-256 |
|---|---|---|
| Installed MM8 body | `5fedd0d74c1cf003331648caa1f01c79a3e29747a6cde0de1b6d087bd2d31a8a` | `54e561d31bb05bda63345f4fdf476bd68fa173009459f082532558768e23911c` |
| Fitted pilot body | `3fae047e7768e6dbdf5d197dc1088ed73c915b896916efdd60cf50d9433e9fa4` | `9f00dc49e0d956d8739d467d1b3aaf9b18da36a0875764053dfec3d2d78a5caa` |
| Original MM8 wooden club, both versions | `9be200fe322609cc36f46281a9844c119a4c0c8913cf003edce798cc3e25af47` | `65c09f59b4adc4949f1e838456d3e27b006658834ce74683c9118124ceb26d76` |

The isolated cook contains the pilot body and its 16 textures. The game root adds the original club and its three texture references. The individual hashed game receipts record the loaded camera, map, executable, source, cook, manifest, textures and each saved image. [Installed receipt](work/stage/before.json) · [Candidate receipt](work/stage/candidate.json) · [Rollback snapshots](work/before_rework/hashes.txt)

## Locomotion and floor

| At authored speed, measured on skin | Installed | Raw donor | Candidate |
|---|---:|---:|---:|
| Walk · vertical helmet / pelvis travel | 68 / 68 mm | 83 / 56 mm | 33 / 25 mm |
| Running · vertical helmet / pelvis travel | 82 / 81 mm | 85 / 105 mm | 80 / 82 mm |
| Walk · knee flexion across both legs | 46–105° | 14–86° | 26–100° |
| Running · knee flexion across both legs | 83–152° | 20–108° | 40–119° |
| Walk · maximum planted forward / lateral drift | 199 / 22 mm | 131 / 5 mm | 27 / 2 mm |
| Running · maximum planted forward / lateral drift | 154 / 14 mm | 94 / 10 mm | 33 / 14 mm |
| Jog · maximum planted forward / lateral drift | 13 / 7 mm | — | 22 / 19 mm |
| Sprint · maximum planted forward / lateral drift | 7 / 31 mm | — | 5 / 7 mm |

The independent stance test tracks the centre of each fixed skinned sole patch over consecutive samples within 10 mm of the floor, adding stage travel back in. Contact time can differ between models, especially in the old Jog and Sprint. The candidate improves Walk and Running drift substantially. The separately authored Jog picks up more lateral slip. All three bound stride measurements are trusted, at 1.589, 1.803 and 2.120 m. The fitted Jog and Sprint are adaptations of the donor run. [Installed physical measurements](review/metrics/before-physical.json) · [Raw donor](review/metrics/donor-physical.json) · [Candidate](review/metrics/candidate-physical.json) · [Stride audit](review/metrics/candidate-stride.json)

All four fitted gait loops close within 0.001 mm in the measured head, pelvis, wrist and sole trajectories. The combined velocity change at each join is 0.38, 0.87, 0.87 and 3.22 m/s respectively for Walk, Running, Jog and Sprint. Their 95th-percentile within-cycle changes are 1.10, 2.65, 3.29 and 4.83 m/s. The fitted Running retains the installed helmet bob. Sprint has the most abrupt join in both MM8 versions.

| Gait selected by the engine, tiers A–C | Installed rate | Candidate rate |
|---|---:|---:|
| Standard wander | Walking 1.32–1.46× | Walking 0.97–1.07× |
| Standard chase | Jog 0.98–1.08× | Jog 1.23–1.37× |
| MAW wander | Walking 2.00×, slide factor 1.03–1.07 | Jog 0.97–1.00× |
| MAW chase | Sprint 1.00–1.03× | Sprint 1.17–1.21× |

The candidate has a 1.00 modeled slide factor at every tested Standard and MAW speed. The faster Standard chase cadence is visible in the shorter Jog stride. Actual skinned-sole drift is reported separately above. [Standard rates](review/metrics/candidate-standard.json) · [MAW rates](review/metrics/candidate-maw.json)

Standing lasts 2.00 s, Walking 0.84, Running 0.62, Jog 0.61, Sprint 0.43, Attack 1.45, Hit 0.625, Fidget 1.75, Death 1.30 and Dead 1.00. The native eight-frame attack runs for one second. The fitted clip retains 0.495 s of recovery after the marker. Death ends in the held Dead pose, with the torso on the floor and the club still in the right hand. At its lowest the club clears the floor by 79 mm during the fall and in the held pose. The installed club dips 195 mm below the floor during Death.

## Visual review

The near comparisons retain the heavy cheek flanges, riveted centre ridge and two lower tusks. The brow puts the eyes deep in shadow. All three aprons keep the same ragged hem, with green, blue and red carried through the wraps. The crossed straps and mail remain legible from the back. The right-hand close-ups show separate fingers closing around the handle, including during the overhead wind-up and on the floor. The opposite hand opens and curls through the actions. The overhead corpse view shows the whole right arm and club alongside the body. [Three-tier close-ups](review/sheets/tiers.jpg) · [Free hand](review/shots/a_offhand.png) · [Overhead corpse](review/shots/a_corpse.png)

In the overhead attack, the bent left leg and high club describe the anticipation. The body then drops into the stroke and the club sweeps down past the lead foot. The new guard holds the shaft lower across the belly and the Walk takes longer between footfalls. The source’s broader torso swing and deeper follow-through remain reasons to prefer the installed movement. [Attack](review/Attack.mp4) · [Walk](review/Walking.mp4)

The private MM8 validator loaded 198 descriptors on 61 models with zero refusals. The all-binding MM6–MM8 actor regression built 647 descriptors on 185 models with zero failures. [MM8 validation](review/metrics/validator.log) · [All-binding regression](review/metrics/regression.log)


The final evidence covers 179 viewer stills, 40 matched engine captures and five anchored 24 fps recordings. The live viewer completed 33 tier/clip selections, including each tier’s role entry, with zero load or console errors. The recording playback ran at 1×. Chrome dropped one display frame on the 70-frame Attack playback, and zero on the four gait playbacks. The MP4 contains all 70 encoded attack frames. [Viewer check](review/metrics/viewer-check.json) · [Real-time playback](review/metrics/playback.json) · [Cross-checked delivery receipt](review/metrics/final-receipt.json)

The December 2 installed source and desktop body and club hashes still match the original snapshot. The binding patch and source are private files in this project. The coordinator and user decide whether the impact and shorter gait suit the A8 family.

## Decision on 2026-12-03

The user selected the original Ogre Warrior. The live body, wooden club, desktop models and three native actor bindings matched the pre-pilot backups. The project keeps the comparison for reference. [Verification](review/decision.json)
