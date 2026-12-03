# MM6 Cleric of Baa on the MM9 Evil Sorcerer rig

This is the A4 caster pilot for Cleric A, B and C (monster IDs 490–492). The review package pairs the backed-up source with the staged body and original ankh staff. The game review uses a private desktop cook. The user chose the original Cleric on 2026-12-02. The installed body, staff and three bindings were verified against the pre-pilot backup. All six [Cleric actor regressions](review/game/retained_original_actors.log) passed on the installed assets. The A4 caster rollout is closed.

## Candidate and results

The selected body is [export/mm6_cle.glb](export/mm6_cle.glb), with [its staff](export/mm6_cle_staff.glb) and [the three actor entries](export/actors.yml). The private desktop cook is in [work/cooked/worlds/mm6/models](work/cooked/worlds/mm6/models). The staged candidate is archived for comparison.

| LOD0 measure | Original | Candidate | Target |
| --- | ---: | ---: | ---: |
| Attack motion relative to the MM9 biped reference | 0.67 | **0.945** | ≥ 0.90 |
| Worst live-role region excess over Standing | 16.3% (Attack arm) | **11.7% (Walking cloth)** | ≤ 12% |
| Atlas coverage | 44.6% | **58.0%** | ≥ 55% |
| Fragment surface | 2.7% | **2.7%** | < 5% |
| Visible triangles, LOD0 / 1 / 2 / 3 | 7,361 / 3,679 / 1,840 / 919 | **7,361 / 3,605 / 1,434 / 698** | descending |
 
The shadow ladder matches the colour ladder. The Attack arm measures 11.6 percentage points above Standing. The common project score covers live roles. The raw audit also records folds during the forward fall and corpse pose, with cloth readings of +29.1 and +18.7 points respectively. Both poses passed the shared contact and deformation gates. [Scored measurements](work/checks/summary.json) · [Raw clip measurements](work/checks/motion_final/mm6_cle.json) · [Texture measurements by LOD](work/checks/texture.json)

- The shared runner passed **8,898 checks**, with 172 informational entries, 64 inapplicable entries, zero failures and zero unverified results. It sampled all ten clips, four visible LODs and four shadow LODs. All 480 palm/finger-to-staff distances passed. The largest was 2.113 mm. All 80 grip penetration, 80 palm direction and 80 minimum finger curl checks passed. Maximum penetration was 1.276 mm. The strongest running clearance correction swings the cloth from its collar by 20.11 degrees. [Full gate results](work/checks/gates_final/gates.md) · [Cloth corrections](work/cloth_correction_m.json)
- Body and staff had zero inverted closed parts. All three Clerics passed floor, stride and gait checks. Walking and Jog measured 0.9316 m and 1.3225 m per cycle. Both independent stride estimates agreed within the audit tolerance. All six wander/chase cases scored a slide ratio of 1.00, at playback rates of 1.10–1.46. [Winding](work/checks/winding.log) · [Floor](work/checks/floor.json) · [Stride](work/checks/stride.json) · [Gait](work/checks/gait.json)
- The isolated game passed all six Cleric regressions for shared tier height, right-palm charge, timed follow-through, staff-head launch, air glow and head look. The MM6–MM8 binding test built 647 descriptors on 185 models with zero failures. Xeen loaded 342 descriptors on 95 models with zero refusals. Its read-only content check reported zero differences and zero stale outputs. [Cleric checks](review/game/verified/mm6_cleric_actor.log) · [MM6–MM8](review/game/verified/mm6_mm7_mm8_actor_models_build_every_binding.log) · [Xeen models](work/checks/xeen_models.log) · [Xeen data](work/checks/xeen_world.log)

## Visual review

The viewer opens the backed-up and staged GLBs side by side. There are 45 paired captures, 15 per tier, covering all ten clips, the role-specific release frames and head, grip and shoulder views. The browser independently checked the served body and staff bytes, the shared camera, both clip names, scrub fraction and staff attachments. The generic checker completed 33 selector switches with zero browser errors. [Open the live viewer](http://127.0.0.1:8912/level_generation/creatures/mm6_cle_rework_codex/review/viewer/?t=0&role=standing#mm6_cle) · [Capture manifest](review/shots/captures.json) · [Served model hashes](review/shots/sources.json) · [Browser check](work/viewer_check.log)

| Tier A | Tier B | Tier C |
| --- | --- | --- |
| [Green and rust](review/shots/Cleric_A.jpg) | [Blue and pale grey](review/shots/Cleric_B.jpg) | [Tan and red](review/shots/Cleric_C.jpg) |

The in-game captures use New Sorpigal and Agar’s Laboratory. Each scene has the original model, staged candidate and archived native sprites. The game applied identical requested camera poses within each scene. The native summon command permits positional jitter between runs. Full-size captures and the game’s camera records sit beside the contact sheet. [Game comparison](review/game/verified/comparison.jpg) · [Full game captures](review/game/verified)

## Source and runtime identity

| Asset | Original SHA-256 | Candidate SHA-256 |
| --- | --- | --- |
| Body source | `7a88cc44f60b3234e0f9e071b8c54d851a953a7612c9e5cba3d35566f677983d` | `d8e601c1474d2a876648a5264122cbcd4db188502b7b861b7fd7e027ff06e3ae` |
| Body desktop cook | `8c991d6d4c4b20870bd7530ef7b915f207e46b7794819a2f210eff7283dc680c` | `a29ea493e706d951f0cb407d34a75a6eaa60b810acea5ed126d48c25e1acf9ab` |
| Staff source | `fc217c4f5bf4c35108836b0e8d3a68816bcc47e2aadc41b3dbc9d62ba1f4a188` | same |
| Staff desktop cook | `301e053609b7aa042bb6f51d1f4d18351872bc2453f958688dce7049295f6e04` | same |

The final receipt verifies the staged files, original source, installed files, private cook, browser and game captures against one revision. [Verification receipt](work/checks/receipt.json)

## Art and game contract

The native sprite table assigns cl1sta to palette 674 (green tunic, rust mantle), cl2sta to 675 (blue tunic, pale mantle) and cl3sta to 676 (tan tunic, red mantle). The brief called out blue and white for A. This candidate follows the native A/B/C mapping and the three original bindings. [Native frames](review/native_tiers.png) · [Palette and input hashes](work/inputs.json)

The geometry comes from the approved Smart Topology cleric, its five HD views, head turnaround and painted body/head. The repack keeps the original texels at the original scale, moves charts by whole pixels and bleeds the gutters. This retained the face, hair, stole symbol and gold trim. The 1,600 × 1,024 atlas serves LOD0/1, with 800 × 512 and 400 × 256 maps for the two far levels. The original source includes the body and head paint passes. This rework used **0 of 45 Meshy credits**, with zero submitted jobs or purchased clips. [Original art and user reviews](../mm6_cle_claude/README.md) · [Reduction and hand sources](../mm6_cle_reduce_claude/README.md)

The fitted joint frames follow the Evil Sorcerer ABC through its local converted GLB. The existing Cleric pivots set the proportions. The MPFB source supplies each hand’s five three-segment fingers, its posed coordinates and its skin weights. The left-hand grip and the measured sole vertices survive decimation. The right hand articulates independently. The tunic, mantle and staff use the original Cleric as their motion reference. Cloth clearance uses the actual connected garment through all four LODs, with the opening at its collar.

Attack follows the donor ranged motion. Cast blends a separate donor clip with the free-hand gesture. The 0.541 s release and 1.125 s authored follow-through preserve the game’s 0.75 s action. Ranged effects and projectiles originate at the staff head. Cast glows and releases at the right palm. The native walking period is 0.75 s and the reviewed forward fall runs 1.75 s. Standing, Walking, Jog, Running, Fidget, Attack, Cast, Hit, Death and Dead are present. All three rows retain their scale, material variant, attachments, look nodes, upper-body root and gameplay events. [Donor and clip timings](work/roles.json) · [Candidate bindings](export/actors.yml)

Only MM6 binds this body. Ten Xeen rows bind the separate Xeen body. Those ten Xeen bindings use the same MM6 staff, whose source and cooked bytes match their respective original files. The private control tree uses the original body for baseline captures. For the sprite control it redirects the Cleric atlas names to the 59 archived indexed BMP files, retaining the native frame timings, palettes and scale.

## Reproduce from the backed-up source

Run from the repository root with this project's existing lease. The shared Blender wrapper starts a private factory session with four threads. Its final numeric report carries the body and staff SHA-256. All generated art, intermediate geometry, configuration and game captures live under this project.

```bash
p=level_generation/creatures/mm6_cle_rework_codex
tok=$(python3 -c 'import json; print(json.load(open("output/creature_3d_locks/mm6_cle.json"))["token"])')
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
heavy() { output/xeen_model_remake/heavyslot.sh "$@"; }
blend() { heavy 16 tools/run_creature_blender.sh --token "$tok" "$@"; }
run() { heavy 4 python3 "$@"; }

run "$p/scripts/inputs.py"
blend "$p/scripts/hand_source.py"
run "$p/scripts/atlas.py"
blend "$p/scripts/lods.py"
run "$p/scripts/build.py"
run "$p/scripts/finish_materials.py"
blend "$p/scripts/drape.py"
heavy 4 bash "$p/scripts/stage_and_measure.sh" --finished
blend "$p/scripts/gates_blender.py" "$p/export/mm6_cle.glb" \
    --config "$p/gates.json" --out "$p/work/checks/gates_final"
run "$p/scripts/game_control.py"
heavy 6 bash "$p/scripts/game_checks.sh"
```

With a local HTTP server serving the repository on port 8912, capture and verify the same Three.js camera on both sides. The capture script checks both clip names, the selected tier, scrub time, attachment and camera state on each image. The browser check switches through all tiers and clip options.

```bash
heavy 4 node "$p/scripts/capture.mjs"
heavy 4 python3 tools/run_creature_review.py --project "$p" --port 8912 check
run "$p/scripts/sheets.py"
run "$p/scripts/receipt.py"
```

The original accepted sources are in `work/before_rework/`. The immutable paint, MPFB, ABC, donor and Xeen source hashes are in `work/inputs.json`. The stage script compacts the export, cooks only the two project models and atomically replaces their names in the private preview tree. The preview and control trees can be regenerated from these scripts. The lane lead owns artistic review and any subsequent installation.
