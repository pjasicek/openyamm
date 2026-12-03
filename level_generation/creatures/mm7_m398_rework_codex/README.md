# A6 · MM7 Skeleton Warrior · final review

The user-approved second revision was installed on **2026-12-03** for Skeleton, Skeleton Warrior and Skeleton Lord. The body, sword and both lodged-arrow models match the privately reviewed cooks, including 18 linked texture maps. Only the three Skeleton Warrior rows were updated under the shared MM7 binding lock. The new flank shaft uses its own socket. The real-speed pursuit captures show all three tier paints and the revised boot contacts. The installed MM7 validator loaded 276 descriptors on 71 models with zero refusals. [Installation and hashes](review/installed/install.json) · [Installed validator](review/installed/mm7-validator.log)

The MM7 Skeleton Warrior now plants its boots during both bound running gaits. The round-one candidate slid as much as 397.3 mm during a Jog stance and 347.1 mm during Sprint. On the repaired source those maxima are 10.1 and 4.3 mm. In the native game the maximum horizontal excursion of a grounded heel or forefoot across A/B/C was 16.8 mm in Jog and 32.6 mm in Sprint. The [final review](work/review2-result.md) gives the per-tier comparison, residual movement and method.

[Real-speed comparison film](review/locomotion-real-speed.mp4) · [sequential foot contacts](review/round2/contact-sequence.jpg) · [engine trajectories and rates](review/round2/engine-stances.json) · [hashes and changed animation channels](review/round2/receipt.json).

## Candidate

Use [the body](export/mm7_m398.glb), [short sword](export/mm7_m398_sword.glb), [shoulder arrow](export/mm7_m398_arrows.glb), [flank arrow](export/mm7_m398_arrows_flank.glb) and [the three actor rows](actors_entries.yml) together. The affected MM7 monster IDs are 397–399. Body SHA-256 is `5b5cf3f8255240c50d112f0d3af7f931126c0d24605e2ee8ee79c0b2c1cce041`. Private desktop cook SHA-256 is `c8e3ef7eb82c9869ce6cffd0e8d04475af332b03cad2b13428b392d07e3d0452`.

Round two changes the pelvis and leg animation channels in Jog and Sprint. The stride bindings are 1.2224 m and 1.6588 m. The final source sole/joint stride measurements agree within 2.1% for both gaits. Nine other clips, all colour/shadow geometry, the three prop files and the binding fragment match the accepted round-one revision. The original MM7 model supplied the helmeted skull, bony hands, sword, two lodged shafts and tier paint. The MM9 SKELETONWARRIOR supplied the motion. [Rollback GLBs and rows](work/before_review2/hashes.txt) · [round-one handoff and evidence](work/before_review2/README.md) · [original MM7 source receipt](work/before_rework/hashes.txt) · [final prop provenance](review/metrics/review1-exports.json).

## Verification

| Final check | Result |
| --- | --- |
| Complete shared gate | PASS, zero failures across 9,838 rows |
| Jog / Sprint floor, eight colour and shadow LODs | 0 mm penetration, 100% running contact, worst foot yaw 6.45° or less |
| All-clip exact hand test | Zero frames over 1 cm on either hand |
| Arrow mounts | 2,368 / 2,368 registered contacts per shaft, zero stray or sword intersections |
| Attack | Motion ratio 1.083, edge-leading peak speed at 0.7604 s against 0.750 s bound impact |
| Deformation and paint | Worst 8.5 pp over Standing, main atlas 58.9% coverage / 3.5% fragmented surface |
| Geometry | 8,187 / 4,268 / 2,037 / 812 body triangles per colour/shadow chain, zero inverted closed parts on all four GLBs |
| Private runtime | 276 MM7 descriptors accepted, 647 MM6–MM8 descriptors passed |
| Viewer | 36 selections, zero failures or console errors |

[Full shared gate](review/gates/gates.json) · [13 original checks before and after](review/metrics/review1-comparison.tsv) · [exact hands](review/metrics/arm-hand.txt) · [mount intersections](review/metrics/arrow-mounts.json) · [stride](review/metrics/stride.json) · [floor](review/metrics/floor.json) · [MM6–MM8 regression](review/metrics/engine-regression.txt) · [final gate evidence hashes](review/metrics/review1-receipt.json).

The [same-camera viewer](review/viewer/index.html) shows Standing, Walking, Attack and Hit for [tier A](review/tier-A.png), [tier B](review/tier-B.png) and [tier C](review/tier-C.png). The [arena stills](review/arena_mm7/review1/tiers.png) and the [material mappings](review/metrics/material-paths.json) document all three skins. [Body LOD overlays](review/lod-silhouettes.png) and [prop LOD overlays](review/prop-silhouettes.png) show the retained silhouettes.

## Reproduce

From the repository root with the existing lease active, run

```sh
level_generation/creatures/mm7_m398_rework_codex/scripts/round2.sh
```

This rebuilds from the pre-round-two rollback, cooks privately, runs the shared and focused gates, records both speed conditions for each tier with the shipped and final models, reconstructs the native stance trajectories and encodes the comparison film. Every heavy step runs serially under the lane slot. The frame probe reads the repository's Linux x86-64 game using GDB. The native recorder runs at 30 fps and time scale 1. All deliverables are project-local. Meshy spend was zero. The installed rollout is recorded above.
