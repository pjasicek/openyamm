# MM7 Dwarf Peasant Male

## Installed 2026-12-03

The approved second Walking revision and wooden club are installed for the nine MM7 dwarf peasant descriptors. Their sources start with `d46ca68683fe` and `28d6855242e1`. Their desktop cooks start with `dd88014c9e1b` and `19848d8a701d`. All 12 body and three club texture payloads match the approved private cook. Both models have zero inverted closed parts. The nine rows receive the measured walking and running strides of 1.22 and 1.7295. [Asset hashes, texture hashes and exact scalar changes](review/installed/assets.json) · [Installer log](review/installed/install.log)

The installed engine opened the body and attached club and rendered all nine MM7 palette combinations in 7d05. Xeen’s Bosco’s Hall loaded the same files for its native stock villagers 322 and 325. [Nine MM7 looks](review/installed/mm7.jpg) · [Xeen villagers](review/installed/xeen.jpg) · [MM7 receipt](review/installed/mm7/receipt.json) · [Xeen receipt](review/installed/xeen/receipt.json)

The installed actor validators loaded 276 MM7 descriptors on 71 models and 342 Xeen descriptors on 95 models, both with zero refusals. [MM7 validation](review/installed/mm7-actors.log) · [Xeen validation](review/installed/xeen-actors.log)

## Approved Walking revision

[Watch four phase-locked loops at 1×](review/walk_review2/walk_1x.mp4) · [Interactive comparison](http://127.0.0.1:8912/level_generation/creatures/mm7_m302_rework_codex/review/viewer/?before=previous&role=walking&view=three-quarter&play=1#mm7_m302) · [In-game wander speed](http://127.0.0.1:8912/level_generation/creatures/mm7_m302_rework_codex/review/viewer/?before=previous&role=walking&view=three-quarter&rate=game&play=1#mm7_m302) · [Staged source](export/mm7_m302.glb)

The previous Walking animation dropped the head and pelvis twice per stride as weight moved between boots. The largest drop came between frames 29 and 30 of the one-second cycle, at 60.4–62.5%. The supporting leg's reach ceiling flattened the head at the top and compressed its descent into a few frames. The swing boot also rose most of its height immediately after toe-off. The revised fit uses a smooth periodic body trajectory, gives the trailing boot longer to lift and smooths the sampled arm rotations across the wrap before solving both legs. It preserves the native MM7 cycle time, the dwarf donor's footfall timing, equipment and all six other clips.

| Measured on the one-second walk | Previous candidate | Revised |
|---|---:|---:|
| Maximum single-frame vertical head travel at 48 Hz | 21.21 mm | 8.00 mm |
| Head vertical acceleration, peak | 26.64 m/s² | 5.07 m/s² |
| Head vertical range | 104.50 mm | 74.53 mm |
| Head travel across the wrap, all axes | 6.12 mm | 3.80 mm |
| Maximum single-frame vertical travel, left / right hand | 19.59 / 20.05 mm | 6.46 / 8.43 mm |
| Maximum single-frame sole rise or fall, left / right | 27.77 / 23.99 mm | 19.88 / 17.58 mm |
| Left / right swing boot clearance | 92.0 / 81.5 mm | 92.0 / 81.5 mm |

The installed source's largest head step is 8.14 mm at nominal 48 Hz over its 1.10 s cycle. The MM9 donor measures 4.68 mm on 48 samples per cycle. The revised weight transfer retains a larger vertical excursion than either reference. At 96 Hz the lowest skinned boot remained within 0.67 mm of the floor. All nine descriptors pass the floor and gait checks on Standard and MAW. A grounded boot moves 1.22 m/s through the walk. The measured Walking stride changes from 1.218 to 1.220 m in the staged fragment. Both rulesets play the walk at 1.28× when wandering. [Head traces](review/head_bob.png) · [Whole-body motion](review/walk_review2/joints.json) · [Skinned soles](review/walk_review2/floor.json) · [Floor and gait](review/after_floor_gait.json) · [Arm and club contacts](review/limb_club.txt)

The revision changes 20 Walking sampler outputs. Masking their data and accessor bounds reproduces the previous GLB's complete binary chunk and glTF document. This preserves all meshes, paints, inverse binds, the face, material variants and six other clips. The separate club also retained its SHA-256. The staged source starts with `d46ca68683fe`. The [previous export](work/walk_review2_before/export/mm7_m302.glb) starts with `48853bbb77b0`. This round spent zero credits. [Preservation proof](review/walk_review2/unchanged.json) · [Browser playback](review/walk_review2/browser.json) · [Video stream](review/walk_review2/video.json)

The strict Blender pass and the 344-timestamp dense sweep each returned 5,826 passing checks with zero failures or unverified rows. Both the body and club have zero inverted closed parts. The private desktop cook begins `dd88014c9e1b`. MM7 and Xeen opened both this cook and the club, with 19 new game captures across the cohort, distance and Bosco's Hall tours. The actor regression built 647 descriptors on 185 models with zero failures. At private review time the production body, desktop cook and nine actor descriptors matched their pre-install backups. Browser playback advanced at 1.001 cycles/s at native speed and 1.282 cycles/s at the bound wander rate. [Strict gates](review/gates/gates.md) · [Dense gates](review/dense_gates/gates.md) · [Winding](review/winding.txt) · [Binding regression](review/regression.log) · [MM7 receipt](review/game/candidate/mm7/receipt.json) · [Xeen receipt](review/game/candidate/xeen/receipt.json) · [Distance receipt](review/game/candidate/distance/receipt.json) · [Wander playback](review/walk_review2/browser_wander.json)

To rebuild this walk against the saved review body, run `scripts/rig.py --output work/walking_base.glb` under the project job wrapper, followed by `scripts/stage_walking.py work/walking_base.glb export/mm7_m302.glb` under the same wrapper. The normal full build also uses the revised authoring script. Reproduce the comparison with `scripts/job.sh 4 scripts/walk_review_video.sh`.

## Earlier pilot and first correction

The notes below record the preceding review rounds, including their visual comparisons and motion measurements.


[Character source](export/mm7_m302.glb) · [wooden club source](export/mm7_m302_club.glb) · [nine-descriptor fragment](export/actors.fragment.yml) · [local compare viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m302_rework_codex/review/viewer/)

**Strict result: 5,826 pass, 0 fail, 0 unverified.** The 116 informational rows report geometry or sole measurements. The 40 inapplicable rows concern the free palm's unspecified direction. The [comparison](review/gate_comparison.md) gives original, v1 and correction numbers. The [268-row index](review/correction_rows.csv) identifies the v1, strict and dense report lines, worst frame, measurement and threshold. The [shared strict report](review/gates/gates.md) covers all seven clips and both four-level chains. The [full 48 Hz surface sweep](review/dense_gates/gates.md) repeats all 344 v1 timestamps on the final export. Both reports use the shared measurements and limits. Spend was **zero credits**.

| File | Candidate source SHA-256 | Private desktop SHA-256 |
|---|---|---|
| mm7_m302.glb | `48853bbb77b005f31e932f0009293cdcfcbddcac0092dac6291d0140d84ba351` | `346c835351af9f34f9401abc3903147c0a9139d52e27e047a5acfc985a688a62` |
| mm7_m302_club.glb | `28d6855242e19ddea033e39eb0be7d45f8e47e7a694d597cbc9f0610f1b895b1` | `19848d8a701d18a5bb3feb1bc7c9a2024db54721b0d4fcacb0cdb68282f02092` |

The correction cook is under [work/private/candidate/cooked](work/private/candidate/cooked/worlds/mm7/models). The earlier pilot cook is under `work/cooked`.

## Construction and motion

The build starts with the [original MM7 source](work/before_rework/mm7_m302.glb) and retained 4K paint. Its 2K near maps, UV corners, vertex positions, normals, hand weights, nine material ramps and near club agree with [saved v1](work/review1_before/README.md). Local changes to skin weights transfer calf influence out of the outsoles and thigh influence out of the waist, vest and lower beard. The face, eyes and hanging cap retain their reviewed near surfaces. [Surface checks](review/surface.json) · [native identity references](review/identity.jpg).

The [fitted rig](scripts/rig.py) uses the reflected MM9 PEASANTMALEDWARF joint frames, calibrated MM7 wrist carry and both native five-finger hands. It solves the elbow hinge and the two legs against actual sole landmarks. A smoothed reach limit and a soft ceiling on pelvis rise keep the head continuous while the opposite foot takes weight. The [coarse mesh build](scripts/correction_lods.py) locks contact triangles against the actual club, digit landmarks, outsole patches and the separate eye surfaces. The [club build](scripts/club_lods.py) retains the original near two levels and rebuilds the two far handles as connected rings. At LOD3, shading normals are fitted to the outward near triangles of the same anatomical shell, including both sides of the thin beard. The far texture bake samples the matching anatomical shell, transfers all four channels and rotates tangent-space normals into the new UV charts.

| Gate | Result on the correction |
|---|---|
| G1 · clip choice and timing | Standing 1.800 s, Walking 1.000, Jog 0.700, Hit 0.625, Fidget 1.125, Death 0.750 and Dead 1.000. All seven sequences and all donor sound/contact times match v1. [Donor and native timing](review/donor_fit.json) |
| G2–3 · proportion and bind | Maximum landmark delta 0.00015 mm, reflected donor frame error 0.000005°, bind displacement 0.00017 mm. [Segments](review/landmarks.json) · [joint placement](review/landmarks.png) |
| G4 · arm weights | Every strict arm-stretch row passed. The independent all-clip near sweep measured zero hand, forearm and club intrusion against the body. [Arm/hand data](review/arms.json) · [club sweeps](review/limb_club.txt) |
| G5 · fingers and grip | All four colour and shadow levels retain weighted surfaces on both sets of five fingers. Worst palm/digit gap 1.942 mm and penetration 2.309 mm against 3 mm limits. The separate club stays on Sword. [Strict values](review/gate_comparison.md) |
| G6 · contact, floor and gait | Worst heel/toe standing height 1.164 mm, foot yaw 0.077°, floor depth 0.264 mm. Walking lifts L/R 92.0/81.5 mm with knee flexion 47.95°/59.94° at the lift peaks. Jog contact 88.10%. Measured stride L/R 1.217/1.219 m Walking and 1.730/1.729 m Jog. All nine pass Standard and MAW floor/gait, slide 1.00. [Contacts](review/contacts.json) · [gait](review/after_floor_gait.json) |
| G7 · appearance | Nine native cloth/hair looks, approved face and eyes, fleece-edged vest and boots, long beard, hanging stocking cap and a right-handed diagonal club. [Faces](review/sheets/head.jpg) · [club grip](review/sheets/right_hand.jpg) · [free hand](review/sheets/left_hand.jpg) · [coarse surfaces](review/sheets/coarse.jpg) |

Worst regional excess is 11.5 pp at the Jog spine (original 13.7, v1 10.9). Death tail is 11.1 pp. Every clip meets 12 pp. At Fidget quarter, half and three-quarter phase the closest sampled finger/beard vertices are 16.8, 12.8 and 10.7 mm apart (v1 14.9, 10.6 and 8.2 mm). The beard-stroking gesture remains distinct. [Per-clip motion](review/motion_comparison.md) · [gesture and fall](review/sheets/motion.jpg).

### Head bob

Values use the world-space head joint sampled over a full periodic cycle at nominal 48 Hz, including the wrap in every derivative. Step and jerk improve against v1 in both gaits. Walking has a larger vertical excursion, and both gaits have sharper transitions than the original. The corrected Jog trades some upper-body rise for a flatter crest. [Trajectory plot](review/head_bob.png) · [heights and derivatives](review/head_bob.json) · [Walking playback](review/sheets/Walking.webp) · [Jog playback](review/sheets/Jog.webp) · [browser playback samples](review/playback.json).

| Gait | Vertical range, original / v1 / correction (mm) | Largest vertical step (mm) | Peak vertical acceleration (m/s²) | Peak angular step (°) |
|---|---|---|---|---|
| Walking | 51.49 / 75.31 / 104.50 | 8.14 / 25.33 / 21.21 | 7.14 / 54.36 / 26.64 | 0.57 / 2.83 / 2.83 |
| Jog | 62.04 / 157.11 / 100.53 | 20.84 / 57.62 / 30.72 | 28.97 / 104.88 / 61.44 | 0.40 / 1.82 / 1.82 |

## Geometry, paint and behavior

| Metric | Original | Saved v1 | Correction |
|---|---:|---:|---:|
| Colour triangles (matching shadow chain) | 8755 / 4376 / 2188 / 1092 | 8755 / 4376 / 2188 / 1092 | 8755 / 4376 / 2187 / 871 |
| Far / near | 12.47% | 12.47% | 9.95% |
| Near / LOD2 / LOD3 atlas use | 53.0 / 39.5 / 34.1% | 59.4 / 39.5 / 34.1% | 59.4 / 59.4 / 58.3% |
| Near / LOD2 / LOD3 fragmented surface | 0 / 8.3 / 14.0% | 0 / 8.3 / 14.0% | 0 / 0.1 / 0.8% |
| Inverted closed parts on corrected body / club | | | 0 / 0 |

LOD1 uses the near atlas at 59.3% coverage and 1.31% fragment surface. Far maps are 512 and 256 px and retain the same material ramp definitions. Each scalar region-mask channel is downsampled independently. The fourth channel is zero on this asset, and the first two carry cloth and hair. Local packing uses frozen selected layouts under `work/`. The source-to-v1 near mean albedo and mask errors were 0.67 and 0.023 on an 8-bit scale. The correction retains all four v1 near image payloads byte for byte. [Per-material audit](review/texture.json) · [per-LOD UV audit](review/texture_lods.json) · [winding](review/winding.txt).

The [nine rows](export/actors.fragment.yml) stage only Walking and Jog stride changes. Descriptors 322–330 retain their own cloth/hair skin, scale, head look, B_Spine upper-body root, Sword attachment, flee behavior and all clip bindings. Native attack/shoot alias Walking. Bound melee, ranged and cast play Standing. Combat energy is **inapplicable**. The original audit's 0.01 ratio measures the stationary alias. Xeen Bosco's Hall declares stock palette rows 322, 325 and 328; its unmodified map places 322 and 325. [Native table, map and private asset checks](review/contracts.json).

## Visual and engine review

The 169 paired viewer captures cover both baselines, all requested roles, grip, boots and both gait cycles. The shared viewer check exercises 72 tier/clip switches. The viewer defaults to v1 at left. The original source is available from the baseline selector. The two sides share the same camera and playback fraction. All living full-body comparisons use a joint camera envelope covering the three revisions, all five living clips and the whole equipped club. The forced-LOD viewer selects the body and its actual matching club level. [Camera bounds](review/camera.json) · [rendered triangle counts](review/viewer_lods.json) · [viewer test](review/viewer_check.json).

| Baseline | Standing | Walking | Bound attack | Hit |
|---|---|---|---|---|
| Saved v1 | [Nine looks](review/sheets/standing.jpg) | [Nine looks](review/sheets/walking.jpg) | [Nine looks](review/sheets/attack_melee.jpg) | [Nine looks](review/sheets/hit.jpg) |
| Original source | [Nine looks](review/sheets/source_standing.jpg) | [Nine looks](review/sheets/source_walking.jpg) | [Nine looks](review/sheets/source_attack_melee.jpg) | [Nine looks](review/sheets/source_hit.jpg) |

Normal minimized engine tours produced 45 captures using private MM7 and Xeen asset roots. Each run records the game PID, successful opens of both mounted models, image hashes, source hashes and desktop hashes. The original desktop body matches the cooked backup. The binding regression passed 647 descriptors on 185 models with zero failures. [MM7 cohorts](review/sheets/engine_mm7.jpg) · [forced LODs](review/sheets/engine_lods.jpg) · [all nine forced far looks](review/sheets/engine_far_palettes.jpg) · [same-camera distance comparison](review/sheets/engine_distance.jpg) · [cloth and beard pixel samples](review/palette_samples.json) · [Bosco's Hall](review/sheets/engine_xeen.jpg) · [MM7 receipt](review/game/candidate/mm7/receipt.json) · [Xeen receipt](review/game/candidate/xeen/receipt.json) · [binding regression](review/regression.log).

All nine cap-and-beard samples are closest to their own near palette at both LOD2 and LOD3. The magnified MM7 B2 white-beard sample reads 132 at LOD0 in all three roots. At LOD3 it reads 131 on the original, 130 on v1 and 129 on the correction (8-bit median per RGB channel). The beard tip and fleece have visible faceting when LOD3 is forced close. At about 72 pixels tall the three B villagers retain distinct cap, beard and club silhouettes. Fine fleece edges are rougher at forced LOD3. The distance comparison shows automatic, forced near and forced far at the same camera.

## Reproduce

From this project with the coordinator's lease token in the environment and the repo review server available on port 8912, run the following sequentially. The first two commands reconstruct the saved near atlas and calibrated grip if starting from the original backup. The last command builds and checks the export, stages private desktop cooks, runs both worlds and captures the viewer. The fixed packing selections reproduce the reviewed layouts.

```bash
scripts/job.sh 4 python3 scripts/atlas.py
scripts/job.sh 4 python3 scripts/grip_fit.py
scripts/review.sh
```

The [v1 snapshot](work/review1_before/README.md) records the preceding build. The coordinator owns the lease, shared acceptance, installation and rollout.
