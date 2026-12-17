# rob_executioner (Rise of Baa: Archdevil Executioner 667-669, 671; Maestro xm1024)

## F5 installation on 2026-12-12

Installed 7c635e37 over 115c4aa0. The calf and jaw skin now follow the B and C skin ramps.
Rebuild with work/f5.sh from work/before_f5/. It applies scripts/skin_mask.py to the accepted forearm repair and transfers the far maps again. All 4,326 animation channels, 8 meshes, nodes and skins match. No escaping faces in the UV check. The viewer bakes the moving Scythe socket into its own copy.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 54 times with no failures. Composite viewer passed. Logs in
rob_dwarf_claude/work/install_batch.d8OWumpz/.

Earlier build notes below describe their individual revisions.

## Forearm graft fix f3a (2026-12-12, audit lane F3; INSTALLED 2026-12-12 by `scripts/install_f3.sh`)

The audit blocker (both forearms broken in two, every tier) was a gap: the body forearm ended in an open ring at
t 0.42-0.53 along Forearm->Hand, the grafted devil hand's bracer stub began at t 0.58. `scripts/forearm_bridge_ex.py`
(uv_ex3 -> `work/uv_ex4.blend`) deletes the caps, smooths the body ring, stretches the stub up to just under it and
zips the two rings with a band textured from the stub faces. `scripts/f3_rebuild_ex.sh <rev>` runs bridge, runtime
build (far LODs through lod_repair), scythe chain (no re-solve), gates and viewer; e3 is kept in `work/f3/`.
`gates_ex.sh` now runs `rise_of_baa/scripts/graft_seam_gate.py` (open edges, enclosed stubs, cover gap, stretch at the
join, every clip) into `review/gates/graft_seam.txt`: PASS, 0 open edges (e3: 27/28 bare edges). Proof in
`rise_of_baa/audit_20261212/executioner/fix_F3/`. Export sha256 115c4aa0 = assets_source; assets_dev
827b77d6. `install_f3.sh`: body GLB only (the scythe is unchanged), cook sidecar kept, winding 0, actor validation
0 refused, viewer rebuilt, check_viewer and check_composite clean, Android cook; e3's 8 stale Android textures
removed (keys from `work/f3/rob_executioner_e3.glb`; logs in `work/install/`).

## INSTALLED 2026-12-11 (e3, orchestrator 2: e2 accepted, then a 0-credit eye tint)

- **e3 = e2 + eye tint.** `compose_head_ex.py --stage final` now gives the emission-mask texels a deep red-orange
  ramp by their own luma rank (keys sRGB 110,22,3 / 185,58,8 / 240,120,24; `EYE_TINT=0` turns it off): the
  untone-mapped emission over the old pale-orange paint summed to yellow-white. Expected colour at the core
  (`work/eye_sim.py`): engine sRGB 255,136,25 (Maestro 245,139,21); the review viewer's ACES tone mapping shows the
  cores light yellow-orange (`review/eyes_e3_a.png`, `eyes_e3_c.png`). e2 kept in `work/e2_textures/`.
- **Installed** with `scripts/install_ex.sh` (log `work/install.txt`): sources
  `assets_source/engine/models/rob_executioner.glb` `f412a9ce22a2db63090083d594109f3cea20bfbd3d72aae87756eb31cd48f1f8`
  and `rob_executioner_scythe.glb` `7c4363f85f51e5bb3e287d35d5cc6e2cad8379849040a4c7117b932ae50c7df7`; cooked
  `assets_dev` copies `4961b26b…` and `9aa6f8ac…`; normal sidecar `rob_executioner.cook.yml` (the scythe has no normal
  maps, no sidecar). Winding 0 on export, source and cooked copies. `validate_after_build.sh`: 1378 descriptors on
  416 models, 0 refused (the binding is still a draft, so the executioner is not among them).
- **Binding** block "L2 executioner" in `rise_of_baa/bindings_draft.yml` (source `scripts/binding_ex.yml`, expanded
  by `binding_expand_ex.py`, inserted by `binding_insert_ex.py`): 667 ex_a, 668 ex_b, 669 and 671 ex_c, scale 117.3,
  height 269 (sprite size; MonList 200, for H3), radius 173, `attachments: rob_executioner_scythe.glb` on `Scythe`.
- **Composite row** `executioner` installed (`scripts/row_ex.py`); `check_composite.mjs` 55 of 55 families ready
  (`work/check_composite.json`). Gates on e3 equal e2's (grip PASS, winding 0, 0 escaping UV faces).
- Lease `engine:rob_executioner` released.

## State 2026-12-11 evening (rob_L2b, orchestrator 2): candidate e2 built (superseded by the install above)

The handoff below ran from step 3; e2 is the head round finished. Lease `engine:rob_executioner` held by rob_L2b
(token in `work/token`); release it on stop (`work/release_leases.sh` or `creature_workspace.py release`).

- **Masters touch (optional, kept).** `work/headtouch/touch.py` on copies: 02's dark-red ghost ear lines and refill
  seam turned to neutral hair grey (2,035 px), 04's red horn-end flecks filled from the horn (72 px) and the same
  pixels carried onto 03 (03 is not a byte mirror of 04: alpha differs in 86 px, so no full re-mirror). Alpha
  identical on every view; `head_parts_check.py` 7.2 px, as before. New hashes 02 `026baedb`, 03 `15ef1e48`,
  04 `d201f904` (00/01 unchanged); the set as passed is in `references_hd/head/round2_as_passed/`.
- **retexture_head_v2**, 10 credits, task `01a2665d-f061-766c-b855-64562d7c893a` (meshy-7, 4K, ear mesh head_v2.glb).
- **Head set.** `compose_head_ex.py` eye test widened to `h 12-50, s > 0.5, v > 0.6` (orange): 8,768 mask texels,
  hue p5-p95 17-38, 0 skin-like texels (`review/head_v2_emission.png`). `fill_ex.sh` now fills the head on
  `head_v2.glb`. Detail against the raw paint (`rise_of_baa/scripts/detail_ratio.py`, coverage `work/ex_head_cov.png`
  from `scripts/head_cov_ex.py`): fine 1.46, form 1.42.
- **e2 export.** `export/rob_executioner.glb` sha256 `f1ffe33a...`, scythe unchanged `7c4363f8...`. Emission
  1.0,0.28,0.01. Gates (`review/gates/summary.txt`) equal e1's: grip PASS, arm-hand ≤ 0.8 cm, winding 0, stretching
  0, 0 escaping UV faces, motion worst head 8.0 % in Death, body atlas 76.2 %, head 72.7 %. `ear_clear_ex.py`: 0.0 cm
  in all 18 clips. Viewer `review/viewer/` revision e2, check exit 0.
- **For the orchestrator before install:** `review/maestro_head.png`, `review/maestro_stand.png`,
  `review/maestro_clips.png`, `review/shots_ex_{a,b,c}/head_{f,q,l}.png` (full size), `review/head_tiers_e2.png`,
  `review/hands/e2_grip_sheet.png` and the shared 16-panel sheet `rise_of_baa/grip_audit/executioner_sheet.png`
  (row `executioner` added to `grip_audit/audit_list.tsv`; `scripts/grip16_ex.sh`; 5 rows x 4 views. Its header says FAIL only because the run includes Death: its "worst" row is Death 0.146 s, after the scripted let-go at 0.125 s as the fingers open; the 16 held clips PASS in `review/gates/grip_audit.txt`).
- **Next:** on "install rob_executioner": composite row (`scripts/row_ex.py`, then `check_composite.mjs`), both GLBs
  with `tools/install_model.py --engine`, binding with the Scythe attachment, normal sidecar
  (`rise_of_baa/scripts/rob_normal_sidecars.py`), `validate_after_build.sh`, ledger, release the lease.

## Handoff 2026-12-11 (L2 stopped by the coordinator; the job moves to a new orchestrator)

**State: candidate e1 is complete and NOT installed.** The coordinator accepted the body, the scythe, the grip, the right hand and MM9's diagonal cut. It held the install for one head round: orange burning eyes, pointed ears, black crest and fuller beard, then AttackMelee2. That round is half done. Lease `engine_rob_executioner` was released 2026-12-11 (token `1f1d2ec5...`); claim a new one before any paid job.

Last good files (P = `level_generation/creatures/rob_executioner_claude`):
- `export/rob_executioner_e1.glb`, sha256 `70a80d12155dadad7478fa385f8aa828737f6878680f2651da2b5b9d5ba2ad85`: candidate e1, what the viewer shows, all gates in Results below.
- `export/rob_executioner.glb`, sha256 `e43eaee5d3b425f54efd564905141e8ef1c38f4a4c48383b523079d10a67f2b0`: e1 plus the pointed ears and the AttackMelee2 arm clear, still with the e1 head paint. The gates after the scythe chain pass (grip PASS, winding 0, stretching 0, 0 escaping UV faces on every LOD), but `e1_finish.sh` has not run on it.
- `export/rob_executioner_scythe.glb`, sha256 `7c4363f85f51e5bb3e287d35d5cc6e2cad8379849040a4c7117b932ae50c7df7`: unchanged since e1.
- `work/uv_ex3.blend` (`9e1cdc8a...`): the source blend with the ears. `uploads/meshy/head_v2.glb` (`050dda87...`): the head piece with the ears, HeadUV as UVMap, for the head retexture.

Done in this round:
1. **Pointed ears (mesh, done).**
   - `scripts/ears_lib.py` and `scripts/ears_ex.py` changed `work/uv_ex2.blend` into `uv_ex3.blend`: 38 ear vertices moved, at most 6.85 cm (out, back, up), weighted fully to Xhead.
   - The rebuild (`work/rebuild_ears.sh`) regenerated every LOD.
   - `scripts/ear_clear_ex.py` reads 0 cm of ear inside the body in all 18 clips, and the lowest ear point stays above the floor.
2. **AttackMelee2 (done, kept).** `scripts/arm_torso_clear_ex.py` now searches with the helper bones in mind; `armfac` covers the half-turning `UpperArm_h` skin.
   - The left arm in the torso went from 5.1 cm to 3.9 cm, within the target of 4.1.
   - The gesture is kept: hand reach 83.6 cm against 84.2.
   - The shoulder jitter against MM9 is 4.46 deg/frame, down from e1's 10.74.
   - Three low-pass variants were tried and rejected: AttackMelee2 stayed at 4.5-5.6 cm, or Block went to 5.9 cm.
   - This is in `export/rob_executioner.glb`. The jitter gate's other nine fails are e1's, unchanged.
3. **Beard (body paint, done in the textures, not in any export).**
   - `scripts/beard_ex.py` is called by `compose_ex.py --stage final`. It paints black on the chin, the jaw's underside and the goatee's point, which are body faces because the head piece ends below the lip.
   - The beard is taken out of every tier region.
   - `textures/ex_basecolor.png` and `compose_head_ex.py --stage final` (still on the v1 head) were re-run at 18:53.
4. **Emission colour.**
   - `scripts/build_runtime_ex.sh` now sets 1.0,0.28,0.01 linear, which is Maestro's eye median, sRGB 245,139,21.
   - The old value, 1.0,0.62,0.12, made the eyes pale.
   - Not yet in an export.
5. **Head masters (L1).**
   - L1 painted them on our head renders `references_hd/head/input_renders/` (`scripts/head_renders_ex.py`).
   - **Round 1 failed three of three** (`references_hd/head/reviews/r1.md`, `r2.md`, `r3.md`). The outer alpha was exact, but the horn, hairline and ear-back boundaries had moved 10-45 px onto the hair.
   - The identity passed: orange eyes with flames, pointed skin ears, beard.
   - I sent L1 exact part-ID masks (`input_renders/parts/`, from `scripts/head_parts_ex.py`) and a checker, `scripts/head_parts_check.py`. The target is every wrong band ≤ 8 px; the renders themselves score 7.2.
   - L1's fix pass was running at the stop. The masters changed at 19:10, and the checker read 4.5 px at most on an earlier pass.
   - **Round 2 has not been run. It is the last round allowed.**

Next steps, in order, from `P`:
1. Wait for L1's report on the fix pass. Then run `python3 scripts/head_parts_check.py references_hd/head work/headfix/check`: every band must be ≤ 8 px. Read the five masters at full size: texture copy, no flat fills, the horn bases sharp.
2. Three fresh reviewer subagents, one per number N, each told to follow `references_hd/head/REVIEW_BRIEF.md` with its "Round 2" section. Verdicts go to `references_hd/head/reviews/round2/r<N>.md`. The set passes with at least two passes and no hard fault. After a failed round 2, L1 makes one targeted fix and the orchestrator checks it at full size (ORCHESTRATOR.md 4.1).
3. Write the uploads with `python3 scripts/head_uploads_v2.py` (alpha ≥240 → 255, <8 → 0, RGB 0 under alpha 0 → `uploads/head2/`). Claim a lease: `python3 tools/creature_workspace.py claim --project $P --identity engine_rob_executioner --owner <you>`. Put the token in `work/token` and check the balance (`tools/run_creature_meshy.sh --project $P balance`).
4. Head retexture, 10 credits: `tools/run_creature_meshy.sh --project $P --token $(cat $P/work/token) submit --job retexture_head_v2 --kind retexture --request requests/retexture_head_v2.json --credits 10`. Then `... poll --job retexture_head_v2 --wait-seconds 45` until SUCCEEDED, then `... download --job retexture_head_v2`. The request is already written: the ear mesh `head_v2.glb`, the views 01/03/02/04 from `uploads/head2/`, meshy-7, original UV, PBR, 4K.
5. Head set: `HEADJOB=retexture_head_v2 bash scripts/tex.sh compose_head_ex.py --stage raw`, then `--stage final`, then `bash scripts/fill_ex.sh`.
   - First widen the eye test in `compose_head_ex.py` line 98 (now `h 28-70`, made for yellow) to the orange eyes and brow flames, about `h 12-50, s > 0.5, v > 0.6`.
   - Check that `textures/ex_head_emission_mask.png` covers the eyes and flames and no skin.
6. Rebuild: `bash work/rebuild_ears.sh`. It runs the runtime build from `uv_ex3.blend` and the scythe chain with `SKIP_PROP=1 SKIP_SOLVE=1`.
7. Finish: `bash scripts/e1_finish.sh`, after changing its `viewer_ex.sh e1` to `e2`. It runs the gates, the viewer check, every tier's shots, the grip close-ups and the Maestro sheets.
8. Run `scripts/ear_clear_ex.py export/rob_executioner_body.glb work/head_dump.npz work/head_dump3.npz`.
9. Read `review/maestro_head.png`, the head beside Maestro, and send it to the coordinator **before install**, as the coordinator asked.
10. Update this README's Results, the composite row (`scripts/row_ex.py`), then install on approval: both GLBs with `tools/install_model.py --engine`, and the binding's scythe attachment (see Install below).

Decisions: the right hand and MM9's diagonal cut were accepted by the coordinator. 03_left is 04_right mirrored (L1; the renders mirror to 9 px). Arm clear without low-pass. The beard is on the body paint.

Meshy: 40 credits, unchanged in this round.
- `executioner_smart_v1`, 5 credits: `01a26511-f3a1-7645-9c19-9a0ab9cf7ce6`
- `scythe_smart_v1`, 5 credits: `01a26511-fde8-7190-9ddb-3e2e3da1e645`
- `retexture_scythe_v1`, 10 credits: `01a26540-b68a-7623-921e-8cb7918f53c5`
- `retexture_body_v1`, 10 credits: `01a2657c-d961-74c1-af25-cf73fa32b237`
- `retexture_head_v1`, 10 credits: `01a2657c-ef39-73a6-bfe7-487d62f9f955`

Planned and not submitted: `retexture_head_v2`, 10 credits.


Lane L2 (`../rise_of_baa/lanes/L2.md`), a V of the Baa devil (`../rob_devil_claude/`, installed r6), built on the
Archdevil's route (`../rob_archdevil_claude/`). **Candidate e1, not installed.** Outputs: `export/rob_executioner.glb`
(body, clips, the socket node `Scythe`) and `export/rob_executioner_scythe.glb` (the prop). Review viewer:
`review/viewer/` (http://127.0.0.1:8912/level_generation/creatures/rob_executioner_claude/review/viewer/; the scythe is
baked into the viewer copy only, `scripts/bake_prop_ex.py`). Composite row `executioner` in
`../rise_of_baa/viewer/families.json`. Sheets beside Maestro: `review/maestro_{stand,head,clips}.png`
(`scripts/maestro_sheets_ex.sh`).

Install (when told to): both GLBs with `tools/install_model.py --engine`, and the binding's
`attachments: [{model: <path>/rob_executioner_scythe.glb, node: Scythe}]` (the goblin's sword route: the engine
places the prop at the node's pose, its own keys included).

## Route

1. Masters `references_hd/` 00-04 and `prop_scythe/` (L1, passed the three-reviewer gate; 02_back fixed by L1).
   `prep_ex.py` -> `uploads/`: alpha cleanup, the side views' skin graded to 01's, the chest pentagram turned
   point-down (`fix_03_pentagram.py` for 03's edge-on ring). `prep_scythe.py`: 00 rescaled by 1/1.3 to 01/02.
2. Meshy Smart Topology `executioner_smart_v1` and `scythe_smart_v1` -> `clean_ex.py` (registered onto the devil's
   clean body, pieces labelled by `parts_ex.py`: skin, horns, rigid torso pieces, shoulder plates, head pieces,
   greaves, about 30 skirt strips and their studs).
3. Warp onto the devil's body, then `inflate_ex.py`: the masters are heavier than the devil (L1's gate: arms,
   shoulders and legs 3-6 cm outside his outline), so the skin moves out along its normals by per-bone amounts
   (upper arm 1.5 cm, thigh 1.4, clavicle, forearm and calf 1.0, chest 0.5-0.8), the armour riding along.
4. The devil's MM9 STAGE1DEMON rig and grafted five-finger hands (`rig_ad.py` route); skirt strips weighted as strips
   (thigh share halved below the belt). Region reduction to 9,201 triangles (8,920 after the hidden hand pieces go at export).
5. UVs (`claude_shared/uv_atlas.py`, body 2K, head 1K); Meshy retextures `retexture_body_v1`, `retexture_head_v1`
   (provisional head views: crops of the body masters, `head_uploads_ex.py`; no head turnaround yet) and
   `retexture_scythe_v1`; `compose_ex.py` (grade, region mask: armour, gold, skin; ramps `ex_a`, `ex_b`, `ex_c`),
   `compose_head_ex.py` (eyes to emission), gutter fill last.
6. `build_runtime_ex.sh`: export, the devil's MM9 clips and posture layer, floor fix, head bump, `arm_clear_ad.py`
   (hands out of the body in Death and Dead), hand weights, LODs, `lod1_seamlock.py`, shadow LODs, tiers, emission,
   checks, the LOD ladder.
7. `scythe_ex.sh`: the scythe and everything that holds it (below).

## The scythe

- **Prop** (`scythe_prop.py`): the Meshy scythe with its blade lengthened about 1.5x from the root (coordinator), in
  a grip frame (origin on the haft axis at the red wrap, +Y to the head, +Z the blade's direction), 2.08 m long
  (0.95 of his standing height). The lumpy Meshy wrap (radius 2.3-4.0 cm, off the axis by up to 1.5 cm) is made round
  where the fist closes. LODs: `build_lods.py` subsets of the full mesh, then each level's own UVs and textures
  (`unwrap_lods.py`, `transfer_textures.py`, `apply_bake.py`: the subsets kept the Meshy UVs and a fifth of the faces
  reached off their charts), levels 1-4 promoted to LOD0-LOD3 (`scythe_promote.py`), the full level dropped.
- **Fist** (`grip_solve_ex.py`, after the devil's whip grip): the handle across the palm channel under the curled
  fingers, each finger solved round the round wrap; the index closes 5 deg more than the clearance optimum so the
  shared grip gate's 100 deg wrap holds (99 without). Socket frame from the solved fist.
- **Hold** (`hold_ex.py`): the right arm solved on Standing's first frame so the socket sits beside the hip with the
  haft upright and the blade forward (Maestro's stand); per clip the hold takes a share K of the clip's own right-arm
  motion (Walking and Backpedal 0.2, Running 0.25, idles 0.35, hits and blocks 0.45, AttackMelee2, AttackRanged 0.5).
  **The swing**: MM9's AttackMelee with the hold at K = 1: the arm rises out to the side and comes down across the
  body, which carries the scythe from high right to low left in front of him. anim_library was checked first (1Hand
  Sword-Attack-R1..R7, Mace-Attack-R1..R3, Spear-Attack-R1..R7; the rob_soldier retarget route); MM9's own attack on
  the hold already reads as a reaping cut (`work/scythe/attack_try.png`) and keeps the devil's MM9 timing and body
  motion, so no library clip was retargeted.
- **Arms out of the torso** (`arm_torso_clear_ex.py`, two passes; the coordinator's note on the heavier body): the
  inflated arms on MM9's clips reach up to 6 cm into the torso where the Archdevil's reach 2.5-4.8
  (`arm_torso_ex.py`, the arm-hand gate's inside test). The upper arm's track is resampled at 48 fps and turned about
  the shoulder by the least angle that brings the arm within 3.5 cm (at most 14 deg here), eased in and out over
  0.15 s and never deeper on a key that needed no turn.
- **Floor and body guard** (`prop_guard_ex.py`, three passes): the hand's track resampled at 48 fps; where the prop
  would go under the floor (1.5 cm) or into the body, the wrist turns by the least angle that clears it (up to
  22.5 deg in the walks), eased over 0.15 s.
- **Death** (`death_drop_ex.py`): the hand lets go at 0.125 s, as the held scythe would first enter the body; the
  socket node's own keys (48 fps) tip it over about its butt onto the floor (0.55 s, falling ease) and it lies flat
  beside the corpse through Dead; the fingers open from the fist to the clip's own over 0.2 s.

## Results (candidate e1, `review/gates/summary.txt`)

| Check | Result |
|---|---|
| Triangles | body 8,920 (LODs 8,920 / 4,460 / 1,593 / 511); scythe 1,012 / 464 / 189 / 75 |
| Textures | body 2K atlas 76.2 %, stretch p90 1.29; head 1K 72.7 %; scythe 1024 / 512 / 256 / 128 per level |
| reduction_uv_audit | 0 escaping faces on body and head LOD1-3 and on every scythe level |
| Winding, bone lengths | 0 inverted parts, 0 stretching |
| Floor (body) | living clips within 4 mm |
| Arm-hand gate | no frame over 1 cm in any clip (right hand 0.8 cm at the end of Death and in Dead); hand edges at most 3.41x (the thumb base in the fist; G5 allows about 4.5x) |
| Grip gate (`rise_of_baa/scripts/grip_audit_gate.py`) | PASS on the 16 clips where he holds it: offset 0.21 cm, angle 3.9 deg, sink 0.40 cm, wrap index 101 / middle 121 / ring 114 deg, thumb gap 0.20 cm |
| Scythe in floor and body (`prop_check_ex.py`) | no frame under -1 cm in any clip (living clips 1.5 cm or more above, Death 0.3, Dead 0.8); no frame over 1 cm into the body except 3 in Death (up to 1.5 cm, as he lets go) |
| Arms in the torso (`arm_torso_ex.py`) | at most 3.8 cm except AttackMelee2 left 5.1, Death right 4.1, DodgeLeft right 4.0 (the Archdevil reaches 4.8 in Taunt; 3.1, 3.3, 3.9 in those clips) |
| Motion against MM9 | Standing 0.59, Walking 0.72, Running 0.66, AttackMelee 0.50, Death 0.95; worst region beyond Standing: head 8.1 % in Death (limit 12 %) |
| Viewer (`run_creature_review.py check`) | exit 0, 18 clips, 3 tiers, no console errors |

Read by eye: the grip close-ups (`review/hands/e1_grip_sheet.png`: stand, walk, wind-up, sweep from front, side and
top), every tier's sheets and the Maestro sheets; the scythe levels side by side (`review/scythe_lods.png`).

## Known differences from Maestro

- Maestro holds the scythe in his left hand; the brief and this model use the right (socket on the right hand).
- Maestro floats with a raised knee; the masters stand him on both feet.
- Maestro's attack is a flat one-handed sweep at hip height; this swing is MM9's diagonal cut.
- e1's head set is provisional (crops of the body masters); its eyes glow pale yellow where Maestro's burn orange
  and its ears are round (the head round in the Handoff fixes both).

## Credits

40 in total: `executioner_smart_v1` 5 (task `01a26511-f3a1-7645-9c19-9a0ab9cf7ce6`), `scythe_smart_v1` 5
(`01a26511-fde8-7190-9ddb-3e2e3da1e645`), `retexture_scythe_v1` 10 (`01a26540-b68a-7623-921e-8cb7918f53c5`),
`retexture_body_v1` 10 (`01a2657c-d961-74c1-af25-cf73fa32b237`), `retexture_head_v1` 10
(`01a2657c-ef39-73a6-bfe7-487d62f9f955`); all in `creature_3d_progress.json`.
