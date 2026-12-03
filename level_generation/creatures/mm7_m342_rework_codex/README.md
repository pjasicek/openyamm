# MM7 Peasant Human1 Female

Installed on 2026-12-02 for nine MM7 villagers and four named Xeen NPCs. [Nine installed MM7 palettes](review/installed/mm7.jpg) · [Alicia, Camilla, Aretha and Isabella in Xeen](review/installed/xeen.jpg)

## Installation

The installed source and desktop cook match the reviewed candidate. All twelve texture files referenced by the cooked GLB match the private review assets. The install changed the scale, walk and jog strides, upper-body root, and two look joints in thirteen binding rows. The game selected Walk2 at 140 game units/s on three separate wanders. Registry validation accepted 276 MM7 and 342 Xeen descriptors, the shared actor regression passed all 647 descriptors and Xeen's generator found zero differing or stale files. [Installed hashes and bindings](review/installed/assets.json) · [Installed game checks](review/installed/game_checks.json) · [Wander trace](review/installed/wander.log) · [Cross-world regression](review/installed/regression.log)

The original source, cooked body and binding rows are preserved in work/before_rework. The November face, hair and tier colors remain recognizable in all nine before/after close-ups. The high chin during Jog and the reduced face detail at distant LODs are documented below. Production used zero Meshy credits.

[Fixed-camera walk at 1×](review/walk/walk_1x.mp4) · [Installed and candidate viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m342_rework_codex/review/viewer/?role=walking&view=three-quarter#mm7_m342) · [Original MM9 female walk and candidate viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m342_rework_codex/review/viewer/?control=raw&role=walking&view=three-quarter#mm7_m342) · [Worker report](worker-report.md)

## Handoff

- [Uncooked candidate](export/mm7_m342.glb) and [private desktop cook](work/runtime_root/worlds/mm7/models/mm7_m342.glb). The private asset root includes the cooker’s external textures. A fresh cook can be made from the uncooked candidate.
- [Nine exact MM7 rows](integration/mm7_actors.yml) and [four exact Xeen rows](integration/xeen_actors.yml). The Xeen rows bind Alicia the Just, Camilla the Captured, Aretha the Helpless and Isabella the Victim. Xeen towns using the stock MM7 female street villager will show the new gait and hands.
- [Rollback source, cook and binding rows](work/before_rework/), [source and desktop checksums](review/gates/contracts.json) and [media receipts](review/receipt.json).

## Mesh and paint

The starting point is the installed model’s uncooked November texture-pass source. It contains the original MM7 woman’s fitted head, brows, earrings, long hair, blouse, laced bodice, scabbard, outer skirt, petticoat and shoes. The five gated body references, head turnaround and native study guided the comparison. The runtime base and masks are 2048 pixels wide. All nine material variants and their ramps come from that source. Each new hand has separate charts reprojected from the corresponding MM7 hand. The paint check compares all four map channels over every original non-hand triangle of both near levels. The eight distant texture files are byte-identical to their originals. [Reference study](review/source_study.jpg) · [Paint proof](review/gates/paint_proof.json)

The 73-joint MM9 PEASANTFEMALE rig is fitted to the MM7 body with 111 joints in the export. The near levels use articulated female MPFB hands, five weighted three-link fingers on each side, forearm and upper-arm twists, and both original palm socket names. The two distant levels retain the original simplified hand geometry. Both shoes keep their own skin and toe roll. The knee and ankle pivots come from measured cross-sections. The concealed stocking ends 260 mm above the bind-pose sole, with a closed cap and overlap beneath the petticoat. Eight dress panels swing from the waist. The jogging hem lifts further to expose the boots. Both layers clear the actual skinned legs. During the fall, the back, heels and petticoat settle on the floor. [Arm measurements](review/gates/arms.json) · [Skirt intersections at 120 Hz](review/gates/robe.json) · [Winding](review/gates/winding.log)

## Motion and runtime

The raw control uses the MM9 female mesh and unchanged PEASANTFEMALE animation samplers. A separate preview mirrors it to the MM7 viewer convention and places its standing soles on the floor. The candidate uses uniform donor phase, periodic smoothing across the locomotion seam, a knee solve and calibrated stance on each shoe. The walk’s native MM7 sequence is eight 125 ms holds. The candidate uses a one-second cycle at Standard wander speed. Both native attack aliases select the same gait under the separate Walking name. The private registries bind FHP Spine1, FHP Neck and FHP Head for upper-body and look motion. [Native frames](review/walk/native_eighths.png) · [Native playback](review/walk/native_1x.mp4) · [Per-clip donor and events](integration/clip_timings.json) · [Raw donor measurement](review/gates/donor.json)

| Role | Bound clip | Donor |
|---|---|---|
| Idle / cast fallback | Standing | stand1 |
| Wander | Walk2 | Walk |
| Both native attacks | Walking | Walk |
| Hurry | Jog | run |
| Fidget | Fidget | Fidget3 |
| Hit | Hit | Wince1 |
| Die / corpse | Death / Dead | Die1 / its final skinned frame |

[All skinned shoe heights, stance drifts, surface and joint accelerations](review/gates/surface.json) · [Standard and MAW per-descriptor contracts](review/gates/contracts.json) · [Actual 24-second wander trace](review/walk/wander.log) · [In-game wander frames](review/walk/game-wander.jpg) · [Loop crossing](review/walk/walk_wrap.jpg) · [Real-time viewer clock](review/walk/viewer_timing.json)

## Visual evidence

[Matched full-resolution captures](review/matched/) include nine palettes in Standing, Walk2, each Walking attack binding, Hit and face close-up. Descriptor 349 also has the finger graft, shoes, hem, fall, corpse, jog, fidget and four look limits. [Paired arena crops and native-resolution viewer crops](review/sheets/) · [All in-game forced LODs](review/arena/forced_lods/) · [Raw donor control](review/control/raw_walk.png)

## Reproduction

Run from this project, with the original checked-out source assets, the PEASANTFEMALE conversion, the cached female MPFB hand, the normal game binary and the repository review server on localhost port 8912. The scripts use the shared heavy-job slots. Blender runs headless through the delegated lease at four threads. No Meshy jobs were needed.

```sh
scripts/rebuild.sh work/reproduced.glb
cmp export/mm7_m342.glb work/reproduced.glb
scripts/verify.sh
```

[Independent rebuild hashes](review/gates/reproduction.log) · [Shared actor regression](review/gates/every_binding.log) · [MM7 actor registry](review/gates/mm7_actor_validation.log) · [Xeen actor registry](review/gates/xeen_actor_validation.log) · [Xeen generator check](review/gates/xeen-world.log) · [Viewer check](review/gates/viewer.log)

## Coordinator review notes

The original worst live-region excess was 28.0% at the head during Fidget. The candidate measures 0.5% there and its highest live-region excess is now 11.3%, at the spine during Hit. The shared audit files the FHP skirt names in its “other” region. That region peaks at 7.9% in Walk2, 3.5% in Jog and 11.6% during the fall. Its maximum also remains within 12%. The source and shadow triangle counts are 8,898 / 4,542 / 2,986 / 1,687, compared with the old 8,683 / 4,337 / 3,038 / 1,736. Near-atlas use is 55.0% with 0.4% fragmented surface, compared with 55.9% and 0.2%. At portrait distance, forcing either far LOD shows the inherited loss of facial detail. A separate rollback run reproduced it. At the intended far distance the dress colors and silhouette remain legible. [Rollback and candidate at all four levels](review/arena/349_levels_before_after.jpg) · [Intended far distance](review/arena/forced_far_1.jpg)

The independent far atlases use 33.8% and 25.4% after the concealed calf removal, with 9.7% and 16.5% on small islands. [Before](review/gates/before_metrics.json) · [After](review/gates/after_metrics.json) · [Per-clip areas](review/gates/after/mm7_m342.json) · [Texture and triangle measurements](review/gates/texture.json)

The attack-motion ratio is 0.33, versus 0.27 installed and 0.476 on the original female Walk. Walking is a civilian animation played by both attack bindings. The donor’s measured amplitude, moving-area share and peak speed are all below the combat reference. The MM7 cycle is also 11% longer than the 0.9-second donor cycle. The fitted pose, stance and dress preserve the civilian motion without speeding up the arms. The ratio remains below the nominal 0.75 combat threshold. [Donor measurements](review/gates/donor.json) · [Matched attack capture](review/matched/349_attack_melee.png)

The signed nearest-triangle test sometimes puts the left forearm behind the plane of a belt triangle while the forearm is outside the belt. The supplementary test records the separating distance from the posed component’s convex hull and checks the remaining nearby body surfaces. All 917 flagged forearm evaluations lay outside the belt, with at least 18.56 mm of separating clearance. Confirmed hand and forearm penetration was zero. Maximum wrist swing was 59.9°. The largest finger-edge p99 ratio was 1.33 in Walking, and the largest individual edge ratio was 1.62 in Hit. [Contact proof](review/gates/arm_contact_proof.json)

I inspected all nine palettes in matched poses and all 48 ordered phases, including phases 47/0. The near hand graft keeps the original skin tone. The original small dark and pale triangular marks on the lower skirt, petticoat and heel remain visible at close range. The jog has a conspicuously raised chin and higher hem. The paired MM7 arena captures retain the face, brows, earrings and nine color combinations. Xeen was checked through its private bindings and registry. [Hem comparison](review/matched/349_hem.png) · [Jog comparison](review/matched/349_jog.png) · [Look limits and hands](review/sheets/349_look_hands_feet.jpg)

## Ground measurements

The ranges below are in millimetres. Each row gives the lowest model point, the lower of the two skinned soles and the lowest point on the lower dress. The 120 Hz scan includes interpolated poses. Zero actor speed applies to the stationary reactions. The surface JSON gives each shoe separately and the duration of its grounded intervals.

| Bound clip | Whole model | Lower sole | Lower dress |
|---|---:|---:|---:|
| Standing | 0 to 0 | -0 to 0 | 84.186 to 84.566 |
| Walk2 | -0.221 to 0.298 | -0.221 to 0.298 | 30.665 to 87.136 |
| Walking | -0.221 to 0.298 | -0.221 to 0.298 | 30.665 to 87.136 |
| Jog | -2.05 to 0.456 | -2.05 to 0.456 | 89.386 to 168.768 |
| Hit | -0.322 to 0.273 | -0.322 to 0.273 | 48.488 to 84.387 |
| Fidget | 0 to 0.002 | -0 to 0.002 | 75.563 to 84.72 |
| Death | -1.235 to 2.584 | -1.235 to 33.781 | -0.395 to 132.65 |
| Dead | 0 to 0 | 12.237 to 12.237 | 0 to 0 |

At a body scale of 97.8958, the authored walk and jog cover 1.4301 and 2.1909 model units per cycle, respectively. The 140/280 game-unit speeds produce rates of 1.00× and 1.00× on all nine MM7 descriptors on both Standard and MAW. The four named Xeen profiles pass floor and stride checks. The ruleset speed lookup has no travel-speed rows for those names.

Across central stance the installed walk drifted 14.68 / 15.95 mm fore/aft (left/right). The candidate drifts 0.86 / 0.50 mm fore/aft and 1.26 / 0.07 mm sideways. In Jog those spans are 1.28 / 6.37 mm fore/aft and 0.61 / 0.31 mm sideways. The comparison uses actual skinned shoe points. The MM9 control uses its own standing floor and its independently estimated stance and stride.

The viewer advanced 5.050 cycles in 5.050 seconds at 1×. The fixed-camera export contains 192 frames at 48 fps. The real game trace selected Walk2 on three wander bouts. The live game burst includes 18 frames with simulation timestamps.

[Skinned-surface measurements](review/gates/surface.json) · [Bound strides and speeds](review/gates/contracts.json) · [Real-time viewer timing](review/walk/viewer_timing.json) · [Wander burst timestamps](review/walk/game-wander-capture.log)

The walk’s peak head acceleration is 18.83 rest heights per cycle squared, versus 18.98 for the raw female and 5.48 installed. The candidate measures 1.09 at the wrap and 15.90 at the midpoint. The p99 skinned-surface second-difference peak is 13.99 mm per 120 Hz subframe squared at phase 0.60, versus 38.66 raw and 7.11 installed. The candidate consequently has a sharper interior weight transfer than the installed walk and a quieter wrap than the raw donor. Left/right knee flexion spans 28.6–75.0° and 16.6–78.1°. [All three kinematic records](review/gates/surface.json) · [Walk across the wrap](review/walk/walk_wrap.jpg)
