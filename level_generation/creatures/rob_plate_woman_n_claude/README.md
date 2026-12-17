# rob_plate_woman_n_claude: plate-armoured woman, kind N (Rise of Baa, rows 718, 719, 723)

## F1, F3 and F4 after the release

Repaired all three sword wrists, the hairlines and the collar under C’s helmet. Run scripts/finish_audit.sh
from work/audit/pre, retaining the F5 paint. B uses the wrist patch. A and C have a 4.5 degree shoulder
adjustment that clears the skirt. The shared checks are under work/audit/clear_a, shared_b and clear_c. See
rise_of_baa/audit_20261212/plate_woman_n/fix_F3final{a,b,c} for the three close-up sets.

Source b5d5a0f0, c1fb7ec5, 239fe968. Runtime 5631d41f, 3d5ee907, 0fb4715a.
Winding and desktop and Android textures checked. Active actor validation refused no models.
The viewer passed all 27 switches. The composite viewer passed. Logs under
`rob_wraith_claude/work/install_batch.RtEoKGnU/` in the creatures directory.

Earlier build notes refer to their individual revisions.

Lane L10 (`rise_of_baa/lanes/L10.md`). Maestro `xm1055` (tier A, Veteran of Baa), `xm1056` (tier B, Zealot of Baa),
`xm1057` (tier C, Executioner of Baa) -> `export/rob_plate_woman.glb` (A), `rob_plate_woman_b.glb`,
`rob_plate_woman_c.glb`, each with its held attachment `<name>_sword.glb` (joint `Sword`). It replaces L7's installed
R version (L7's `rob_plate_woman_claude`, superseded). Status: v8 INSTALLED 2026-12-11 (orchestrator: "install
rob_plate_woman"): `assets_source/engine/models/rob_plate_woman.glb`, `_b`, `_c` and `_sword`, `_b_sword`, `_c_sword`,
cooked; binding block `# >>> L10 plate_woman` in `rise_of_baa/bindings_draft.yml` (replaces L7's R block); composite
row `plate_woman_n` (L7's row `plate_woman` marked superseded). Receipts in `work/install/` (`install_pw.sh`; the
cook sidecars by `sidecars_pw.sh`: rob_normal_sidecars.py stops at rob_ancient_vampire's hand-merged sidecar). Actor-model
validation 1,378 descriptors on 416 models, 0 refused; check_composite exit 0.

## Route

Donor rig MM9 EBORA (`mm9_ebora_claude/source/ebora/ebora.glb`, Bip01; her right hand is raw `Bip01 L`), as the witch
(`rob_witch_claude`) and the Archpriest: the same slim female body, and EBORA's run is a real run. Stand, walk, run,
fidget, hit and death are EBORA's; the melee swing is the humanoid set's one-handed `1Hand` SwordAttackR2 retargeted
onto Bip01 (`retarget_sword.py`, the hand calibrated as a whole palm frame, `HANDREF`; `make_sword_clips.sh`).
AttackRanged is the same swing.

The tiers differ in geometry (helm, hair, pauldrons, hip armour, sword; `references_hd/TIERS.md`), so they ship as
three GLBs from one master blend (`work/uv_v1.blend`), each tier with its own UV layout, 2K paint, 1K normal and ORM,
and a 1K head set.

| Step | What |
|---|---|
| Masters | L1's five per tier (`references_hd/`, `tier_b/`, `tier_c/`; heads in `head/`, `tier_b/head/`, `tier_c/head/`), passed by three reviewers; `clean_masters.py` |
| Mesh | `pw_smart_v1` (tier A's 00, Smart Topology 15k) -> `components.py`, `assemble_pw.py`; B's and C's parts from `pw_smart_b_v1`, `pw_smart_c_v1` placed on A's body (`assemble_tier.py`) -> `clean_pw.py` |
| Rig | `fit_pw.py` (`fit_pw.json`) -> `rig_pw.py` -> `graft_hands.py graft_pw.json` (MPFB five-finger hands), `hair_label.py` |
| Reduction, UVs | `reduce_pw.py` before the UVs -> `uv_pw.py` (uv_atlas: PartUV, seam pass, sparrow; one layout per tier, head layouts HeadUV_AB and HeadUV_C) |
| Paint | `upload_pw.py` -> Meshy retexture per tier (4K) -> `compose_pw.py` (4K -> 2K once, grade, gutter fill) |
| Body repack | `repack_pw.py plan/textures` (once): the body charts repacked without the empty places the head set left (atlas 58-63 % -> 69-72 %); the textures resampled once to the new layout (`textures/pw_<t>_*_rp*.png`, `scripts/tex_pw_<t>.json`); `apply` runs in every build. Rerun `textures` after any regrade of the source maps |
| ORM grade | `orm_grade_pw.py b 0.85 100`, `orm_grade_pw.py c 0.7 110` (Meshy's near-mirror metal read black and gold in the viewer: value vs Maestro 1.12 and 1.47 before) |
| Head set | `dump_head_pw.py` -> `head_set_pw.py <t>`: A and B hybrid (Meshy's eyes, brows and forehead; the head masters below the nose tip); C the closed helm from its masters |
| Runtime | `build_tiers_pw.sh <blend> <tag>` (per tier `build_tier_pw.sh` with `tiers_pw.env` -> `build_runtime_pw.sh` -> `build_tail_pw.sh`): export, repack, EBORA clips + sword swing (`roles_pw.json`), death legs, Death's neck softened, the swing's trunk twist soft-limited (`spine_twist_limit.py`, 61 -> 44 deg), tassets copying the body under them (B, C: `tasset_follow.py`), A's skirt settle, sword seat, carry (`sword_carry.py --mode carry`), fist (`rise_of_baa/scripts/fist_solve_rob.py` on grip names), the corpse's sword laid on the floor after the fist (`sword_carry.py --mode lay`: the fist's `--place` moves the sword in the hand, so a lay solved before it floated the corpse 5-8 cm in v6), hand rests (`hand_rest_pw.txt`), jitter gate, prepare, LOD1 on the chart borders (one loop at a time: `flock work/lod1_loop.lock`), shadow fix, lod_repair ladder, floor, tiny shadow parts, sword split, winding |
| Review | `review_pw.sh <tag> [tiers]`: viewer (`viewer_pw.py`), shots and value (`shots_pw.sh`), gates (`gates_pw.sh`), grip audit with textured close-ups (`grip_audit_pw.sh`) |

Rebuild: `TOKEN=$(cat scripts/l10_lease_token.txt) bash scripts/build_tiers_pw.sh <abs>/work/uv_v1.blend <tag>`, then
`bash scripts/review_pw.sh <tag>`.

## Checks (v8)

| Check | A | B | C |
|---|---|---|---|
| LOD0 / LOD1 / LOD2 / LOD3 tris | 10,644 / 5,767 / 2,678 / 1,087 | 10,231 / 5,609 / 2,698 / 1,103 | 10,199 / 5,586 / 2,639 / 1,080 |
| Body atlas, stretch p90 (2K) | 68.6 %, 1.16 | 67.0 %, 1.17 | 69.1 %, 1.20 |
| Head atlas, stretch p90 (1K) | 73.7 %, 1.14 | 73.7 %, 1.14 | 75.1 %, 1.21 |
| Value vs Maestro (0.9-1.05) | 0.92 | 1.04 | 0.97 |
| Motion ratio, worst region beyond Standing (v7; clips unchanged in v8) | 1.21; Death spine +11.2 % | 1.22; Fidget hand +8.6 % | 1.18; attack spine +11.1 % (12.1 %) |
| Grip audit (`grip_audit_gate.py`) | PASS | PASS | PASS |
| Arm and hand gate | 0 cm except Hit L 0.6 cm | Standing R 1.5 cm in thigh (1 frame), Running L 0.6 cm | Hit L 1.6 cm in Spine (2 frames); "in Sword" 1.0 cm is its own fist |
| Skirt gate | FAIL Walking 2.9 cm (front flap / side tasset slit) | PASS | PASS |
| Floor | Dead 0.0; Running -3.6, Death -4.1 cm (EBORA) | same | same |
| Reduction UV audit, LOD0 / LOD1 body escaping | 0 / 0 (loop 3, `lod1_uv_fix.py` 3) | 0 / 0 (loop 2, fix 2) | 0 / 0 (loop 2, fix 2) |
| C neck (`neck_tuck_c.py`) | - | - | 124 vertices pulled in, mean 1.9 cm; `sheet_v8_c_neck.png` clean |
| Winding, body and sword | 0 | 0 | 0 |
| run_gates | FAIL rows as other EBORA models (1648) | same (1587) | same (1601) |

Viewer (`check_viewer.mjs` exit 0 per tier, 27 switches, no console errors; `scripts/check_viewer_pw.sh v8`):
`review/viewer/index.html?model=pw_<t>_v8`. Sheets: `review/sheet_v8_<t>.png`, `_close.png`, `review/sheet_v8_death.png`
(`death_shots_pw.sh`), `review/sheet_v8_c_neck.png` (`neck_shots_pw.sh`), grip close-ups `rise_of_baa/grip_audit/fixes/plate_woman_n_<t>_sheet.png`.

## Handoff 2026-12-11 (v8, lane L10 restarted as rob_L10b)

Orchestrator's v7 review: bodies, armour, tiers, swords and clips right; faces fail (A, B pouty, moustache-like
nostril shadow, jagged chin, pale bands beside the cheeks; C's lips lumpy) and C's back of the neck torn. Decision:
head masters painted over renders of v7 (0 credits), made by L1 into `references_hd/head_v8/<a|b|c>/` (base renders
and cameras in `head_v8/<t>/base_views/`). Done for v8 (scripts in the build; nothing installed):

- **C's neck** (`neck_tuck_c.py`, in `build_runtime_pw.sh` after the repack, tier C only): cause found in the
  geometry, not the LOD: C wears A's body, whose neck rises to 0.84 m (Blender frame) for A's head and was cut ragged
  where A's head was split off; C's own head mesh (part 21) has a narrower neck column down to 0.72-0.76, so A's
  ragged neck top stood 1-3 cm outside it at the back and sides (slivers, teeth, a spike). Every body vertex near the
  neck axis is pulled inside C's neck column (4 mm inside its radius per azimuth/height), blended in from 0.73 to
  0.775 m: 124 vertices, mean 1.9 cm, normals recomputed. Checked on a C-only pre-build `v8n`:
  `review/sheet_v8n_c_neck.png` (`neck_shots_pw.sh`), probes `scripts/probe/neck_*.py`.
- **LOD1 off-chart faces**: the seam loop stalled because the escaping faces' corners were already protected; their
  corners carried the neighbouring chart's UV copy at a seam. `lod1_escape_points.py` now protects the face's whole
  bounding sphere when its nearest points are protected already (A 6 -> 3 in the loop), and `lod1_uv_fix.py` (end of
  `build_tail_pw.sh`, on the final body GLB) gives each remaining face the UVs of the LOD0 chart under it. On v7's
  exports: A 5 -> 2, B 6 -> 2 (colour error 18 and 23: faces spanning two charts), C 2 -> 0; the C pre-build has 0.
- **A's skirt** (one try, not kept): `tasset_follow.py --near/--radius/--side-thigh` (local thigh weights on the panel
  edges at the slit, trials `work/tasset/a_n1`, `a_n2`, `a_st0.5`, `a_st0.8`): Walking passed at 0.5 but Running and
  the swing went to 2.3-2.7 cm (0 in v7); every variant regressed other clips, so A keeps v7's weights (Walking 2.9 cm).
- **Head set v8** (`head_set_pw.py` with `V8=1`): the masters project back through L1's cameras (registration checked
  by projecting the base renders themselves: features in place, mean difference 4/255 to the v7 head texture); every
  head texel takes them (the hybrid is off), texels no view sees take the masters' colour carried in texture space,
  and for A and B the hair and jaw sides outside the head set (body material, the pale bands) are painted into
  `textures/pw_<t>_basecolor.png` (v7 kept as `pw_<t>_basecolor_v7.png`). After it: `repack_pw.py textures <t>`.
  Dry run on A's uncleared masters: `scripts/probe/head_v8dry_a.png` (`probe/head_tex_preview.py`).

- **C visor** (after the orchestrator's v8 review: the lower visor plates and cheek plates carried face and mouth
  colour, the lower face read torn): `head_set_pw.py` C SPLIT (V8, tier C). C's head set is two meshes, the
  closed helm with every visor plate (886 triangles) and the inner head with the face (800); the masters paint a
  neat visor and the face where the mesh has its lower plates. The masters' skin pixels now paint only the inner
  head, their gold, steel and dark slit pixels only the helm, each side filled from its own seen texels (wider
  passes, then its median), and the inner head's ORM is skin (rough 0.53, metal 0.08). The nose-bridge gap under
  the V shows the nose tip now. Shots `review/c_visor_fix/c_head_{front,quarter,left}.png`; the pre-split C head
  set kept in `work/probe/pw_head_c_*_v8nosplit.png`; C rebuilt as v8 (`scripts/rebuild_c_v8.sh`).

Built as v8 after the orchestrator's "plate woman head_v8 cleared" (full hashes in
`creature_3d_progress.json` references_hd.head_v8, `scripts/record_head_v8.py`; textures by `scripts/prep_v8.sh`): per tier
`V8=1 python3 scripts/head_set_pw.py <t>` then `python3 scripts/repack_pw.py textures <t>`, then
`TOKEN=$(cat scripts/l10_lease_token.txt) bash scripts/build_tiers_pw.sh <abs>/work/uv_v1.blend v8`,
`bash scripts/review_pw.sh v8`, `bash scripts/death_shots_pw.sh v8`, `bash scripts/neck_shots_pw.sh v8`.

## Audit F5 (2026-12-12), B hair, C groin and thighs

Close-up audit rows 1, 7, 8 (`rise_of_baa/audit_20261212/plate_woman_n/REVIEW.md`); backups `work/before_f5/`.

- C groin (blocker, row 1): `compose_pw.py`'s maroon flap grade recoloured the front panel's mail, which the raw
  paint and the master paint gold; Maestro's maroon cloth flap has no geometry here. The grade is gone
  (`GRADE c ... flap texels 0`).
- C thighs (row 8): the gunmetal thigh grade was cut per face by bind height (the sawtooth); it is now per texel
  (barycentric bind z), 194,680 texels.
- B hair (row 7): new `scripts/hair_tone_pw.py b`, run after `head_set_pw.py b` (V8) and before
  `repack_pw.py textures b`: body hair (part HAIR outside the head set) and the head set's hair (told from skin by
  low-passed Lab chroma; Meshy's parts 2 and 19 mix hair and skin) take the crown's grey chroma; the head set darkens
  x0.85 below the ears; the body hair's broad value near the head set is matched to the head set's (never darker than
  its own toned value), so no colour line crosses the back. The texel-density step at the head-set border remains.
- Rebuild: `build_tier_pw.sh <abs>/work/uv_v1.blend b f5` and `... c f5`, `review_pw.sh f5 b|c`. Gates as v8:
  B body/head atlas 67.0 / 73.7 %, C 69.1 / 75.1 %; run_gates FAIL rows B 1587, C 1601 (as v8); skirt PASS;
  winding 0; reduction UV escaping 0. The grip audit now reports `front_cover` FAIL on B and C: the criterion F1
  added on 2026-12-12 (the grips themselves are unchanged here). Exports `export/rob_plate_woman_b.glb` sha256
  81c26b4d…, `rob_plate_woman_c.glb` 9014485e…; A not rebuilt. Proof: `audit_20261212/plate_woman_n/fix_F5/`.

## Open

- Faces (accepted): A and B a small notch under the nose and the jaw edge in close light (mesh shape); C a dark
  line at the nostrils under the visor.
- A's skirt (accepted): Walking 2.9 cm through the slit between the front flap and the side tasset (every weight variant
  regressed other clips; a closing strip would need new geometry and paint).
- Right hand (the free one): finger edge stretch max 16-28 in Running, Fidget and the swing (p99 about 1), and
  EBORA's own Fidget wrist 85 deg.
- Scale 77.4 for the three (142 / tier B's 1.834 m), strides the witch's (same EBORA clips), sword sockets at the
  blade tips: a game tour should confirm size, strides and facing.

## Meshy credits

| Job | Kind | Task | Credits |
|---|---|---|---|
| `pw_smart_v1` | image-to-3d, Smart Topology 15k (tier A 00) | 01a26503-7c9d-71c7-9343-a6f1d0c0c7ea | 5 |
| `pw_smart_b_v1` | image-to-3d, Smart Topology 15k (tier B 00) | 01a26508-6349-729c-9ef1-be7cda97c540 | 5 |
| `pw_smart_c_v1` | image-to-3d, Smart Topology 15k (tier C 00) | 01a26508-7051-7773-af67-1590de8fc3f0 | 5 |
| `pw_retex_body_a_v1` | retexture, tier A | 01a2653f-7164-712c-a738-11d9d1e93994 | 10 |
| `pw_retex_body_b_v1` | retexture, tier B | 01a2653f-8cc9-70ec-97a4-d5a70a56b637 | 10 |
| `pw_retex_body_c_v1` | retexture, tier C | 01a2653f-a889-73ad-a096-31ef962ff28a | 10 |
| | | total | 45 |

Installed B 81c26b4d and C 9014485e over e980e528 and 21bade9f. A unchanged. Winding 0, desktop and Android checked,
actor validation 1382 descriptors on 420 models with 0 refused. Viewer 27 switches and 59-family composite passed.
The hair maps still differ in texel density at the join. Logs in rob_troll_claude/work/install_batch.8WU8M5j4/.
