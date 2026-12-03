# MM7 Ghost review 1

The review export contains all three MM7 skins, Shade, Specter and Ghost. Its SHA-256 is `851038b6ccf17afc7b33cdc57fc4bafd27ca685e9e8ae0505a5b3be9a8ab3d1f`. The round-one rollback body is `a58d8dc2b7387a362fd3c0c325cf6fa1f1f752759dc7a4e1049a4f3ec588b870`. The rollback includes the three original actor rows and the exact gate configuration. [Review GLB](export/mm7_m242.glb) · [Rollback hashes](work/before_review1/hashes.txt) · [Comparison viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m242_rework_codex/review/viewer/)

## Distant geometry and native paint

| Level | Pilot triangles | Review triangles, colour and shadow | Share of LOD0 | Switch size | Worst changed outline | Colour difference, 0–255 |
|---|---:|---:|---:|---:|---:|---:|
| LOD0 | 6,696 | 6,696 | 100% | — | — | — |
| LOD1 | 3,600 | 3,277 | 48.94% | 450 px | 0.9% | 3.9 |
| LOD2 | 2,704 | 1,666 | 24.88% | 180 px | 2.8% | 5.6 |
| LOD3 | 1,603 | 663 | 9.90% | 72 px | 9.4% | 8.7 |

All six previous-count failures and all four ratio failures are resolved. Each switch compares adjacent levels across front, three-quarter and side views with backface culling. For the saved pilot the corresponding worst outline changes were 5.1%, 6.6% and 7.7%. The farthest switch retains the pointed cowl and separated tatters with more visible edge changes than the pilot. The LOD2 and LOD3 limits are 6% and 13%. [Switch-size comparison](review/switch/at-distance.png) · [Final scores](review/switch/scores.tsv) · [Pilot scores](work/rollback-switch/scores.tsv)

All 30 phalanges retain the pilot's exact triangles, weights, normals and UVs on each colour and shadow mesh. The distant wrists group the small carpals. The farthest skull uses the pilot's native skull surface and UVs. The base atlas remains at 61.1% utilization and 3.8% fragment surface. The original texture images, masks, palette ramps and material mappings are preserved. The reprojected 512 px and 256 px maps cover 27.8% and 18.8% of their atlases, and have 30.4% and 60.5% fragment surface. These figures describe the reduced meshes' UVs. The exact-size renders above show the resulting paint detail and its loss at the far switch. [Texture analysis](review/metrics/atlas.txt) · [Preservation checks](review/metrics/preservation.json) · [Close-ups](review/details.jpg)

## Motion and surfaces

| Measurement | Original December 2 source | Review 1 |
|---|---:|---:|
| Attack motion relative to MM9 | 0.871 | 0.925 |
| Largest regional excess over Standing | 11.0% | 8.4% |
| Forward right-claw reach at the 1.164 s bound event | 0.5662 m | 1.4328 m |
| Held corpse height at LOD0 | 0.858 m | 0.552 m |
| Longest relative edge stretch in the held LOD2 corpse | 2.778× | 1.188× |

All seven animation clips preserve the pilot's samples. Standing and Walking loop exactly. All three native bindings retain their 91.4 scale, 2.63 stride and 1.164 s impact. The flier checks measure Walking clearance of 16.20–64.85 engine units, a minimum resting height of −0.12 units and a held corpse at floor level. Winding has zero inverted closed parts. [Impact](review/metrics/impact.json) · [Flier floor](review/metrics/candidate-floor.json) · [Flier gait](review/metrics/candidate-gait.json) · [Winding](review/metrics/winding.txt) · [Motion film](review/hover-collapse.mp4)

The independent collision sweep found a real right-forearm crossing at each distant level during Hit, Fidget and collapse. One sleeve fold accounted for the crossings. The final fit repositions that fold at LOD1 and LOD2 and removes its two-triangle remnant at LOD3. The four colour meshes now have zero hand or forearm crossings in the 48 Hz sweep and zero free-tatter crossings in the 16 Hz sweep across all seven clips. [Sleeve trials](work/chart-trial/sleeve-sweep.json) · [Final arm crossings](review/metrics/arm-crossings.json) · [Final robe crossings](review/metrics/cloth-candidate.json)

## The 32 palm findings

The shared runner reports **4,414 PASS, 32 FAIL, 24 UNVERIFIED and 80 N/A**, exit 1. All 32 failures are the humanoid palm-to-thigh direction test. It measures each free palm against a horizontal line to the same-side thigh joint, with a limit of 36.87°. The four distinct samples below repeat across four colour and four shadow meshes. Neither thigh nor foot joint influences a single vertex in any of those meshes. [Unmodified shared output](review/gates/gates.md) · [Gate configuration](gates.json)

| Clip and hand | Frame at 48 Hz | Time (s) | Gate angle | Signed palm to body, LOD0 (mm) | Signed palm to lower shroud, LOD0 (mm) | Smallest actual palm-to-body gap across eight meshes (mm) |
|---|---:|---:|---:|---:|---:|---:|
| Standing L | 65 | 1.354167 | 72.76° | +199.3 | −359.8 | 199.3 |
| Standing R | 51 | 1.062500 | 80.44° | −218.0 | −329.8 | 218.0 |
| Walking L | 0 | 0 | 95.06° | +195.6 | −497.1 | 195.6 |
| Walking R | 0 | 0 | 82.40° | −217.4 | +577.9 | 217.4 |

The follow-up skins the mesh at each reported timestamp, excludes the measured hand and its attached forearm from the target, and finds the closest vertex/face or edge/edge pair. It also measures the hanging shroud below the waist separately. The sign follows the winding of the nearest target face. A negative signed distance places the probe on the back side of that face. Triangle-intersection tests returned zero for palms, digits and lower-shroud comparisons. Three-direction ray tests found zero hand pieces enclosed by closed body components. The smallest digit-to-body gap was 233.7 mm. The reaching pose has no thigh surface to serve as a palm target. [All 32 measurements and endpoints](review/metrics/review1-palms.json) · [Four measured poses](review/palm-surfaces.jpg)

The **24 unverified** rows comprise 16 sole-setup rows and eight terrestrial-locomotion rows. The model has no soles to measure. Its three actor descriptors passed their separate airborne floor and gait audits. The shared configuration and thresholds match the hashed pilot configuration byte for byte.

## Staged runtime and review

The exact cooked body SHA-256 is `600565831a7c11c98fb6dd2e8c13ab036c0682109bafcf0e4bade3395c8e37fd`. The MM7 binding validator accepted 276 descriptors on 71 models. The staged MM6–MM8 actor regression passed 647 descriptors on 185 models, with zero failures. The model and MM7 actor table hashes matched before and after the regression. The original installed source and cooked body still match their checkpoint hashes. [MM7 binding validation](review/metrics/engine-bindings.log) · [Every-binding regression](review/metrics/engine-regression.log) · [Staged input hashes](review/metrics/regression-input.sha256) · [Unmodified installed files](review/metrics/source-check.txt)

The viewer exited 0 with 49 verified comparison stills and a 110-frame hover, flight and collapse film. The native engine produced 30 candidate captures and 16 original-source captures. The switch series shows all three descriptors in the same frame at estimated descending switch ranges of 502, 1,087 and 2,548 engine units, with the adjacent LODs forced at each range. The ranges use the 1600 × 900 viewport, 60° vertical field of view and projected Standing bounds diameter. In the native captures the three robe colours stay distinguishable through the farthest switch. A forced close-up of LOD3 shows the simplified ribs through the shroud. [Outdoor comparison](review/game/out.jpg) · [Indoor comparison](review/game/in.jpg) · [Native switch pairs](review/game/switch.jpg) · [Close forced LODs](review/game/lods.jpg) · [Viewer check](review/metrics/viewer-check.json) · [Verified receipt](review/metrics/review-receipt.json)

Ready for user review. The body and its three rows are staged privately. Hosted jobs and credits spent were both zero. A16 rollout awaits user approval. [Reproduction](README.md) · [Pilot checkpoint report](work/before_review1/REPORT.md)
