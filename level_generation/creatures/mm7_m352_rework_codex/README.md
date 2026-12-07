# MM7 Peasant Human1 Male

The user approved the revised civilian walk on 2026-12-02. The installed model serves nine MM7 palettes and Xeen’s Rhett the Wimp. [Approved source](export/mm7_m352.glb) · [Installed game captures](review/installed/townsfolk.jpg)

## Installation

The installed source and desktop cook match the reviewed SHA-256 values, and all 24 referenced runtime textures match. The ten actor bindings received the reviewed scale, walk stride and run stride. [Install receipt](review/installed/receipt.json)

In the installed MM7 scenario the peasant entered Walking at 140 game units per second. All ten floor checks, the MM7 Standard and MAW gait checks and the shared actor regression passed. The game accepted all 276 MM7 and 342 Xeen descriptors. Xeen’s generated-world check found zero differences and zero stale files. [Wander trace](review/installed/wander.log) · [Floor and gait measurements](review/installed/gaits.json) · [647-descriptor regression](review/installed/regression.log) · [Xeen build check](review/installed/xeen_world.log)

## Walk revision 1

[Play pilot and revised at normal speed](review/walk_revision1/walk_1x.mp4) · [Interactive walk comparison](http://127.0.0.1:8912/level_generation/creatures/mm7_m352_rework_codex/review/viewer/?baseline=v1&role=walking&view=three-quarter#mm7_m352) · [Measurements and native reference](review/walk_revision1/report.md). The default viewer compares the pre-rework model with the installed revision. Both attack roles use the revised civilian stride. The candidate runs at 0.992 cycles/s at the verified Standard wander speed of 140 game units/s. [Frozen pilot](review/walk_revision1/v1/mm7_m352.glb)

## Review captures

[Open the interactive before/after viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m352_rework_codex/review/viewer/?t=0#mm7_m352). For stills, the arena sheets show the installed and candidate versions consecutively at the game capture’s native pixel scale. The tier sheets cover Standing, Walking, both bound attacks, Hit and the face. The [full-resolution PNGs](review/matched/) include both hands and both feet. The [forced-level game captures](review/arena_mm7/forced_lods/) and [three-angle LOD scores](review/gates/14_lods/scores.tsv) check the same model at distance.

| Palettes | In-game comparison | Viewer pose sheets |
| --- | --- | --- |
| 358–360 | [Game captures](review/sheets/arena_358_360.jpg) | [358](review/sheets/tier_358.jpg) · [359](review/sheets/tier_359.jpg) · [360](review/sheets/tier_360.jpg) |
| 361–363 | [Game captures](review/sheets/arena_361_363.jpg) | [361](review/sheets/tier_361.jpg) · [362](review/sheets/tier_362.jpg) · [363](review/sheets/tier_363.jpg) |
| 364–366 | [Game captures](review/sheets/arena_364_366.jpg) | [364](review/sheets/tier_364.jpg) · [365](review/sheets/tier_365.jpg) · [366](review/sheets/tier_366.jpg) |

The [final capture receipt](review/17_review_receipt.json) pins all 139 images to the review export and its desktop cook. The [staged floor results](review/gates/17_staged_floors.json) cover every MM7 row and Rhett. The [private-root verification](review/gates/13_private_root.json) compares the tested files with the installed bindings and rollback.

## Source and rig

1. [Rollback](work/before_rework/) holds the MM7 source and all ten MM7/Xeen binding rows. The [desktop cooker receipt](work/01_cook_receipt.json) links the differing source and runtime hashes. The [design sheet](review/01_design.jpg) shows the native-derived masters, head references and original palettes.
2. Mirror the MM9 PeasantMale library GLB using the PeasantM1 project's `scripts/mirror_glb.py` to produce `work/01_pmale.glb`. [The fit script](scripts/01_fit.py) binds the existing MM7 geometry to the translated donor joints. [The graft](work/03_graft.json) records the MPFB hand alignment and fitted thumb orientation. Run both Blender stages through [the leased launcher](scripts/bl.sh), passing the absolute [graft configuration](scripts/graft_pm1.json) to the second.
3. [The layout master](work/04_layout.blend) and [corner data](work/04_mesh.npz) are the frozen inputs to the two 4K texture jobs. The Blender layout script writes both upload GLBs. Reuse these exact files when reproducing the candidate. A new pack would require a new paint or a reprojection.
4. [The paint script](scripts/07_paint.py) transfers the original region masks and grades both new paints. Run it in the shared MeshLab environment. [The body writer](scripts/05_body.py) applies the tunic and covered trouser corrections, assembles both materials and retains the nine original palette ramps. Run with `--textured`. [The clip composer](scripts/06_motion.sh) uses the fitted MM9 poses, the [role map](scripts/roles.json), finger aliases and floor correction. [The contact pass](scripts/10_clearance.py) lets the hips move over the supporting boot, solves the knee and ankle at each plant, relaxes the wrists and gives the left sleeve clearance. The walk remains the melee and ranged action. [Clip timings](integration/clip_timings.json) include the retimed donor events.
5. [The LOD build](scripts/09_build.sh) creates the color and shadow chains, restores tier overrides and names the look joints. [The far-level bake](scripts/09_far.sh) converts the two measured +Y-down source normal maps to glTF convention before unwrapping and painting the two far levels. The close source images measured −0.96 (body) and −0.92 (head) after reduction to 512 pixels. [The binding preparation](scripts/11_review.py) sizes the model to the original Standing height and stages all affected descriptors. Xeen towns use the same MM7 townsfolk. Rhett also binds this GLB directly.
6. [Numerical gates](review/gates/), [matched viewer frames](review/matched/) and [arena captures](review/arena_mm7/) accompany the export. [Runtime capture](scripts/11_game.sh) cooks into the project's private tree. PhysFS reads a project-local hard-linked asset root with the cooked GLB, textures and bindings replaced atomically. [The capture driver](scripts/12_shots.mjs) sets the same camera and normalized clip time on both sides for each comparison. [World and binding validation](scripts/13_validations.sh) uses the isolated runner and a private asset root.

Run heavy work under `output/xeen_model_remake/heavyslot.sh` from the repository root. The Blender launcher acquires its own 16 GB slot. The LOD build expects a 16 GB slot from its caller. The review driver acquires separate 6 GB game slots and 4 GB audit and browser slots.

## Repeat the verified build

Starting from the frozen layout, the two downloaded paint jobs and the mirrored donor, run these from the project directory.

```sh
../../../output/xeen_model_remake/heavyslot.sh 16 scripts/16_refine.sh
scripts/12_finish.sh
../../../output/xeen_model_remake/heavyslot.sh 4 python3 scripts/19_walk_audit.py
../../../output/xeen_model_remake/heavyslot.sh 4 scripts/19_media.sh
../../../output/xeen_model_remake/heavyslot.sh 4 scripts/19_reproduce.sh >review/walk_revision1/reproduction.log
../../../output/xeen_model_remake/heavyslot.sh 6 ../../../tools/run_game.sh --isolated candidate-m352-walk-r1 --prepare-only --world mm7 --map 7d05.blv --assets "$PWD/work/runtime_root" --binary "$PWD/scripts/19_game_entry.sh"
../../../output/xeen_model_remake/heavyslot.sh 4 python3 scripts/17_receipt.py
```

The first command reconstructs the paint, skin, animation and LODs from the retained inputs. The second verifies the texture normal convention, measures LOD switches, runs the isolated game, exercises the viewer, captures all tiers and audits the export. The [forced-LOD tour](scripts/18_game_lods.sh) compares all nine skins up close and at switch distances. The LOD check uses the leased Blender launcher for matched front, quarter and side renders at every LOD. The viewer expects the repository review server on port 8912. The [paid-job receipt](review/gates/07_receipts.json) records the source-map resolutions, charges and UV correspondence error for both jobs.

## Bow-legged walk fix (2026-12-07)

A player reported the Winterkill men walking bow-legged. `scripts/10_clearance.py` lowered the pelvis 37 mm and bent
each support knee in the direction of its offset from the hip-ankle line, but the donor's support leg is straight, so
that direction was noise and the knees went outward (up to 16 % of the leg length; the donor and the pre-rework model
3 %). Where the donor leg is nearly straight, the bend now follows the knee hinge of the leg's deepest swing bend,
carried in the thigh's frame; swing frames are unchanged. Fixed: 3-5 %. The gait gate re-measured the stride as 1.3776
(was 1.3606) and every binding follows. Measurements and a front view: `review/bowleg_fix_20261207/` (local only).
