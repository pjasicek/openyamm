# MM7 and MM8 wyvern pilot on MM9 WYVERN

The user approved this A14 pilot on 2026-12-02. Both games now use the reviewed model. The viewer shows the previous model on the left and the installed replacement on the right. [Interactive viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m434_rework_codex/review/viewer/?tier=0&role=attack_melee&t=0.740741&view=three-quarter#mm7_m434) · [MM7 role sheet](review/mm7_roles.jpg) · [MM8 role sheet](review/mm8_roles.jpg) · [In-game comparison](review/game/outdoor_comparison.jpg)

| Candidate | Descriptors | Skin names | World scale | SHA-256 |
|---|---|---|---:|---|
| [MM7 source GLB](export/mm7_m434.glb) | AWyvern A/B/C | m434_a/b/c | 284 | `247bf45e874ae63df7276fa56177838c571cf34b1987023a374030668b8af883` |
| [MM8 source GLB](export/mm8_m560.glb) | Wyvern A/B/C | m560_a/b/c | 426 | `6555347621ddc125535438a8f1b7825eca416a4de5fb3878951b73c1c27b217d` |

MM7 and MM8 share this project. The installed models use all six existing bindings. Cost was **0 of 45 shared credits**.

## What changed

The donor conversion contains five pieces, 690 triangles, 80 joints and 15 air clips. Its wing spars open from a tightly raised bind pose. Its neck has more joints than the approved body, and its feet have separate toe chains. The first aerial attack is a bite. The second uses a right kick. The pilot uses the bite for the existing melee, ranged and cast roles. [Converted model](work/donor/wyvern.glb) · [Clip events](work/donor/wyvern.model.yml) · [Donor poses](review/donor.jpg)

The fit uses the first native flight pose to locate and orient the donor joints in the approved body's bind space. Eight secondary joints interpolate the extra membrane rays and tail subdivisions. All 44 original skin-weight groups keep their names and anatomical assignments across all four colour and shadow LODs. This preserves the rebuilt teeth, dorsal spines, jaw, double-sided membranes, per-world material ramps and legacy `Spine2`, `Neck5` and `Tail9` nodes. Both socket maps are empty. [Fit and timing](scripts/fit.py) · [Six binding snapshots and input hashes](work/before_rework/)

| Runtime clip | Donor action | Adaptation |
|---|---|---|
| Fly, 1.000 s | fly, 0.700 s | One seamless beat for Standing, Walking, run and fidget. The native flap marker at 0.233 s maps to 0.333 s. |
| Attack, 1.125 s | HattackAir1, 0.800 s | Lunge begins at zero. Separate wind-up and recovery rates place the native 0.533 s bite/flap on the existing **0.833333 s** impact. |
| Hit, 0.875 s | winceair1, 0.700 s | Native lateral recoil. The 0.232 s flap maps to 0.290 s. Both living actions return to the same flight phase. |
| Death, 0.750 s | dieair1 + fall1 + falldown1, 2.100 s | The three native segments are retimed to the bound duration. The final fall settles the approved folded-wing corpse facing the donor landing direction. |
| Dead, 1.000 s | Death endpoint | Held corpse. Maximum surface difference at the transition is 0.000000035 model units. |

The two source GLBs share a binary chunk. Each world's JSON preserves its own three material variants, including the original palette ramps. The cooker records those source hashes, externalizes 12 embedded images as GPU textures and prepares the geometry for the runtime vertex cache and backfaces. On these models it processes 16,981 colour triangles and records 1,079 back copies. That explains both the different source/runtime hashes and the different colour triangle counts. The source backups hash to `4733607a1afb…` and `4a94c0488ce5…`. The corresponding approved runtime backups hash to `3e7732e7122a…` and `d042fd34666c…`. The candidate pair again shares its complete binary chunk, SHA-256 `3cb7b959a1a84a8fea2841ff7a6f1052dfc90228c024a55ec3040959fe75d1d8`. [Contracts and full candidate hashes](review/contracts.json)

## Measurements

| Gate | Approved | Candidate |
|---|---:|---:|
| Attack motion / MM9 “other” median | 0.961 | 0.975 |
| Attack reach p90 / moving surface / peak speed | 0.498 H / 87.5% / 3.06 H/s | 0.358 H / 100% / 4.71 H/s |
| Worst extra bad area over Standing | 7.9 percentage points, Hit spine | 5.5 percentage points, Attack legs |
| Main atlas / fragmented surface | 52.0% / 0.9% | 60.8% / 0.9% |
| Main equivalent texture size / p90 stretch | 1,477 px / 1.10 | 1,596 px / 1.10 |
| Colour LOD0 / 1 / 2 / 3 triangles | 9,071 / 4,535 / 2,242 / 1,133 | 9,071 / 4,535 / 2,242 / 1,133 |
| Shadow LOD0 / 1 / 2 / 3 triangles | 9,071 / 4,535 / 2,242 / 1,133 | 9,071 / 4,535 / 2,242 / 1,133 |

Motion and deformation were measured at 30 Hz for both worlds. H is the audit's largest reference extent. Absolute bad wing area in Fly rises from 1.3% to 10.6% through the deeper downstroke. The 5.5-point gate measures the largest additional bad share in another clip. [Before audits](review/before/) · [After audits](review/after/)

The UV pass repacks the existing 370 near charts, including the projected LOD1 footprints, with uniform scale ×1.0805 and four-pixel spacing. Half-turns flip both tangent-normal components. Base, normal, mask and material-class data were reprojected and the gutters refilled. Far maps and UVs remain the accepted LOD repair, with 32.3% / 24.7% coverage and 5.4% / 5.6% fragmented surface at LOD2 / 3. [Reprojection](scripts/reproject.py) · [Texture audit](review/logs/after_mm7_m434_texture.txt)

## Checks and review

- Winding passed in both exports with zero inverted closed parts. LOD0 flat shading is 0.01. The 30 Hz attachment audit found zero detached parts across 75 components. It flags shallow contact at the jaw and both membranes. [Attachment report](review/logs/attachment.txt) Geometry, indices, normals, influences, all LOD links, material names/ramps and clip durations were compared against the source backups. Five bind-view silhouette IoUs were 1.000. Across eight Fly phases the candidate projects 17% more frontal/rear area and 0.5% more side area. The broader upstroke and lower bite are the main artistic decisions. [Structural and silhouette checks](review/contracts.json)
- All six bindings pass floor and gait. The standard audit reports minimum living and held-corpse heights of +0.57/+0.46 game units in MM7 and +0.85/+0.69 in MM8. At 192 Hz, Hit stays above ground. The lowest interpolated point during Death is −0.73 / −1.09 game units in MM7 / MM8 at 0.151 s, inside the 2.5-unit tolerance. The jaw tips are widest at 0.625 s and closing at the bound 0.833333 s bite. Stride and playback bounds match the original flyer policy. [Dense floor and bite measurements](review/dense_floor.json)
- Both private desktop cooks point to the source hashes above. Their GLBs hash to `ac85c70e5d672adabd18952851fd27d32ccb37d954da18245fac6bc0ea2ecae2` (MM7) and `528c12d1354cb0fa5ce4fc95eddfb472fb991c4dae0b2812e3b11a02853c0b9a` (MM8). The game roots contain those exact bytes. The focused MM8 native-tier regression passed. The shared regression built **647 descriptors on 185 models**, with zero failures. The separate validators accepted 276 MM7 descriptors on 71 models and 198 MM8 descriptors on 61 models. [Focused regression](review/logs/mm8_wyvern_actor_models_keep_native_tiers_and_motion.log) · [Shared regression](review/logs/mm6_mm7_mm8_actor_models_build_every_binding.log)
- The comparison viewer exercises the original material variants and region masks on both sides. Each world passed 18 selection checks with zero console errors. There are 24 matched four-role comparisons, six bite close-ups and five supplementary direction/landing shots. I inspected the six-tier role sheets, bite close-ups, flight, landing and engine captures. I recorded all five clips at normal and half speed on the shared rig. The deeper downstroke, lower bite and final corpse orientation are visible in motion. [Normal-speed filmstrip](review/playback/normal_speed.jpg) · [Playback recordings](review/playback/)
- All four native outdoor game runs use private asset roots, ordinary bindings, the same camera and three spawned wyverns. The native captures show the running game at its own flight phases. [Full shots](review/shots/) · [MM7 heads](review/mm7_heads.jpg) · [MM8 heads](review/mm8_heads.jpg) · [Flight and landing](review/flight_and_landing.jpg) · [Arena comparison](review/arena_comparison.jpg)

To reproduce the export, run the converter on `WYVERN.abc` with `--id wyvern --scale 1`, then run `scripts/fit.py` and `scripts/reproject.py` under both project leases and the 16 GB heavy slot. The exact accepted layout is saved in [packed180.npz](work/packed180.npz). Its source is [atlas_layout.py](scripts/atlas_layout.py) and the shared Sparrow packer with `--rotation 180 --sep 4 --fill 0.63 --seconds 24 --runs 5`.

## Installation on 2026-12-02

The user approved the wider wingbeat and diving bite. Both exports passed winding checks before installation with `tools/install_model.py`. The installed sources match the recorded SHA-256 values above. Both cooked runtime GLBs and all 24 runtime texture files match the versions reviewed in game. The originals are in [work/before_rework](work/before_rework/).

The post-install run passed the focused wyvern check and the shared actor regression (647 descriptors, 185 models). MM7 validated 276 descriptors and MM8 validated 198, with zero refused. All six wyvern bindings passed floor and gait checks. Measurements on the installed sources reproduced the reviewed motion and texture results. [Wyvern regression](review/logs/installed_mm8_wyvern_actor_models_keep_native_tiers_and_motion.log) · [Shared actor regression](review/logs/installed_mm6_mm7_mm8_actor_models_build_every_binding.log) · [Installed measurements](review/installed/)

