# A17 · MM8 Dire Wolf on MM9 WOLF

**Installed for MM8 and Xeen on December 3, 2026.** The MM9 canine skeleton and animation drive the approved four-legged MM8 `m512` body. The three MM8 Dire Wolf tiers and Xeen Dark Wolf use their original bindings.

## Review files

| Deliverable | Location |
|---|---|
| Uncooked candidate | [export/mm8_wolf.glb](export/mm8_wolf.glb) |
| Private desktop cook | [mm8_wolf.glb](work/cooked/worlds/mm8/models/mm8_wolf.glb) and its [four OYTEX maps](work/cooked/worlds/mm8/models/textures/) |
| Proposed actor rows | [MM8 A/B/C](integration/mm8-actors.yml) and [Xeen A](integration/xeen-actors.yml) |
| Private runtime roots | [Installed baseline](work/roots/before/) and [candidate](work/roots/after/) |
| Source evidence | [Uncooked and cooked backups and original rows](work/before_rework/), [native sprites and HD references](review/source-study.jpg) |
| Synchronized viewer | [Open at the airborne bite](http://127.0.0.1:8912/level_generation/creatures/mm8_wolf_rework_codex/review/viewer/?t=0.596&role=attack_melee&view=side#mm8_wolf) · [viewer files](review/viewer/) · [browser check](review/viewer-check.json) |
| Same-camera comparisons | [MM8 A](review/mm8-A.jpg), [MM8 B](review/mm8-B.jpg), [MM8 C](review/mm8-C.jpg), [Xeen A](review/xeen-A.jpg), [mouth and Sprint through all four LODs](review/lods.jpg), [full-resolution frames](review/matched/) |
| In-game comparisons | [MM8](review/game/mm8-comparison.jpg), [Xeen](review/game/xeen-comparison.jpg), [MM8 LODs](review/game/mm8-lods.jpg), [Xeen LODs](review/game/xeen-lods.jpg), [shadow distances and qualities](review/game/shadows.jpg) |
| Full-resolution engine captures and tour logs | [Baseline MM8](review/game/before/mm8/), [candidate MM8](review/game/after/mm8/), [baseline Xeen](review/game/before/xeen/), [candidate Xeen](review/game/after/xeen/) |

## What changed

- The starting point was the uncooked `assets_source` backup. The original `mm8_m512` sprites, `mm8_m512_claude/references_hd`, `mm8_wolf_reduce_claude` reduction and `mm8_wolf_texpass_claude` paint define the body and surface. The MM9 `WOLF.abc` conversion contains 31 joints and 17 animation records. The donor project's cleaned clips supply the motion. The fitted skeleton keeps the native pivots and six-segment tail, with 32 joints including the fitted muzzle, ears and toes. [Joint map](review/after/skeleton-fit.json) · [fit](scripts/fit.py) · [clip adaptation](scripts/motion.py)
- The walk and faster gaits use donor spine and limb motion with four native paw targets. A reduced swing height opens the front elbow in Sprint. Attack keeps the `attack_v2.py` crouch, rear-up, airborne jaw snap and forepaws-first landing. The donor adds motion at the neck, head and tail. The fall finishes in the existing corpse pose.
- Three neighboring UV chart pairs were joined on 37 of 7,809 near triangles. A 160-pixel strip alongside the original 2,048-pixel atlas holds the transferred charts. Every original texture rectangle compares byte-for-byte, including the green eyes, and the lower LODs still address their original pixels. The three skin variants reuse the approved shared coat. Pilot spend was **0 of 45 Meshy credits**. The reused 4K fur paint cost 10 credits in the earlier texture project. [Chart faces](review/after/chart-joins.json) · [UV transfer](scripts/seams.py) · [geometry, texture, animation and binding comparisons](review/contracts.json)

## Paired measurements

Both sides used the same audit code, sampling, model scales, gait settings, GLB cooking profile and capture cameras. The motion score uses the December audit's frozen MM9 `other` group of 25, with amplitude 0.3523, body share 0.985 and peak speed 5.27.

| Measure | Installed source | Candidate | Requested limit |
|---|---:|---:|---:|
| Attack / MM9 reference | 1.064547623 | 1.044024856 | ≥0.90 |
| Sprint excess over Standing, front legs (`arm`) | 16.9% | 5.6% | ≤12% |
| Worst excess over Standing, all clips and regions | 16.9% front legs | 8.8% hind legs, Sprint | ≤12% |
| Attack front-leg excess | 10.2% | 6.1% | ≤12% |
| Atlas occupied | 59.8% | 55.5% | ≥55% |
| Fragment surface | 5.2% | 4.4% | <5% |
| UV islands | 346 | 343 | |
| Density p10 / p50 / p90 | 1210 / 1259 / 1447 | 1210 / 1259 / 1447 | |
| Density spread / p90 stretch | 1.20 / 1.20 | 1.20 / 1.20 | |
| Colour triangles, LOD0–3 | 7809 / 3904 / 1947 / 964 | 7809 / 3904 / 1947 / 964 | Preserve native detail |
| Shadow triangles, LOD0–3 | 7809 / 3904 / 1947 / 964 | 7809 / 3904 / 1947 / 964 | Preserve native detail |
| Inverted closed parts / flat fraction | 0 / 0.00 | 0 / 0.00 | |
| Peak four-paw attack clearance at LOD0 | 402.56 mm at 0.6667 s | 402.56 mm at 0.6667 s | About 0.40 m |
| Jaw opening relative to skull | 29.96858° at 0.7917 s | 29.96849° at 0.7917 s | Preserve opening |
| Bound impact / jaw angle at impact | 0.875 s / 3.00000° | 0.875 s / 3.00000° | Preserve event |
| First fore / hind contact after the leap, all four LODs | 0.9417 / 1.0833 s | 0.9417 / 1.0833 s | Forepaws first |

The audit places the worst region at 0.353 s in Sprint. Within that region its highest individual-joint reading is 18.8% at `Thigh_L`. The 12% gate uses regional excess over Standing.

The 120 Hz sole check samples skinned toe and pad vertices independently at each visible LOD. At impact the four LOD0 paws are still 134.8, 136.9, 268.7 and 267.5 mm above the floor on both models. Contact duty uses a 10 mm cutoff. The landing times use 20 mm. Candidate LOD0 maximum simultaneous clearance in Standing, Walk2, Run2 and Sprint is 0.24, 3.53, 15.36 and 38.24 mm, matching the source. At LOD3 every Sprint paw plants within 3.2 mm and spends 21.57–25.49% of the cycle within 10 mm. Full per-paw duty, stride estimates and lower-LOD heights are in the raw results. [Source paw measurements](review/before/paws.json) · [candidate paw measurements](review/after/paws.json)

The shared gait selector flags zero of four rows on either side. Wander selects Walk2 and chase selects Run2. The A, B, C and Xeen A wander/chase rates are respectively 1.15/1.15, 1.07/1.08, 0.97/0.98 and 1.15/1.15, with slide ratio 1.00 in all eight states. Xeen uses its world-local speed table. Shared floor checks flag zero of four rows on each side. The nearest candidate living mesh reaches floor zero at the MM8 C scale, compared with −1.85 world units in the source. [Gait](review/after/gait.json) · [floor](review/after/floor.json) · [baseline audits](review/before/) · [candidate audits](review/after/)

Each revision passed 34 applicable shared static gates. Both use the native 12.34% far mesh and a 12.5% LOD3 ceiling. This follows the creature LOD playbook's 12% minimum for the far mesh. The paired audits compare bind-pose positions, normals and triangle corners across all eight meshes, including 18/18/18/19 connected parts at colour LOD0/1/2/3. [Source gates](review/before/gates.md) · [candidate gates](review/after/gates.md) · [full-precision motion score](review/after/audit-summary.json)

## Runtime contract

The four actor rows retain `Spine2`, `Neck1`, `Head`, skins `wolf_a/b/c`, the 0.875 s impact and strides 0.4545 / 0.7035 / 1.275. MM8 scales are 237.39035344936403, 272.99748212464795 and 320.4766210711113. Xeen A uses the first scale. Full manifests in both private roots compare byte-for-byte against the live manifests. Xeen Wolf B still binds `xeen_saber`. Both attack roles and cast use `Attack`. All eleven source clip names and durations survive, including historical `Walking` and `Running`. Cooked nodes, animation channels, keys, skin joints and inverse binds are checked against the matching uncooked revision. [Source and cooked hashes, clips and rows](review/contracts.json) · [four cooked texture paths](review/after/cook.json)

The staged MM8 validator loaded 198 descriptors on 61 models and Xeen loaded 342 on 95, with zero refused on each revision. The MMMerge every-binding regression exercised 647 descriptors on 185 models with zero failed. The wolf-specific regression spawned all three MM8 tiers, exercised their native sizes and animation states, and checked the historical clips and durations. Both regressions passed on each revision. The Xeen generator check compared 33 tables, 5,675 rows and 11 other files, with zero differing rows and zero stale files. Both runs reported the existing missing-spawn-slot notices for XD-18, FD-03 and FD-04. [Baseline runtime logs](review/before/) · [candidate runtime logs](review/after/) · [Xeen generator output](review/after/xeen-check.txt)

## Visual review

The synchronized comparisons use the same camera and clip fraction on both sides, with the three MM8 tiers shown at their native relative scales. In Standing the candidate carries its muzzle a little higher. Walk2 keeps the low, forward-reaching silhouette. The curved tail, mane tips, green eye and jawline stay identifiable through the leap. Hit recoils through a lower head and more widely braced forelegs across all four bindings. Teeth remain present in the forced far mesh, where the muzzle, paws and fangs show the original coarse facets. The shared detached-parts audit sampled 18 components across all 11 clips and found zero detached. At Attack frame 23 the two upper-mouth components remain 12.3 and 10.8 mm from the moving jaw in the audit's root-lift diagnostic, the same values as the source. [Mouth and Sprint comparisons](review/lods.jpg) · [source attachment audit](review/before/attachment.txt) · [candidate attachment audit](review/after/attachment.txt)

The viewer checker loaded all four tier bindings, switched 48 tier/clip combinations and recorded zero failures and zero browser errors. The model-specific regression also verifies `Walking` at 1.0 s and `Running` at 0.625 s. The separate native engine captures use monster table IDs 85–87 in Dagger Wound Island and 11410 in Vertigo Meadows. They exercise the actual mounted bindings with `evt.PlayActorClip`. Engine capture time follows its frame clock. The synchronized viewer and 120 Hz sole check give the exact impact comparison. [Viewer check](review/viewer-check.json) · [wolf regression](review/after/mm8_wolf_actor_models_keep_native_sizes_and_roles.log)

At the largest MM8 scale, 6.68%, 7.33% and 7.45% of the LOD3 shadow samples lie more than one world unit outside colour LOD0, LOD1 and LOD2 respectively. The full source and candidate shadow measurements are identical. The visual check compares shadow quality 1 and 3 at 480, 990 and 1,900 world units. In the paired frames the candidate shows the same coarse far silhouette, with no additional triangular shadow blotches visible on the near flank or legs. At 1,900 units a passing NPC partly overlaps the group. The diagnostic camera hides scenery that would cover the actors. The regular MM8 and Xeen tours retain the scenery. [Shadow measurements](review/after/shadow.json) · [full frames](review/game/shadows.jpg) · [matched crops](review/game/shadow-detail.jpg)

## Staged tour methodology

The Xeen capture tours mark Vertigo's introduction as already seen in the disposable run so its message cannot pause the actors. The verification reads each run's selected asset root and binary hash and checks that every final native PNG belongs to that tour. [Baseline receipt](review/before/runtime-status.txt) · [candidate receipt](review/after/runtime-status.txt) · [short report](worker-report.md)


## December 3 installation

The installed MM8 regression passed native sizes and animation roles. Mounted game tours exercised MM8 Dire Wolf A, B and C (85–87) and Xeen Dark Wolf (11410) in Standing, Walk2, Attack and Hit, plus forced LOD0–3. All four bindings exactly match the reviewed fragments. Xeen’s Sabertooth and Snow Beast retain their own models.

The canonical source and staged desktop cook matched SHA-256 after installation. All 4 referenced texture files matched individually. The winding check found zero inverted closed parts. The Xeen source family and its per-tier overrides are recorded in the install receipt.

[MM8 engine capture](review/installed/mm8/attack.png) · [Xeen engine capture](review/installed/xeen/attack.png) · [Installed consumer checks](review/installed/verified.json) · [Source, cook, textures and bindings](review/installed/install.json) · [Winding](review/installed/winding.log) · [Rollback assets](work/before_rework/)
