# rob_bear: big brown bear (Summoner Beast Expert pet)

**F3c installed on 2026-12-13.** See the final section for the wrist taper and heel repair.

Lane L11 of the Rise of Baa asset job (`../rise_of_baa/ORCHESTRATOR.md`), owner `rob_L11`. A family outside the Rise
of Baa list, requested by the Summoner session: the Beast Expert's pet. Kind N (new model). No native sprite exists;
the look comes from the brief alone.

Look: a big brown bear (grizzly-like: shoulder hump, dense brown fur with lighter tips, dark muzzle and claws), natural,
not armoured, in the MM6-MM8 painted-realistic style. One look, no colour tiers.

Output: `export/rob_bear.glb`, installed with `tools/install_model.py --engine` (only on "install rob_bear"), a cook
sidecar (`../rise_of_baa/scripts/rob_normal_sidecars.py` pattern) and the binding block `# >>> L11 bear` in
`../rise_of_baa/bindings_draft.yml`. Clips: Standing, Fidget, Walking, Running, AttackMelee, Hit, Death, Dead.
Budget about 40-60 Meshy credits (ask before passing 60). For Blender work, claim `engine:rob_bear` and write the current token to `token`.

## Size references (measured 2026-12-11, `scripts/glb_extent.py`, rest extent x binding scale)

| Model | Binding scale | Width | Height | Length (units) |
|---|---|---|---|---|
| `mm8_wolf` Dire Wolf C (Pack Leader) | 320.48 | 167 | 210 | 339 |
| `mm7_m258` Griffin (fly pose, wings spread) | 62.7 | 226 | 172 | 191 |

The bear's height and radius are picked at stage 2 from these and the mesh's proportions.

## Original build history

- 2026-12-11: project created, lease claimed. Step 0 masters: `references_hd/CODEX_BRIEF.md` (text only, no input
  images); RUN 1 (00 three-quarter) through `scripts/codex_masters.sh run1`.
- 2026-12-11: five masters selected (each the second draft; RUN 1 draft 1 was cropped at the frame), RGB zeroed under
  alpha 0, sha256 in `creature_3d_progress.json`. Gate sheet `references_hd/gate_sheet.png`
  (`scripts/bear_gate_sheet.py`): all 1536x1024 RGBA, true alpha, margins 98 px or more; side profiles agree
  (height-matched IoU 0.91); the back view is about 15 % narrower than the front (w/h 0.64 against 0.76; IoU 0.76).
  00 is closer to a side view than a true three-quarter. Waiting for the orchestrator's three reviewers
  ("bear masters passed"). Codex fixes go through `scripts/codex_masters.sh fix <view> "<correction>"`.
- 2026-12-11: reviewer round 1 FAILED on 01 (six chrome claws, ring frosting) and 02 (claws toward the camera on the
  heels, 15 % narrow, banded frosting, rump cleft); 00/03/04 passed and are frozen. One review-round redraw of 01 and
  02 (`scripts/codex_masters.sh review2`; round-1 files in `raw/round1_*`). New 01: five dark claws per front paw,
  w/h 0.730; new 02: heels and pads, no claws, rounded rump with tail tuft, no cleft, w/h 0.756 (front/back IoU 0.89).
  Both came back about 12 % larger than 00/03/04 (889/895 px tall, floor y 947/952); height-matched copies (scale
  0.891, floor y 893) are in `work/scaled_alt/` (`scripts/rescale_view.py`) if the orchestrator prefers them. Waiting
  for round 2.
- 2026-12-11: on the orchestrator's word the height-matched copies are the selected 01/02 (`scripts/swap_scaled.sh`; unscaled redraws in `raw/round2_*`); gate sheet rebuilt. Waiting for round 2.
- 2026-12-11: reviewer round 2 FAILED on 02 (six legs: an extra outer pair with heel pads beside the near hind legs).
  No more Codex rounds; the lane's targeted fix (`scripts/round2_fix.sh`): `scripts/fix_02_outer_legs.py` cuts the
  outer pair from the alpha along guide lines read 3-5 px inside the hind legs' seams (no repaint; 2 px fur fringe;
  the flank curves into the leg from y 470; the heels below y 852 untouched), before/after
  `work/02_back_before_after.png`; 03 rescaled x1.103 to 784 px, floor y 902 (as 04). Previous files in
  `raw/round2_02_back_scaled.png`, `raw/round1_03_left_unscaled.png`. Accepted as is by the orchestrator: ring
  frosting in 01/02, 02's plush look, the tan muzzle, the 02 vs 01 leg track. Waiting for the orchestrator's check.

- 2026-12-11: **masters passed** (the orchestrator's check after round 2): 00 5661fd69, 01 dc4ef261, 02 47c141e4,
  03 ff7d475d, 04 d596e366. Uploads (`uploads/`, `scripts/prep_uploads.py`) made from this set.
- 2026-12-11: **Smart Topology** `bear_st_v1` from 00 (meshy-t2, 15k target, untextured; 5 credits):
  `meshy/bear_st_v1/model_urls_glb.glb` (sha 06f826cd), 16,425 tris in 6 pieces (body, nose, two ears, two eyes),
  0.622 x 1.0 x 0.698 m (x, y, z). **Width against 01** (`scripts/width_vs_front.py`, 00 is near a side view): the
  side profile matches 04 band by band (0.93-1.03), but the front was 8-24 % wider than 01 below the shoulders (legs
  splayed) and the midline yawed (+3.9 cm at the head, -4.4 cm at the rump).
- **Clean-up** (`scripts/clean_bear.py` -> `work/clean_v1.*`): shear the midline straight, legs drawn 2 cm in at the
  floor (smoothstep to 0 at 55 % of the height; 4.5 cm overshot to 0.86-0.90), 15 body holes filled (paw-level, chest,
  tail root, under the nose). Front width per band against 01 from the floor up: 1.00, 0.94, 1.05, 1.09, 1.03, 0.97,
  0.92, 0.86, 0.85, 0.79 (the top of the hump is narrower than 01's frosted outline; accepted). 0.531 x 1.0 x 0.698 m.
- **Reduction** (`scripts/reduce_bear.py` -> `work/reduced_v1.*`): body decimated to 8,199 tris, nose and ears to 60 %;
  9,525 tris in all, 4,784 vertices (REDUCTION_LEDGER.md row added 2026-12-11, status awaiting install).
- **Rig and clips route: the quadruped playbook's own rig with procedural clips, not the MM9 WOLF donor.** The bear
  is plantigrade with a heavy four-beat amble and a bounding gallop; the wolf's clips are a canine digitigrade trot and
  gallop, and its digitigrade hind chain does not fit a bear's flat-footed hind leg. `anim_library` has no quadruped
  clips (ANIMATION_CATALOGUES.md). No clips bought.
- **Rig** (`scripts/rig_bear.py`, 20 bones: Spine1-3 with the root at the hips, Neck1, Head, Tail1, Scapula_L/R,
  UpperArm/ForeArm/FrontPaw, Thigh/Shin/HindPaw; forward -Y, up Z, left +X) with **custom weights**
  (`scripts/weights_bear.py`, run by `scripts/weights_round.sh <rig.blend> <tag>`): Blender's heat weights failed
  (Neck1 and Tail1 took the torso, Spine3 owned nothing). Labels by nearest bone segment within anatomical limits
  (side, height bands for the leg bones, the head in front of y -0.31, the neck between -0.42 and -0.16; spine and
  neck favoured x 0.8 in their zone, the upper leg bones disfavoured x 1.1), then Gaussian smoothing only across
  bones up to two links apart, top 4, normalised. v6 (`work/rig_v6.blend`) passes the stress poses
  (`scripts/stress_bear.py`: stride, head turn and down, rear up, lying on the side; `work/inspect/stress6.png`); a
  front leg raised past ~70 deg stretches the armpit, so the swipe stays below that. Hard capsules on the leg bones
  (v4) tore the leg tops and were dropped.
- **Clips** (`scripts/anim_bear.py`, keyed at 48 Hz (the export sets the scene to 48 fps; at 24 the interpolated
  gallop paws dipped 1.1 cm), built on the rat's anim_rat.py and gait2_rat.py: every paw planted by its contact point,
  heel lift and roll-over at push-off, planned footholds, and lifted when a claw tip dips under -2 mm (`plant()`); the
  front shoulder rides on a swinging scapula; the front paw flips back in the swing). Walking: lateral-sequence amble
  (LH 0, LF 0.2, RH 0.5, RF 0.7), duty 0.62, 0.583 s, stride 0.670 m (authored 1.15 m/s). Running: rotary gallop
  (LH 0, RH 0.08, LF 0.40, RF 0.50), duty 0.34, 0.458 s, stride 1.05 m (authored 2.30 m/s). AttackMelee (1.0 s; rise
  onto the hind legs and left front, right paw raised 46 deg (the 68 deg first try tore the shoulder skin), swipe
  forward and inward with a head lunge, impact about 0.45 s), Hit 0.65 s, Death 1.5 s (rears, falls onto its left
  side), Dead (Death's last pose, 1 s), Standing 3 s, Fidget 2 s (sniffing the air). Current: `work/anim_v6.blend`.
- **UVs** (`scripts/uv_bear.py` -> `work/uv_v1.blend`, LOCKED, sha 9f51d5a9; upload `texturing/upload_v1.glb`
  sha 22e801ad): uv_atlas PartUV + seam pass + sparrow, atlas 72.8 %, density spread 1.13, fragments 0.9 %, stretch
  p90 1.18. **Uniform texel density, one 2K set, no head set:** the seam pass keeps merging the head with the neck and
  chest (also with crisp one-hot labels), so head_factor 2 never applies; the face still gets about 235 texels across.
  A separate head set would need head masters and a second paint (decided by the lane, 2026-12-11).
- **Retexture** `bear_retex_v1` (meshy-7, original UVs, PBR, 4K, multiview 01/03/02/04; 10 credits; task
  01a266f9-40b8-71f7-a7e0-27e0f5106260) -> `meshy/bear_retex_v1/`.
- **Compose** (`scripts/bake_ao_bear.py`, `scripts/compose_bear.py`): 4K paint Lanczos to 2K once, gentle grade (AO
  0.45, local 0.3, fine 1.0), gutter_fill last; normal 2K, metal-rough 1K. detail_ratio fine 1.37 (robust 1.34),
  form 1.37. Fur is paint and normal only (no cards).
- **Runtime build** (`scripts/build_runtime.sh <uv blend> <anim blend>`; `scripts/rebuild_review.sh <anim> <rev>`
  adds the gates and viewer shots): LOD0 9,524 / LOD1 4,762 (`lod1_loop.sh`: build_actor_lods rounds that protect
  the faces escaping their charts, 0 escapes in round 3) / ladder r25_12 LOD2 2,378, LOD3 1,189; shadow LODs shrunk,
  shadow feet; winding 0, bone stretch 0, reduction_uv_audit 0 escaping on every LOD.
- **Gates r2** (`review/gates/summary_r2.txt`): gait window both clips fit Spd 259-517 at scale 300 (x0.87 at Spd 300,
  x0.73 at 250 just outside); floor lowest Walking -6.2 mm, Running -6.1 mm, AttackMelee -0.9 mm, Death -1.8 mm, the
  rest above -1.3 mm (tolerance 8.3 mm = 2.5 world units at 300); motion ratio 0.86 of MM9's non-biped attack median;
  texture_quality as UVs; detached 0; run_gates FAIL only on LOD3 lod_ratio 0.125 > 0.1 (the ladder's accepted floor;
  other lanes keep it too). check_viewer exit 0 (8 clips). Sheet `review/sheet_clips_r2.png`, shots `review/shots/`.
- **Binding** block `# >>> L11 bear` appended to `rise_of_baa/bindings_draft.yml` (scale 300, strides 0.670/1.05,
  monster_ids empty until the Summoner session adds the row). Cook sidecar `export/rob_bear.cook.yml`.

## Handoff 2026-12-11

**INSTALLED** on the orchestrator's "install rob_bear" (accepted: LOD3 ratio, the mild armpit stretch at the
wind-up, the single-density head). `scripts/install.sh`: winding 0 on the export, `tools/install_model.py --engine`
-> `assets_source/engine/models/rob_bear.glb` sha256 a62b607908620774035d21ad6a73157ee89c146ab70abbfd9b889c04affb0fe6,
winding 0 on source and runtime copy, all-worlds actor-model validation 1381 descriptors, 0 refused
(`work/install.txt`). Cook sidecar (`scripts/install_sidecar.sh`: the copy-and-cook steps of
`rob_normal_sidecars_install.sh`, whose generator stops on rob_ancient_vampire's existing normal keys) ->
`assets_source/engine/models/rob_bear.cook.yml`, desktop cook OK, runtime copy bc8a94c3, winding 0. The validation
after the sidecar could not start: another session's `engine/layers/advanced_classes/class_abilities.yml`
('thunder_bolt') does not load with the built binary (not this model; `work/validate_actor_models_2.log`, `_3.log`).
REDUCTION_LEDGER row: installed. Lease released. Credits spent: 15 (Smart Topology 5, retexture 10).

For the Summoner session: binding block `# >>> L11 bear` in `rise_of_baa/bindings_draft.yml`, scale 300, height 170,
radius 100, strides 0.670 / 1.05; the monster row's Spd 259-517 keeps both gaits in the window (about 300-350 best).
Open: monster_ids, and a mild dark stretch under the right armpit at the attack wind-up (front view; accepted).

## Audit fix lane F2 (2026-12-12): corpse on the floor

REVIEW row 4 (legs rigid in the air, stretched groin). `scripts/corpse_fix.sh` (run by `scripts/build_runtime.sh` after
fix_winding, which now writes `work/rob_bear_wound.glb`) writes the keys of `scripts/corpse_fix_keys.json`
(`rise_of_baa/scripts/corpse_fix.py solve` on the pre-fix export with `scripts/corpse_fix_spec.json`): Dead lowers the
right hind leg (thigh 35 deg, shin 54 deg), the right foreleg and the left hind leg (thigh 19 deg) onto the floor;
Death eases into it and stays above the floor (death_lift). Larger thigh turns (64 deg) made the groin stretch worse.
Export 8cf07d1d (pre-fix a62b6079 in `work/corpse_fix/rob_bear_pre_corpse.glb`), idempotent. corpse_check PASS
(legs 0.6 cm, was 23 / 68 cm; the flank lying 13 cm up over the folded left foreleg accepted in corpse_check.py).
scripts/gates.sh: same FAIL rows as before (2: LOD3 ratio), Dead/Death floor contact 5.6 -> 13.4 % of vertices.
Proof: `rise_of_baa/audit_20261212/bear/fix_F2/` (sheet, gate summaries, corpse_check). Not installed.

## Heel slit and armpit paint f3b (2026-12-12, audit lane F3; built on F2's 8cf07d1d; INSTALLED 2026-12-12 by rise_of_baa/scripts/f3_install.sh, work/install/)

`scripts/f3_rebuild_bear.sh <rev>` runs these steps from the locked `work/uv_v1.blend` and `work/anim_v6.blend`:
- `bear_fix_f3.py` writes `work/uv_f3.blend`. The right hind heel's 28-vertex open slit (the audit's see-through
  hole and spike) is flattened onto its plane so the lips meet, then capped by a fan with mean weights and one fur
  UV patch.
- `bear_paint_f3.py` lifts the armpit crease's dark paint toward the fur tone, from
  `work/f3/bear_basecolor_pre.png` into `textures/bear_basecolor.png`, then re-fills the gutters.
- `build_runtime.sh` runs, with F2's corpse fix, followed by `gates.sh` and the graft seam gate
  (`review/gates/graft_seam.txt`).

The wrist steps in `bear_fix_f3.py` (radial smoothing, ForeArm/FrontPaw weight blend) are off: they dented the
forearm and raised the wrist stretch without removing the Standing rim.

Results:
- R_heel: 29 bare edges -> 0.
- Winding 0; bone stretching 0; UV escapes 0 on LOD0-3.
- run_gates: the same 2 FAIL rows as F2 (LOD3 ratio).
- Export sha256 65fa84c1.

Remaining after F3b were the front wrist rim, the Walking foreleg blotch (the lift does not remove it) and the left heel paint blot.
The pre-F3 export is `work/f3/rob_bear_pre_f3.glb` (8cf07d1d). Proof: `rise_of_baa/audit_20261212/bear/fix_F3/`.

## Audit F3c · wrists and fur installed on 2026-12-13

The 12 December F3b export is preserved as `work/f3c/rob_bear_before_f3c.glb`.
Run `bash scripts/f3c_bear.sh` under the project lease with its token in `token`.
This uses F3b's capped `work/uv_f3.blend`, fur and `work/anim_v6.blend` and
applies F2's Death and Dead keyframes. The final script checks these against F3b.

- Before reduction `scripts/bear_wrist_f3c.py` traces the downward wrist lips and follows each outer
  surface up the forearm for a smooth taper. The 184 affected positions exclude the soles and hind legs.
  It lifts the dark fur in the front-leg folds, projects a clean strip of fur over the left heel spot
  and corrects one downward vertex normal across three UV splits. After reduction, `scripts/f3c_heel.py`
  preserves that normal at LOD1. A crease remains at the shoulder.
- All eight clips, bind transforms, weights, LOD0 indices and UVs are unchanged. Both heel caps remain
  closed through all colour and shadow levels. `work/f3c/check.log` records the checks.
- Walk and run strides remain 0.670 m and 1.05 m. The MM9 non-biped attack motion ratio is 0.851.
  Both former wrist stretch failures pass. Maximum stretch by zone is L_wrist 1.767, R_wrist 1.789, L_heel 1.581, R_heel 1.734.
- Triangle counts 9,553, 4,775, 2,385, 1,194. The ladder chose `r25_12`. No escaping UVs or inverted closed parts.
  The generic rig checks still report 2 inherited triangle-ratio flags. See
  `review/gates/summary_f3c.txt` and `review/gates/run/gates.md`.
- `bash scripts/f3c_review.sh` rebuilds the 64-switch comparison and `review/f3c/` sheets.
  F3b is on top and F3c below. Both cooks, stale texture checks, engine validation, eight installed
  viewer switches and the composite viewer passed. Receipts in
  `rob_skeleton_claude/work/install_batch.OJADIhNU` relative to `level_generation/creatures/`.
- Source `3c570620118a1e8aca89784e43c4f2d2b873295d724472108d7f973111eebbc2`.
- Desktop `8009c7abda27691f73d2fdaf5b8fbf140de17789a241f5a8c68141011c90a616`.
