# A10 · MM6 Harpy, Harpy Hag and Harpy Witch

## Original restored on December 3

The user chose the original MM6 Harpy, Harpy Hag and Harpy Witch. The restored source (`a714bbe4ea12`), desktop model (`5bd4d42f125b`), all 33 linked textures and all three actor bindings match the pre-rework backup. [Originals in game](review/original-restored/tiers.png) · [Verification](review/original-restored/verification.json)

The rework was installed earlier the same day. Its [installation receipt](review/installed/install.json) and comparison footage are retained for review.

[Stable comparison viewer](http://127.0.0.1:8912/level_generation/creatures/mm6_hrp_rework_codex/review/viewer/#mm6_hrp) · [Flight at 1×](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/playback/Walking-1.webm) · [Kick at 1×](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/playback/Attack-1.webm) · [Signed first review](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/work/review1-before/README.md)

## Candidate and references

| Stage | Source SHA-256 | Desktop cook SHA-256 | Colour and shadow triangles |
|---|---|---|---|
| December installed | `a714bbe4ea128c0747ddab8e2e87950b57d3f79e1235170934cc747d18253a1c` | `5bd4d42f125b96e98fba7145221eb66f64814ad1face41fe192f2cb02069f746` | 9528 / 4669 / 3809 / 2380 |
| Signed v1 | `cfcbdf2e2c13f52f12d407057390a7be9c6d0c1452f844a4a57bbb2e0d63033f` | `b9e38526e7ec042c92f264da8726ed939fa1b516e008e5ef40cdb08b2fb34bcf` | 8998 / 4669 / 3120 / 1785 |
| Private reprojected candidate | `b41a3254d7bb0d2620ecd98630b47786290f70f317a0f73218bdbe1f497835c6` | `d0c8d7a1267fe8109461f90563ad62dd5e8cedd678ed96550850142e38007521` | 8998 / 4669 / 3120 / 1785 |

The candidate changes 22 far-map images. All 913 geometry, skin and animation accessors, 28 material definitions, tier mappings, sockets, and near images match signed v1. The proof covers all four visible and shadow meshes. [Source](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/export/mm6_hrp.glb) · [Cook](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/work/cooked/worlds/mm6/models/mm6_hrp.glb) · [Map-only comparison](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/map-only.json) · [Binary and mounted roots](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/hashes.json) · [Zero-credit receipt](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/credits.json)

## First passing protected ladder

| Geometry | Actual LOD2 / LOD3 | 180 px outline / RGB | 72 px outline / RGB |
|---|---:|---:|---:|
| December | 3809 / 2380 | 4.8% / 9.9 | 11.7% / 9.1 |
| Signed v1 | 3120 / 1785 | 4.9% / 8.3 | 11.5% / 9.2 |
| Plain 25/12 | 2247 / 1123 | 16.1% / 15.2 | 11.3% / 10.2 |
| Plain 30/16 | 2694 / 1438 | 13.7% / 13.7 | 9.7% / 8.9 |
| Plain 35/20 | 3147 / 1798 | 9.2% / 11.2 | 10.6% / 10.5 |
| Curved 25/12 | 2247 / 1123 | 12.6% / 15.2 | 10.9% / 12.0 |
| Curved 30/16 | 2698 / 1435 | 9.3% / 13.0 | 10.1% / 8.9 |
| Protected 35/20, reprojected | 3120 / 1785 | 4.9% / 8.4 | 11.5% / 9.1 |

The shared, backface-culled front, quarter and side gate compares consecutive meshes. Every smaller pair exceeds the 6% outline limit at 180 px. The protected pair meets the absolute gates and the relative +0.5 percentage-point outline / +1 RGB allowances against both references. LOD1 uses 51.9% of near triangles and scores 2.3% / 7.4 at 450 px, compared with December’s 2.0% / 9.7. [Machine-readable ladder and source hashes](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/ladder.json) · [Calibrated consecutive scores](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/work/review1/map-audit/scores.tsv)

The additional tight-fit cameras cover spread wings, their underside, the strike at 1.181 s, both palms at 1.090 s and the folded corpse. Maximum outline changes are 5.40% at 180 px and 10.53% at 72 px. The reverse flight crop at 180 px measures 5.40% against December’s 4.78%. Signed v1 has the same contour. Images show intended pixel size, RGB difference, and nearest-neighbour enlargement. [Per-skin camera scores and projected outlines](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/pose-scores.csv) · [Harpy](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/param-556-L2.png) · [Hag](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/param-557-L2.png) · [Witch](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/param-558-L3.png)

## Motion, paint and integration

The three native bindings retain scale 100, their shared 206.6-unit standing height, both palm sockets and nine clip roles. Both talons face forward at the approved strike. Death finishes within 0.07 µm of Dead. The shared floor check passes all three fliers. Winding reports zero inverted closed parts. The 183 near reverse faces and the signed far contours survive. Attack/MM9 remains 0.91 with 9.4 pp worst regional excess. [Measured flight, contact and cast](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/motion/flight_combat.json) · [Arm and finger clearance](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/arms.json) · [Floor](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/floor.json) · [MM6 regression](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/game/mm6_harpy_actor_model_tiers_and_flight_clips.log) · [647-binding regression](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/game/mm6_mm7_mm8_actor_models_build_every_binding.log)

UV correspondence supplies 90.3 / 84.4 / 69.8% of LOD2 body/head/wing texels and 84.7 / 71.9 / 45.4% at LOD3. The remainder uses the shared transfer’s surface fallback. High-frequency detail correlation at LOD3 is 0.620, compared with signed v1’s 0.642 and December’s 0.618. The far maps keep each tier’s ramps and identical head. Near atlas occupancy remains 68.0 / 65.3 / 64.3% with 0.1 / 0.0 / 1.0% fragmented surface. Both texture profiles verify all 44 referenced files. [Transfer](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/reproject.json) · [Atlas audit](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/atlas.json) · [Desktop cook manifest](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/game/root_after.json) · [Android texture hashes](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_hrp_rework_codex/review/review1/android-maps.json)

## Private game evidence

Each of the three native tiers crossed all three colour boundaries in both directions. The saved renderer draws record the projected diameter and the independently selected cascade for each frame. The forced near/far mates use the same camera as the automatic post-switch frame. A finer-spaced Witch sweep brackets 180 px at 193.47 → 179.60 and 72 px at 73.55 → 70.19. [All 18 corrected crossings](review/review1/accepted-crossings.csv) · [Harpy](review/review1/natural-556.jpg) · [Hag](review/review1/natural-557.jpg) · [Witch](review/review1/natural-558.jpg)

The December, signed and candidate desktop material paths were compared in the game. File-open traces confirmed all 44 referenced textures for the signed desktop, candidate desktop and Android-cooked mounts. Android textures were exercised in the desktop renderer. A physical phone was unavailable. The grounded captures record actor and floor at 160 world units in each tier. [Matched materials](review/review1/game-material-557.png) · [Shadow quality and Android maps](review/review1/lighting-558.jpg) · [Ground contact](review/review1/floor-contact-557.jpg) · [Indoor captures](review/review1/game/indoor-final) · [Source, draw selections and texture opens](review/review1/results.json)

The posed shadow test took 6,000 area-weighted samples per pairing in five poses. With colour LOD3 and shadow LOD1, the Standing pose at 0.35 s has 7.72% of samples over 1 world unit outside the drawn mesh, versus 6.00% for December at the same pose and levels. The 99th percentile is 2.41 units, the maximum 11.11. The greatest individual excursion across all sampled poses and pairs is 13.33 units. Geometry is identical to signed v1. The playbook treats 5% as a trigger for in-game inspection. The requested zero-protrusion condition remains unmet. [Candidate samples](review/review1/mm6_hrp-shadow.csv) · [December samples](review/review1/december-shadow.csv) · [Live transitions](review/review1/measured-switches.csv)

The initial material check applied the LOD2/3 mask-membership rule to the signed LOD1 mask. The corrected check keeps LOD1’s original filtered mask strengths and verifies both reprojected levels against the near palette. [Final material audit](review/review1/materials.json) · [Rerun status](review/review1/live-status.tsv)

Across 128,286 traced draws the selection matched the calibrated renderer rule every time. Each of the 256 / 192 / 64-texel boundaries recorded 3 adjacent-level changes. At the 256 boundary the near cascade crossed down at 231.70 → 230.11 and up at 281.47 → 282.14 texels. The matched far game frames at 69.6–77.4 px show no distinct halo or dark triangular self-shadow on the lit side in Standing, Attack or Dead. The forced colour LOD3 received shadow LOD1 in Standing and Attack on high quality. The frozen corpse is the cleanest pixel comparison. Small differences in animation phase and scene motion remain between the other runs. [Far shadow comparison, nearest-neighbour crops and 3× RGB difference](review/review1/far-shadow-pair.png) · [Raw native frames](review/review1/game/after-556-q3-final-shadow-pair) · [Final private review](review1-result.md)
