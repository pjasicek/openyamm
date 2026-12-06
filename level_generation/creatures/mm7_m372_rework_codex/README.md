# MM7 Peasant Human2 Female and Xeen Princess Sheewana

**Installed and checked in MM7 and Xeen.** The official source is `29e7b3258fdbe7e24011cb5735c534a80c2b62ebf2a8eb8ccc4d234479e43399` and the desktop cook is `df95b236571a4c2551f2946f25e37afddcf6209d46d26c5dcaace5ee5e812372`. The [protected original](work/before_rework/mm7_m372.glb) was `6515e779d77f…` and the previous runtime was `fc7d657faabe…`. Six native looks, twelve OYTEX maps and all ten direct actors were checked. New spend was **0 credits**. [Stage and texture hashes](review/gates/stage.json) · [First private review and retained source](review/revision1/previous/README.md)

## Motion and appearance

The animation source is the 75-node, 20-clip MM9 PEASANTFEMALE library. The source ABC SHA-256 is `c6670f47d8aecdc1287bf2496a59b757b918de3d5a7755218b68d25579025a2f`. An original skinned MM9 female control reproduces each sampled donor accessor. Signed left and right foot contacts determine the fitted strides. Each grafted near hand has a palm and five separately skinned three-link digits. The hanging lining bends about the cuff, and the lower veil follows the torso and head. [Donor evidence](review/gates/donor.json) · [Native sprite and HD masters](review/source_study.jpg) · [Clip timings](integration/clip_timings.json)

| Role | Live clip | Seconds |
|---|---|---:|
| Idle and cast | Standing | 2.500 |
| Wander | Walk2 | 1.000 |
| Melee and ranged civilian aliases | Walking | 1.000 |
| Run or flee | Jog | 0.766 |
| Flinch | Hit | 0.875 |
| Examine raised hand | Fidget | 3.033 |
| Fall | Death | 1.866 |
| Corpse | Dead | 1.000, held |

The original MM7 walk has eight 125-ms frames. The native hit lasts 0.875 s, the native fall and fidget each last 1.000 s. The fitted fall and fidget use the female donor durations and the MM7 upper-body gesture. Walk2 and Walking have identical fitted tracks. Their stride is 1.3510 m per cycle, and Jog's is 1.6066 m. The installed values were 1.3861 and 1.9958. Scale remains 100.2, yaw −π/2, upper-body root B_Spine, look joints B_Neck and B_Head with limits 60° yaw and 35° pitch. The civilian Walking motion measures 0.59 against the MM9 biped combat reference, compared with 0.34 installed and 0.476 for the unmodified female Walk. The 0.90 combat target remains unmet on both civilian aliases. [Manifest, stride and floor checks](review/gates/contracts.json)

Descriptors 376–381 select AA, AB, AC, BA, BB and BC. Descriptors 382–384 repeat BA, BB and BC. The original November face paint, brows, nostrils, lips, skin, right-side clasp and cord remain on the original UVs. No retained non-hand texel changed in any near map. All eight encoded distant maps match the installed source byte for byte. The face is narrow and the mouth is small in both versions. The pale hood and blond fringe remain distinct on the blond looks. [Paint proof](review/gates/paint_proof.json) · [Texture measurements](review/gates/texture.json)

## Xeen consumers

Princess Sheewana is the direct AA binding, monster 11905, actor 51 in the Temple of Bark. Castle Burlock actor 15 is a stock MM7 376 villager on xeen_x4. The tour locates each resident by monster table row and current position. It holds the resident in place in the isolated review run. The scene tables also contain these consumers.

| Xeen scene | Resident table row × count |
|---|---|
| xeen_x4 | 376 × 2, 377 × 1, 379 × 3, 380 × 2, 382 × 2 |
| xeen_d3 | 376 × 5, 377 × 4 |
| xeen_d1 | 377 × 1, 382 × 5 |
| xeen_d4 | 377 × 1 |
| xeen_x5 | 377 × 4, 382 × 3 |
| xeen_x6 | 379 × 2 |
| xeen_dd09 | 11905 × 1 |

The settlement palettes name Castle Burlock (376/382), Asp (379/380), Winterkill (382), Sphinx Wells (379), Castleview (382), Sandcaster (376/377), Olympus (376) and Shangri-La (379). The named spots and actual placed actors are recorded separately in the stage receipt. [Private stage and placements](review/gates/stage.json)

## Ground contact and the Jog revision

At 280 game units/s, the horizontal shoe-patch second difference at 48 Hz fell from **116.87/99.60 mm** (left/right) on the first private fit to **36.02/29.21 mm**. The original shipped model measured 27.15/27.90 mm. The prior 81.57 mm right-shoe seam measures 23.64 mm. The revised path eases the shoes through weight transfer and retains the measured supporting stride. The 60 Hz vertical head second difference is 2.21 mm, down from 5.12 mm on the original shipped model, 15.07 mm on the first flagged intermediate and 2.53 mm on the prior private fit. The final seam is 2.05 mm. The right calf joint beneath the gown still has a 79.70 mm three-dimensional second difference at gameplay speed at phase 0.935 (previous 108.56 mm); the skirt covers the knee through this interval. [Previous/final at 280](review/revision1/jog_bound.mp4) · [Previous/final at native rate](review/revision1/jog_native.mp4) · [Head and heel data](review/revision1/head.json) · [Sole and seam measurements](review/gates/sole-continuity.json)

| Clip | Original planted slide L / R | Revised planted slide L / R | Revised full-resolution floor range |
|---|---:|---:|---:|
| Walk2 | 10.99 / 18.76 mm | 7.34 / 0.30 mm | −0.62 to +0.41 mm |
| Walking | 79.50 / 68.15 mm | 7.34 / 0.30 mm | −0.62 to +0.41 mm |
| Jog | 54.56 / 73.66 mm | 5.02 / 3.50 mm | −0.98 to +0.95 mm |

Both sampled roots verify 537 Walk2 and 525 Jog phases, including authored keys. At the end of Death the held Dead pose matches the last frame. The final coarse visible Jog shoe reaches +9.29 mm and its shadow reaches +12.57 mm. In the fall, the coarsest shadow reaches +22.21 mm and settles to +6.87 mm. [Source and desktop surfaces](review/gates/dense.json) · [Floors at each distance](review/gates/all-levels.json) · [Walk at 140](review/walk/wander_game_rate.mp4) · [Live game wander](review/walk/live-wander.mp4)

## Deformation, paint and hands

The 30 Hz regional audit measures stretch, squash and folded area above each mesh's Standing level. The original body reached +33.30 pp on the near Walking leg and +40.52 pp on the far shadow leg. The first private version reached +20.86 pp on the far shadow hand. The revised gown distributes deformation through the garment chains, and smoothing the coarse wrist weights removes the long wrist-to-palm triangle strain. The largest revised excess across all poses and all eight meshes is **11.87 pp**. [Each region, role and floor on source and desktop](review/gates/all-levels.json)

| Colour or shadow level | Source triangles | Desktop triangles | Worst source excess | Worst desktop excess |
|---|---:|---:|---:|---:|
| M372 | 8,664 | 10,328 | 11.24 pp (Hit, spine) | 10.17 pp |
| M372_LOD1 | 4,334 | 4,334 | 11.87 pp (Hit, spine) | 11.87 pp |
| M372_LOD2 | 2,130 | 2,130 | 11.57 pp (Hit, spine) | 11.57 pp |
| M372_LOD3 | 1,073 | 1,073 | 10.38 pp (Death, other) | 10.38 pp |
| M372_Shadow | 8,664 | 8,664 | 11.24 pp (Hit, spine) | 11.24 pp |
| M372_LOD1_Shadow | 4,334 | 4,334 | 11.73 pp (Hit, spine) | 11.73 pp |
| M372_LOD2_Shadow | 2,130 | 2,130 | 11.64 pp (Death, other) | 11.64 pp |
| M372_LOD3_Shadow | 1,073 | 1,073 | 10.79 pp (Death, other) | 10.79 pp |

All eight bilateral geometry tests found **0 crossings in 26,952 pair/phase checks**, compared with 5,936 on the original. The last intermittent Death contact was resolved locally at the left toe by restoring a 22 mm region of the skirt's original weight field; a dedicated 221-phase check measured 1.09 mm of clearance there. The whole-cycle sample found minimum shoe-to-cloth gaps of 1.34 mm left and 0.37 mm right. Exposed palms and fingers passed the bell-cuff separately with minimum clearances of 1.07 and 2.94 mm. Across live clips the standard signed-distance test still reports hand and forearm vertices on the inside-facing side of the same arm's open sleeve; the peak face witnesses and the actual triangle intersections are both recorded. [Signed witnesses](review/gates/arm-locations.json) · [Bilateral surfaces](review/gates/revised-surfaces.json) · [Original bilateral surfaces](review/gates/before481-surfaces.json) · [Local fall check](work/coordinator/tailored_hem.json)

The full-size 2048 px atlas uses **55.2% with 0.6% fragments** (previously 53.0% and 0.1%). The dedicated 512 and 256 px surfaces retain the original coarse paints, with 40.5% and 33.3% coverage and 4.0% and 12.8% fragment area. Their original figures were 42.5%/34.9% and 4.5%/11.3%. At actual switching distances, silhouette change is 0.4%, 1.6% and 3.2% at 450, 180 and 72 px, with colour differences of 7.0, 9.6 and 8.8. Zero inverted closed parts. The preserved brows, eyelids and nose read on the close faces. The narrow upper-lip opening and green triangular detail at the neckline under an extreme upward look are visible in the original and revised close-ups. The shipped face, native paint and veiled silhouette are preserved. [UV measurements](review/gates/texture.json) · [LOD scores](review/gates/revised-lod.tsv) · [All six looks](review/six-looks.jpg) · [Nine near, middle and far plates](review/levels/) · [Upward look](review/matched/376_look_up.png)

## In-game verification

The private MM7 and Xeen loaders accepted 276 and 342 descriptors. The combined MM6–8 regression passed all 647. The Xeen generator reported 33 tables, 5,675 rows, 11 other files, zero differences and zero stale outputs. A 24-second Standard and MAW walk observed Walk2 at 140 and fleeing Jog at 280. Twelve private/source-comparison game tours yielded 185 rehashed stills. The nine-row MM7 arena, Emerald Isle, Princess Sheewana in the Temple of Bark and the Castle Burlock stock villager each opened the exact desktop cook in the rendering process. The viewer switched 81 tier/role combinations and captured 126 poses using the matched native bitmap and palette. [Game inputs and screenshots](review/gates/game-provenance.json) · [MM7 nine](review/mm7-nine.jpg) · [Xeen](review/xeen-consumers.jpg) · [Viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m372_rework_codex/review/viewer/#mm7_m372) · [Motion traces](review/gates/trace/summary.json) · [Browser check](review/gates/viewer-check.json)

## Reproduction

[The source rebuild](scripts/rebuild.sh) reconstructs the female rig from the preserved MM7 body, native MM9 female library, existing skin and five-finger hands. [The fitted wrist and hem keys](export/fitted-keys.npz) reproduce the first private source. [The reviewed Jog and mesh weights](export/revision1-fit.npz) reapply the accepted changes through a byte-verified [replay](scripts/finalize_revision.py). All positions, UVs and normals and every animation except Jog match the prior private source. The [three source hashes](review/revision1/replay.sha256) document the replay. The authoring steps include the [rolling shoe curves](work/coordinator/jog_roll.py), [gown and wrist weights](work/coordinator/weights_second.py), [far cloth transfer](work/coordinator/far_cloth.py) and [local fall fitting](work/coordinator/left_hem.py). [Packed editable Blender project](export/mm7_m372.blend) · [Reviewed source GLB](export/mm7_m372.glb)

The installer rechecked the protected live source, desktop, twelve sidecars and ten owned rows before replacement. The nine MM7 and one Xeen registry entries changed only their two measured stride numbers. The post-install checks reopened the final body in both worlds and verified every resident capture, actor validator and Xeen build. [Installed hashes and exact row changes](review/installed/assets.json) · [Installed loaders, cross-world regression, Xeen generator and four actual game runs](review/installed/verification.json)
