# rob_spider, N route (lane L3, Rise of Baa)

**Installed on 2026-12-13.** See the F4 waist review at the end.

## Earlier texture polish, 11 December

- Candidates (built by `polish/scripts/final_round.sh s5`, log `polish/round_s5.log`):
  - `n/export/rob_spider.glb` sha256 `12b797f68a4e47d57d1eb087d2e33e7f828848625c017dbbd3a41adb4d703333`
  - `n/export/rob_spider_widow.glb` sha256 `902b89efec577898383b60c5d54b769ff13734eab7f33ffe87edf4ce9bcb88cb`
  - installed (r5) for comparison: `rob_spider.glb` `25846757…`, `rob_spider_widow.glb` `200be1dd…`.
- Every mesh is byte-equal to the installed GLBs at every LOD and shadow, and clips v16 / w5 are unchanged; only the
  texture images differ (ramp colours are unchanged too; only their luminance ranges were refitted). Gates: winding
  0, bones 0 stretching, texture_quality as installed, reduction UV audit as installed, run_gates 4 FAIL per model
  (the LOD2/3 lod_ratio of the installed ladder, recorded in the row), check_viewer ok.
- Sheets: `review/polish_before_after.png` (per tier: installed r5 and polish at st_q, abd_r, head_q, Maestro below)
  and `review/polish_close.png`.
- **Installed 2026-12-11 (rob_POLISH2, log `polish/install.log`):** s5 is the engine copy.
  - `assets_source/engine/models/rob_spider.glb` sha256 `12b797f6…` (= export), cooked
    `assets_dev/engine/models/rob_spider.glb` `9775bf256e7e947cb008eb25267a0fa1d70ba2c721efe67b97ca5c770ba16d84`.
  - `assets_source/engine/models/rob_spider_widow.glb` sha256 `902b89ef…` (= export), cooked
    `assets_dev/engine/models/rob_spider_widow.glb` `37e82142f09d10a2041e7343cd5f957559172d13b1253b55bd886ed458d55089`.
  - Winding 0 on both sources and cooked copies; all-worlds actor validation 1378 descriptors on 416 models, 0
    refused; check_viewer ok; row `spider` published; check_composite 55/55 tiles ready, no console errors.
  - The live viewer and the composite tile now show the installed files.


Dread Spider, Wolf Spider and Black Widow (RoB monsters 733-735, Maestro sets `xm1203`, `xm1202`, `xm1204`) as one N
model with three colour tiers: a long-legged hunting spider built from L1's masters
(`../references_hd/`), not MM6's squat spider (user, 2026-12-10: "N, in another lane"). Everything of this route
lives in `n/`; the project root holds L8's older files.

## Rows and skins

| skin | look (Maestro) | row |
| --- | --- | --- |
| `spider_a` | xm1202: cream femurs and cephalothorax, violet-and-cream abdomen (the masters) | 734 Wolf Spider (CSpider B) |
| `spider_b` | xm1203: plain black, dull red mark under the rear of the abdomen | 733 Dread Spider (CSpider A) |
| `spider_c` | xm1204: black legs and cephalothorax, shaggy grey-black hair on the abdomen | 735 Black Widow (CSpider C) |

MONSTERS.txt and MonList put the masters' look on 734; TIERS.md has the names the other way round.

## Route and why

- **Mesh:** Meshy Smart Topology from `00_three_quarter` (`spider_st_v1`, meshy-t2, 5 credits; `scripts/prep_uploads.py`
  zeroes the RGB under transparency). It came back as 52 clean rigid pieces (per leg: coxa bead, femur, knee ball,
  tibia, tarsus), legs splayed, none crossing or fused. Meshy's layout was asymmetric (a ninth leg pointing straight
  forward on the right, the right back-diagonal leg missing): `scripts/fix_legs.py` deletes the extra leg and mirrors
  the left back-diagonal leg. `scripts/reduce_spider.py`: per-piece decimation by class (body, tube, foot, bead;
  fangs untouched), 15,793 -> 6,352 triangles.
- **Rig:** `scripts/rig_spider.py`, one bone per rigid piece with the installed MM6 spider's names (Thorax root,
  Abdomen, Fang_L/R, Femur/Tibia/Tarsus for L1-L4 and R1-R4), chains found automatically from floor contact, rigid
  weights, the body blended Thorax -> Abdomen over 3 cm at the pedicel. 28 bones.
- **Clips:** `scripts/anim_spider.py`. Standing, Fidget, Attack, Hit and Death come from the installed MM6 spider
  (`mm6_spi1.glb`, whose clips the December rework fitted to LoMM SPIDER/SPIDER2): world rotation deltas from its rest
  onto ours, the thorax offset carried over, planted feet re-solved by IK. Attack is played 1.15x wider
  (ATTACK_AMP) to reach the MM9 attack median. Walk2, Run2 and Sprint are an alternating tetrapod (L1 R2 L3 R4 /
  R1 L2 R3 L4) on IK footholds, 60 fps. Their cadence is set so adjacent legs never cross (`scripts/leg_contacts.py`):
  STRIDE=0.7, STRIDE_SPRINT=0.6, SPREAD=0.04 (the defaults; `work/anim_v8`); the first strides (v4: 0.62 / 0.86 / 1.10 m)
  put the tibias of legs 2 and 3 through each other in 60-90 % of the gait frames.
- **Paint:** `scripts/uv_spider.py` (uv_atlas PartUV + sparrow, 74.6 %), Meshy retexture `spider_retex_v1`
  (meshy-7, 4K, original UVs, multiview front / left / back / right, 10 credits), then `scripts/compose_spider.py`:
  4K -> 2K once, grade, colour classes graded toward Maestro's xm1202 (cream to his golden tan, violet and black to
  his medians; the masters' baked gloss streaks on the legs compressed), normal 1K low-passed, ORM from our AO bake.
- **Tiers:** one shared texture set, region mask (R legs, G cephalothorax + palps + fangs, B abdomen, A the B-tier
  mark) and ramps (`textures/spider_ramps.json`). A is the base unchanged (`scripts/tier_finish.py` strips A's region
  extras: the engine needs one to four ramps). B is ramps only. C has its own base colour,
  `textures/spider_c_basecolor.png`: A's paint with the abdomen replaced by procedural combed hair (anisotropic noise
  along the abdomen, front to rear), coloured by C's ramps. Reason: CLAUDE_CREATURE_TEXTURES.md allows a separate base
  colour for a tier "only when it differs in pattern", and a hair pattern is not a ramp of A's violet-and-cream
  checker.
- **Material classes:** legs and cephalothorax chitin (claw, glossy), abdomen skin, fangs tooth.

## Build

`scripts/round.sh <tag>`: compose final -> `scripts/build_runtime.sh` (gutter fill, textured export with the v8 clips,
prepare, LODs, shadow LOD fix, region variants, ORM, tier finish, winding) -> viewer GLBs per tier -> check_viewer ->
viewer shots. Gates: `scripts/gates.sh` (summary in `review/gates/summary.txt`).

The corpse: the MM6 spider's curled death pose left our much longer femurs and knees under the back, propping the body
17 cm up. `corpse_fold` in `anim_spider.py` folds every femur (65°) and tibia (30°) toward the belly over the second
half of Death and in Dead, so the corpse lies on its back with the legs curled over it (thorax 0.08 m).

## Installed (2026-12-11)

The coordinator approved r5 (big abdomens, B's mark, the corpse on its back; the Run2/Sprint brush near the hip
accepted) with one change: tier C's hair darker, near-black with silver tips. C's abdomen ramp is now (10,10,13) to
(162,160,172), gamma 2.9; `scripts/hair_value.py` compares the side view's abdomen luminance with Maestro's xm1204:
p50 38 against 37, p75 63 / 59, p90 117 / 102, p97 165 / 159 (the crops are not identical, legs included).

`scripts/install.sh` (log `work/install.txt`): `tools/install_model.py --engine` for both models, winding 0 on the
exports, sources and runtime copies, then the all-worlds actor-model validation.
- `assets_source/engine/models/rob_spider.glb` sha256 25846757... (= export), runtime 37b3fccf...
- `assets_source/engine/models/rob_spider_widow.glb` sha256 200be1dd... (= export), runtime 621affc5...
- The all-worlds actor-model validation is pending: `build/game/openyamm` (linked 16:08 by another session) aborts
  0.2 s after start (`std::system_error: Invalid argument`) before it loads anything. Rerun
  `rise_of_baa/scripts/validate_actor_models.sh` on a working build. No binding uses the two models yet.
- Binding draft: block "L3 spider" in `rise_of_baa/bindings_draft.yml` (Wolf Spider on rob_spider, Dread Spider and
  Black Widow on rob_spider_widow). Composite row `spider` (`work/row.json`, published with `publish_row.py`).

## r5 (2026-12-11): the widow variant, after the coordinator's review of r4

- **Two models.** `export/rob_spider.glb` carries tier A (the masters' small abdomen). `export/rob_spider_widow.glb`
  (ORCHESTRATOR §4.3 V route: the same rig and pieces) carries B and C with Maestro's large abdomen: the rigid
  abdomen piece scaled 1.3 wide, 1.8 long, 1.75 tall, pitched 20° up and raised 3.5 cm about its pedicel
  (`scripts/abd_variant.py`, spec `ABD=1.3,1.8,1.75,20,0.035`), 0.37 m long against 0.21, top 0.60 m (knee height).
  Its clips are animated on the variant (`ABD` env in `anim_spider.py`), so floor fits and leg clearance see it.
- **Legs clear of the abdomen** (`scripts/abd_fit.py`: leg samples against the abdomen's convex hull, every clip):
  rear legs turned out at rest (`YAW`, A 3:5,4:20 / widow 3:8,4:24 degrees), rear legs swing on an outward arc
  (`SWING_OUT` 0.12 m) and low (`LIFT4` 0.5), so no leg enters either abdomen in any clip (r4: 2-6 cm in Run2, Sprint,
  Death).
- **Death roll damped** (`DEATH_DAMP` 0.8): the leg bones follow the thorax's roll instead of the MM6 spider's flail
  (our legs are three times longer); the corpse fold turns the rear femurs forward and fans the legs (`DEAD_SPREAD`
  30°, `FOLD` 55°, `FOLD_T` 70°). Leg tips cross in 3 of 25 Death frames (r4: 13-15), none in Dead.
- **B's mark** covers the underside and the lower flanks of the rear abdomen, so it shows from the side and below.
  The mark channel now mixes over a full abdomen channel (the shader mixes channels in order; r5's first build let
  A's cream through at a soft edge).
- **C's hair**: coarser strands and clumps, a sheen term, ramp from near-black roots to silver-grey tips (gamma 1.3).
  C's mark channel uses C's abdomen ramp. Ramp ranges are now measured on covered texels only (`flat_ramp`): the
  padded gutters held A's cream, which stretched C's range so the hair sat in the bottom tenth of its ramp.
  `scripts/patch_c_ramps.py` re-writes B and C's ramps in a built widow GLB (ramps are material extras), and
  `scripts/refresh_c.sh` re-ramps, re-bakes the viewer and re-shoots B and C without a Blender rebuild.
- **Candidate r5:** `export/rob_spider.glb` (sha256 25846757...) and `export/rob_spider_widow.glb` (28f8f128...);
  sheets `review/r5_tiers_{st_q,st_l,st_f,st_b,far_q}.png` (A, B, C side by side), `r5_below.png`,
  `r5_close_{abd,head,fang}.png`, `r5_clips_a.png`, `r5_clips_w.png`. Clips v16 (A) and w5 (widow).
- **LODs**: `scripts/lods_ladder.sh` (as rob_devil_claude) rebuilds LOD2 and LOD3 with their own unwrap: 0 escapes;
  LOD1 holds 45 faces off their charts (colour error 8.8), as the other lanes hold LOD1.
- Gates: `scripts/gates.sh rob_spider` and `scripts/gates.sh rob_spider_widow` (`review/gates/<model>/summary.txt`).

## Candidate (2026-12-11, viewer r4, not installed)

`export/rob_spider.glb` (sha256 8cc6b66e...), viewer `review/viewer/` (tiers A, B, C), sheets
`review/r4_tiers_st_*.png`, `r4_close_*.png`, `r4_under.png`, `r4_clips1.png`, `r4_clips2.png`, `r3_knees.png`.

- LOD0 6,352 triangles (LODs 3,176 / 1,142 / 354); 28 bones.
- Atlas 74.6 %, stretch p90 1.27, 73 islands, no fragments; texel density p50 2,099.
- Attack motion ratio 0.974 against the MM9 non-biped median; 0 % bad deformation in every region (rigid pieces).
- Floor: living clips 2 mm over the floor (Attack touches -1 mm); the corpse grounded.
- Legs (`leg_contacts.py`): no crossing in Standing, Fidget, Attack, Hit, Walk2, Run2, Sprint (closest 2.5 cm, Run2).
  Death: tarsi of opposite sides pass through each other for about 10 of 25 frames during the roll (open).
- Winding 0 inverted, bone lengths 0 stretching, check_viewer clean (27 switches, no console errors).
- Reduction UV audit: LOD0 clean; LOD1-3 45 / 81 / 56 faces off their charts (colour error up to 9 / 20 / 27).
- run_gates: 0 FAIL, 26 PASS (static), the biped checks UNVERIFIED (no humanoid bones).
- Credits: 15 (Smart Topology 5, retexture 10).

## Audit F4 · widow waist installed on 2026-12-13

Dread Spider and Black Widow use the refitted abdomen. Wolf Spider stays on s5. No paid jobs.
The original s5 widow is `work/rob_spider_widow_before_f4.glb` and its gates are in
`review/gates/rob_spider_widow_pre_f4/`. The initial w6 cap fit shortened the stalk but left
a visible strip and a small gap. See `review/shots_f4preview/`.

Run `bash scripts/f4_widow.sh` under the project lease with its token in `n/token`.
The script checks w5 clip reproduction before rebuilding w6. The abdomen scales around the
front cap. Before reduction, `scripts/tuck_waist.py` lowers the upper collar by up to 31 mm
and folds the exposed rim inside the body. The additional tuck preserves the w6 floor at
24 samples per second across all nine clips. Compared to s5, only the Dead and Death root
height changes by up to 28 mm plus submicrometre translation roundoff. Both skins keep the
five s5 texture images and all UVs and weights. See `work/f4_widow_verify.log`.

- LOD triangle counts 6,352, 3,176, 2,220, 1,257. The ladder chose `r35_20`. LOD1 retains 45 escaping faces.
  LOD0, LOD2 and LOD3 have none. The static ratio checks flag 4 reduced meshes.
- Attack ratio 1.038. Leg contacts match s5. The rear leg brushes in Run2 and Sprint
  and tips meet during the Death roll. Winding passed.
- `review/shots_f4/spider_b/` and `review/shots_f4/spider_c/` compare s5 above and F4 below.
  `scripts/f4_viewer.sh installed` rebuilds both widow skins and checks the untouched Wolf Spider.
  All 27 installed viewer switches passed.
- Both cooks, stale texture checks, engine validation and the composite viewer passed.
  Receipts in `rob_skeleton_claude/work/install_batch.OJADIhNU` relative to `level_generation/creatures/`.
- Source `2f7369e29d7ded9f0923b436d0019d7d758d4a69b786f05654604c91c924db8d`.
- Desktop `bcaf0ed12d80f57d055cb5c8d2334275a8be16d051682f65c06604858e2fcd5f`.
