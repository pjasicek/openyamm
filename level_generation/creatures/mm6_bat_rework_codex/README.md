# MM6 Bat, Giant Bat and Vampire Bat

Installed December 3, 2026 for Bat, Giant Bat and Vampire Bat. The MM6 source, desktop cook, 12 referenced textures and double-sided cooking recipe matched the reviewed build. The original three actor bindings continue to select their existing scales, skins and animations.

The installed world validator resolved all 173 descriptors on 59 models. The shared regression passed all 647 descriptors on 185 models. The Abandoned Temple recording shows all three tiers taking lethal damage, landing, resting and sinking at normal game speed. The engine recorded 105 frames at 30 fps with zero dropped. [Installed game recording](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/installed/natural-death.mp4) · [Installed parity and test receipt](review/installed/receipt.json) · [MM6 validator](review/installed/world.log) · [Shared regression](review/installed/regression.log)

The comparison viewer plays the pre-rework game model on the left and the corrected model on the right. The focused death comparison substitutes the earlier pilot on the left.

[Flight at normal speed, three cycles](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/flight-loop.mp4) · [Three variants together in New Sorpigal](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/game/three-variants.jpg) · [Original game screenshot](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/game/after-field-q3/flight.png) · [Interactive comparison](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/viewer/)

## Death revision

[Previous pilot and corrected pilot at 1×](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/death_revision/death-comparison.mp4?v=b39ba615a0fe) · [Pre-rework MM6 and corrected Bat, live playback](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/death_revision/installed-fall.mp4?v=b39ba615a0fe) · [Interactive previous/corrected comparison](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/viewer/?comparison=death&role=dying&view=three-quarter&t=0&v=b39ba615a0fe) · [Abandoned Temple lethal hit, fall and corpse](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/death_revision/game-death.jpg?v=b39ba615a0fe)

The earlier pilot gained 49.34 mm after its midfall crest as its skinned wing alternately took and released floor support. The corrected Death rounds the donor pose transitions and uses one floor-constrained root trajectory. After its crest at 0.417 s the trunk descends continuously to the original belly pose. Independently, the viewer repeated Death at 1.000 s. It now holds the exact final pose, supports scrubbing from rest and replays from the start in both clock modes. The canonical viewer compares the installed game body with the corrected pilot.

| Dense Death measurement | Pre-rework MM6 | Previous pilot | Corrected pilot |
|---|---:|---:|---:|
| Peak skinned-vertex speed, m/s at 96 Hz | 10.74 | 14.03 | 5.88 |
| Worst frame's 95th-percentile vertex acceleration, m/s² | 785 | 1,081 | 125 |
| Largest local joint rotation per 1/96 s, degrees | 10.13 | 8.49 | 4.67 |
| Upward trunk travel after its crest, mm | 0.00 | 49.34 | 0.00 |
| Lowest / highest skinned vertex, m at 384 Hz | −0.00370 / 0.99844 | −0.00052 / 0.95729 | −0.00031 / 0.94150 |

The frame-sampled comparison includes every 1/60 s of the one-second fall and a 1.1 s hold. Four live browser runs reached rest in 1.000–1.014 s with working replay, end scrubbing and Fly wraparound. The source and desktop cook differ from v1 in 27 Death output accessors. All 158 other accessors, four other clips, mesh, skin, materials and twelve runtime maps retain byte parity. The Temple game capture uses the revised cook and actual lethal damage on IDs 481–483. The body then follows the engine's normal corpse sink. The broader outdoor, ceiling and switch captures below document the first pilot. Their Fly/LOD inputs are identical in this revision.

[Revision report](work/death_revision/result.md) · [Revision receipt](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/death_revision/receipt.json) · [Browser clocks and endpoint checks](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/death_revision/browser.json) · [Original game PNGs and run receipt](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/death_revision/game/capture-receipt.json) · [Evidence checksums](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/death_revision/SHA256SUMS)

The checksum list has a detached Ed25519 signature from this local review run. From the project root, run `openssl pkeyutl -verify -rawin -pubin -inkey review/death_revision/evidence-public.pem -in review/death_revision/SHA256SUMS -sigfile review/death_revision/SHA256SUMS.sig` and `sha256sum --quiet -c review/death_revision/SHA256SUMS`.

## Measured changes

| Gate | Approved | Candidate |
|---|---:|---:|
| Melee energy relative to the December MM9 biped reference (67 actors) | 1.18× | 1.21× |
| Worst Hit excess over Fly | 5.9 pp, arm | 4.8 pp, head |
| Worst region over all five roles | 11.0 pp, Death arm | 4.8 pp, Hit head |
| Near atlas coverage / fragmented surface | 46.0% / 6.3% | 64.9% / 1.9% |
| Near UV islands / effective painted pixels | 370 / 1,389 | 175 / 1,649 |
| Face texel density, median texels per metre | 4,156 | 4,916 |
| Forward fang / lip reach at the 0.393 s release, model metres | 0.3546 / 0.3766 | 0.3626 / 0.3854 |
| Skinned wingspan during flight, model metres | 0.745–1.228 | 0.653–1.170 |
| Worst signed caster sample fraction more than one world unit outside the visible mesh | 2.33% | 3.77% |
| Runtime colour triangles, LOD0 / 1 / 2 / 3 | 4,026 / 1,975 / 1,088 / 441 | 3,537 / 1,763 / 883 / 441 |

Body-wide bite participation remains 100%. The candidate's positive regional excesses over Fly are 0 / 0 / 4.8 / 0 / 0 pp for Fly / Attack / Hit / Death / Dead. All 26 joints have nonzero support on all eight meshes. The attachment audit found zero detached poses. Winding and topology checks found zero inverted closed parts and zero non-manifold edges. The closed flight loop differs by 0.0000027 m at its most displaced surface point. Death meets Dead within 0.000000011 m.

## Source and appearance

The source is the accepted, repaired 3,537-triangle MM6 body. It retains the left wing-root and tail-tip closures, filled membrane notch, long fingers, four ivory cone fangs, pink toes and painted claw tips. Body and wings keep their original geometry and weights. The two broad sheets meet the chest on each side. Their leathery translucence is painted into the opaque material. The mapped regions select amber, blue or red membranes and grey fur; native eye, ear and mouth colour stays in the paint.

The near maps come from the approved, graded 2K/1K reduction of the 4K retexture. The free projection joined and repacked UV charts on LOD0 and LOD1, rotated tangent-space normals with their charts and resampled the region mask independently. On 12,208 matched facial surface samples, the mean absolute base-colour error is 0.59 per RGB channel on a 0–255 scale. The dominant ramp agrees on 98.93% of face samples. The 512- and 256-pixel distant maps use their accepted UVs and are byte-identical to their source maps. The calibrated ladder retains 3,537 / 1,763 / 883 / 441 triangles on each colour and shadow ladder. This preserves the small face and tips within the existing budget. The private desktop cook keeps authored back faces so a wing can reverse through the camera during the flap.

[Native frames, photo references and five HD masters](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/native-and-masters.jpg) · [Face, fangs, claws, underside and both sides](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/details.jpg) · [Surface paint samples](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/paint-fidelity.json) · [Cook settings](export/mm6_bat.cook.yml) · [Local credit record](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/credits.json)

## Motion and placement

The donor is the parsed 37-joint, 16-clip LoMM BAT from `reference/legends_of_mm/Data/MODELS.REZ:MODELS/BAT`. The fitted clips preserve MM6's 26-joint rig. The donor wrist and three rays on each side drive the target forearm and six finger segments per wing. The generic audit's twelve “hand” joints are wing rays. Separate tests measure bilateral elbow bend, fan angle, membrane camber, root-to-trunk contact, front claws, hind feet, lip and ivory fang geometry. [Joint map](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/donor-map.json) · [Matched donor, baseline and candidate phases](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/donor-phases.jpg) · [Joint trajectories](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/phase-landmarks.json) · [Wing measurements](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/wing-contract.json)

| Role | Native contract and comparison |
|---|---|
| Fly | Standing, walking, running and fidget use the complete 0.750 s loop. The six native frames are spaced 0.125 s apart. StandAir's 0.450 s cycle is retimed to 0.750 s. The downward flap stays at the actor's engine-provided height. |
| Attack | Melee, ranged and cast share the 0.750 s bite. HAttackAir1's 1.200 s action is aligned to the retained melee release at 0.393 s. The skinned lip and fangs peak at 0.375 s on both bodies. The 0.393 s event is declared only for melee in the live rows. |
| Hit | WinceAir1's bank and head recoil fit the 0.750 s native reaction. The native short hind legs limit donor ankle twist. Entry and recovery meet the flight pose. |
| Death | DieAir1, Fall1 and FallDown1 bank into the native 1.000 s belly landing. The donor trunk turn gives way before it crosses the native root rotation. |
| Dead | The 1.000 s hold preserves the native settled pose. The trunk reaches the floor. The nearest membrane surface is 1.52 / 1.74 / 1.85 world units above it at A / B / C. In gameplay a settled monster begins sinking after 0.1 s and finishes in 0.9 s. The game comparisons include the held Dead pose and the actual lethal hit and sink. |

[Five role poses](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/roles.jpg) · [Normal-speed bite](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/playback/Attack-1.webm) · [Full normal-speed clips](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/playback/) · [Between-key measurements](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/clearances.json)

| ID | Descriptor | Skin | SFT scale | Effective scale | Collision height × radius | Move speed | Peak Fly height, approved → candidate |
|---:|---|---|---:|---:|---|---:|---:|
| 481 | BBat A | bat_a | 0.699997 | 155.00 | 56 × 67 | 280 | 115.18 → 101.56 |
| 482 | BBat B | bat_b | 0.799988 | 177.14 | 73 × 81 | 300 | 131.63 → 116.07 |
| 483 | BBat C | bat_c | 0.849991 | 188.21 | 89 × 94 | 320 | 139.85 → 123.33 |

Flight clearance is measured from the actor origin. The lowest candidate Fly vertices sit 6.78 / 7.74 / 8.23 world units above it at A / B / C; the approved downstroke reached 0.00 in each tier. The worst candidate floor undershoot over all actions is 0.06 world units on C at the settled belly. The gameplay bindings add no model-side hover offset.

All rows declare scale 155, yaw −1.570796327 and upper-body root Spine2. B and C resolve scale against BBat A. Descriptor speed is 140. Travel keeps stride proxy 0.53 and gait limits 0.8–1.5. The three rows have no sockets. Xeen uses its own models and ramps. The physical collision height can still be lower than the visual upstroke. Compare the three ceiling captures and measured envelopes in actor units. [Bindings](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/after/bindings.json) · [Resolved tiers](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/tiers.json) · [Cross-world inventory](work/before_rework/consumers.json)

The outer presenting wing surface reaches the bottom of its stroke at 0.375 s in the native frames and approved clip, and 0.396 s in the candidate. At the 10%-of-peak vertical-speed threshold, the native reconstruction has 0.750 s of active travel, the approved mesh 0.667 s and the candidate 0.630 s. The donor has 0.408 s of active travel in a 0.450 s cycle. Sprite times are interpolated between native ticks; model times use skinned vertices at 192 Hz. The candidate's active downstroke is 0.333 s, equal to the approved model. The candidate's elbow range spans 140.5–170.1°, the finger fan 36.2–45.4° and the two membranes 16.1–41.5 mm in plane-relative camber. [Waveforms and definitions](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/flight-phase.json)

## Gameplay and LOD evidence

The mounted comparison uses the Abandoned Temple chamber and a low gallery in 6d02.blv, plus the same outdoor station in New Sorpigal. The gallery floor and ceiling are −2201 and −1947. The live flight test positions each actor at the collision top stop. The belly pose uses the floor. Each game capture receipt identifies the exact source, mounted cook, three actor IDs, run configuration hash and raw image hashes.

[Temple comparison](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/game/temple-comparison.jpg) · [Low ceiling](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/game/ceiling-comparison.jpg) · [New Sorpigal](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/game/field-comparison.jpg) · [Both sides and shadow quality at distance](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/game/distance-shadows.jpg) · [Final game capture receipt](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/game/after-field-q3/capture-receipt.json)

Switch measurements use the cooked mesh and engine pose bounds, a 700-pixel focal length, perspective projection and back-face culling with the material's declared sidedness. The camera distance is solved for each posed diameter. The six flight phases include folded and extended wings. Every switch is measured from the left, right and below for each tier. Each score is the largest silhouette XOR/union percentage or mean absolute RGB difference on the union of the silhouettes. The independent light-space tests use 310, 220, 145 and 48 shadow texels and compare each caster to every finer colour mesh it may accompany. [Culled switch pairs and shadow masks](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/lod-switches.jpg) · [All camera positions, images and scores](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/switches.json) · [Posed caster surface distances and cook parity](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/parity-and-shadows.json)

| Switch diameter, down / up | Approved down outline % / RGB | Candidate down outline % / RGB | Approved up outline % / RGB | Candidate up outline % / RGB |
|---|---:|---:|---:|---:|
| LOD1, 450 / 550 px | 4.82 / 8.65 | 1.85 / 6.58 | 4.82 / 10.28 | 1.87 / 7.06 |
| LOD2, 180 / 220 px | 8.14 / 11.62 | 4.28 / 10.95 | 7.84 / 11.96 | 4.17 / 11.43 |
| LOD3, 72 / 88 px | 9.13 / 11.23 | 7.17 / 10.85 | 8.56 / 11.81 | 8.41 / 11.00 |

Colour scores use decoded desktop OYTEX colour and region mip chains with triangle-footprint filtering. Both down- and up-switches meet the requested numeric limits. At 48 shadow texels, the worst caster silhouette difference against a permitted finer colour mesh is 24.77% (approved 22.06%). The signed distance outlier is on Vampire Bat at S3 / C0, 0.49 s into Fly. The smallest independently switched shadow remains visibly coarser than the colour silhouette. [Shadow samples](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/parity-and-shadows.json) · [Real low/high shadow views](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/game/distance-shadows.jpg)

## Remaining limitations

At the collision top stop a Fly wingtip can project 45.56 / 43.07 / 34.33 world units above the A / B / C collision box. All three are below the approved peaks. The original shallow attachment of both wing sheets remains measurable. The farthest nearest root-to-trunk surface distance is 2.24 mm over all roles and sides. The far maps retain their original LOD2 / LOD3 occupancy of 40.9% / 33.5% and fragmentation of 14.4% / 16.9%. Their screen-space results are in the switch table.

## Validation and handoff

The isolated MM6 validator resolved 173 descriptors on 59 models with zero refusals. The shared regression built 647 bindings on 185 models with zero failures. The browser check exercised 18 clip and tier selections with zero errors.

| Final artifact | SHA-256 |
|---|---|
| Source GLB | `b39ba615a0fed10a2a5d8db33c6d32c115e7c081998bff2534253863c44847c5` |
| Mounted desktop GLB | `558f63bfeab6bd47d0d6b156e6cd612e909584447408b2524589cca5b31724ec` |

The final evidence manifest hashes both mounts, their maps, the accepted reference captures, the comparison output and the original production MM6/Xeen assets. The signed pre-install report is archived with its receipts. [Pre-install report](review/death_revision/pre-install-README.md)

[Final source](export/mm6_bat.glb) · [Desktop cook](work/stage/cooked/worlds/mm6/models/mm6_bat.glb) · [Cook receipt with 12 textures](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/after/cook.json) · [Metrics](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/metrics.json) · [Evidence hashes](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/evidence-sha256.json) · [MM6 validator](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/game/validate.log) · [647-binding regression](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/game/mm6_mm7_mm8_actor_models_build_every_binding.log) · [Viewer check](http://127.0.0.1:8912/level_generation/creatures/mm6_bat_rework_codex/review/logs/viewer.json) · [Original worker result](work/worker-result.md) · [Death revision result](work/death_revision/result.md)
