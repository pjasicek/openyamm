# Rise of Baa Monk, Penitent and Flagellant of Baa (781–783)

The engine uses the B1 retexture described under [T2R](#t2r). The original L8 build is retained below for comparison.

## Original T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md). Status: **installed** in the engine 2026-12-10 (user approved the T pilot: "Approve, install T families").
Composite viewer `rise_of_baa/viewer/index.html#monk`.

## Base

- `assets_source/worlds/mm6/models/mm6_mnk1.glb` (MM6 monk), sha256
  `7748eed0ed459c43963da4d909325a3bc8eb9c48a8c9acf4b5ce4459d8595cc1`; cooked sha256
  `ef79cc36676cbe099cfa3d3ac14faee3a4ff1c6f32d63d0b02ff3ff496531ca9` (differs by design). Read only.
- Base region 0 = the robe; rope belt and hands unmasked.

## Silhouette check

Same hooded, full-length robe (`review/silhouette_vs_maestro.png`). MM6's hood is a black void; Maestro's Monk and
Flagellant show a face. Tiered.

## Colours (Maestro stand frame a, view 0, mean × 1.3 with hue filters)

| Skin | Row | Robe (ch 0) | Rope (ch 1) | Hem (ch 2, gradient) | Hood top (ch 3, gradient) |
|---|---|---|---|---|---|
| rob_monk_a | Monk 781 | #38291f (#35261e), contrast 0.9 | #5b4739 | robe | robe |
| rob_monk_b | Penitent 782 | #0b0a7a (#020176) | #e0d820 | robe | robe |
| rob_monk_c | Flagellant 783 | #70140f (#70120e) | #e0d820 | #6e680a (#767701) | #a87a10 (#b57f08) |

The Flagellant's hem and hood are soft gradients: `rise_of_baa/scripts/gradient_channel.py` rasterises each LOD's
triangles in UV space with the mesh height interpolated per texel and scales the channel by a smoothstep (hem full at
y 0.55, none at 0.80; hood full at 1.58, none at 1.47). add_region's centroid boxes alone left a saw edge on the long
robe triangles.

## Build (`scripts/build.sh`)

`xeen_tiers.py` (`spec_monk.json`) → cord (`body_monk_cord.json`) → hem (`body_monk_hem.json`) → gradient → hood
(`body_monk_hood.json`) → gradient → `export/rob_monk.glb`.

## Gates (2026-12-10)

- LOD0 7,047 triangles (unchanged); regions cover 95 % of the front silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 11 clips, 3,894 channels, skin and 8 primitives identical.
- Viewer `check_viewer.mjs` exit 0 (3 tiers, 33 switches). Shots `review/shots/`, sheets
  `review/shots_sheet_{a,b,c}.png`, `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_monk_claude/export/rob_monk.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_monk.glb` sha256 `bc08596ceed8a839a7796a16b2c3b7c8e6eccb66e3511e6657b168e79285fe01` (= export); cooked `assets_dev/engine/models/rob_monk.glb` sha256 `cdf5c23275dd68b06a275115f1d9f8265e470f88fa89423d321c87ffe28de807`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 monk` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1,378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- Faces in the hood (A, C), the Penitent's yellow shoulder trim and white emblem: not reachable by ramps.
  The faces: geometry added by the T2R face graft below (paint still to come).

## T2R face graft (lane B1, 2026-12-12)

Orchestrator ruling: Maestro's A (`xm1106`) and C (`xm1108`) show a bearded face recessed in the hood; the base hood
is an empty void. A face mesh is added inside the hood (geometry only, no paid work). Script
`scripts/face_graft.py` (accepted call in its docstring); review files in `review/face_graft/`.

- **Donor:** the MM6 Sorcerer, `assets_source/worlds/mm6/models/mm6_sor1.glb` (read only), sha256
  `20d59f4ea0a20e91547840020ec13ad98e392abb6217f85e05b1f01e5fe556fc`, LOD0 head 2,271 triangles (skin shell 1,595,
  hair 398, two eyeballs 139 each). Chosen from 12 installed MM6 heads (`review/face_graft/donors_np.png`): a male face
  with a short dark beard and moustache (painted, no beard geometry), like Maestro's A, on the same `B_` skeleton.
  Taken: the skin shell (no hair, no neck) and the front caps of the eyes.
- **Placement:** carried by the bind matrices of `B_Head` (donor and monk heads differ by about 1 degree and 3 mm),
  scale 0.90 about the head bone, lifted 25 mm and moved 10 mm forward along the head axes. Then trimmed to the hood
  cavity in the bind pose: 4 mm from the hood and the plate, 15 mm from the robe, cowl and hands, on the cavity side
  of the hood, above y 1.452 (the donor's neck and under-jaw met the robe collar when the head bows in Attack and
  Cast). The hood's walls hide the cut cheek edges; the small holes of the donor skin (inner eye corners, nostrils)
  are closed; QEM decimation (`scripts/decimate.py`, outline kept) to 850 triangles, less the one back-to-back
  pair it left (a flat fin; see "Fin fix"): 848. Face box x -0.057..0.048,
  y 1.461..1.649, z 0.021..0.107 (nose tip): about 4 cm behind the side rims of the opening (z 0.14-0.15 at y 1.50)
  and 10 cm behind the brim tip (z 0.207 at y 1.58), so the brim shades brow and eyes. Sections:
  `review/face_graft/sections_before.png`, `sections_after.png`.
- **Plate:** the flat face plate (the old void) is kept unchanged behind the face as the dark backdrop (it fills the
  gaps between the cheeks and the hood walls and below the chin).
- **Weights:** face 100 % `B_Head`. The hood is not: 151 of its 356 vertices carry some `B_Spine2` (the lower hood;
  24 % of its weight), the plate 0.2-1.0 `B_Head`, so clearance was gated in every frame.
- **LOD1 face** (`scripts/face_lod1.py`, after `face_graft.py --write`): the LOD0 face decimated by Monk_LOD1's own
  ratio to LOD0 (3,804 / 7,047 = 0.54) to 457 triangles, 261 vertices, all of them LOD0 face vertices (same place,
  100 % `B_Head`; `work/face_graft_lod1.npz`), appended to the Monk_LOD1 primitive (refused when that primitive is
  no longer the base's). Monk_LOD1 3,804 -> 4,261. Its hood and plate are labelled from the nearest LOD0 triangle
  (`scripts/face_lod1_labels.py`, `work/face_piece_labels_lod1.npy`: hood 284, plate 59 triangles).
- **Source:** `work/source_mm6_mnk1.glb` (sha256 `e5173cda36493a3a83a85f2b99be91c0d9c3ee2be2cc271fcd62f821523c8bf3`,
  rebuilt from the base by `scripts/face_rebuild_source.sh`)
  = the base with 455 vertices and 848 triangles appended to the Monk LOD0 primitive and 261 vertices and 457
  triangles to the Monk_LOD1 primitive (same material; face UVs are placeholders, the head layout redoes them), and
  the same faces appended to their shadow copies (`scripts/face_shadow.py`): `l6_head_split.py` reorders each shadow
  LOD by its colour LOD's head flags index for index, and refused the first source ("shadow and colour face counts
  differ"). Monk_Shadow stays Monk byte for byte; Monk_LOD1_Shadow stays Monk_LOD1 but for positions, the LOD1 face
  tucked 2 mm inside LOD0 by lod_repair's `tuck_shadow` rule (as the base LOD1 shadow is).
  `scripts/face_source_check.py`: base part of all four primitives byte-identical, the shadow relations above, every
  other mesh, the skin, the 11 clips, materials and images identical
  (`review/face_graft/source_check.txt`); `clips_unchanged.py`: clips identical, reports DIFFERENT only for the Monk
  geometry (`clips_unchanged.txt`). Staged as `work/before_texpass/mm6_mnk1.glb` by
  `rise_of_baa/scripts/t2r_b1_texpass.sh monk`; `work/lod0_before.npz` re-dumped (7,895 triangles); the pre-graft
  dump is kept as `work/face_base_lod0.npz`.
- **Triangles:** LOD0 7,047 -> 7,895 (+848), inside the batch page's 6-9k for clothed humanoids (15k ceiling). Head
  set 1,254 (hood 342, face 848, plate 64). Monk_LOD1 3,804 -> 4,261 (+457); Monk_Shadow and Monk_LOD1_Shadow the
  same. LOD2/LOD3 and their shadows are unchanged: lod_repair_claude rebuilds LOD2/3 from LOD0 later.
- **Gates** (`scripts/face_gate.py`, `face_gate_all.sh`; `review/face_graft/gate_clips.json`): bind pose plus every key of all 11 clips (713 frames, the
  clips are keyed at 30 fps), face and LOD0 skinned with all 8 influences. Min face-to-hood 4.15 mm, hood-to-face
  10.84 mm, face-to-rest-of-body 4.15 mm (the hood is the nearest part in every frame), face-to-plate 11.24 mm;
  0 edge-triangle crossings with any body part and 0 face vertices beyond a hood wall in every frame. The values do
  not change between frames: the hood round the opening moves rigidly with the head. Before the chin cut the donor's
  neck crossed the robe collar in Attack (t 0.73-1.10) and Cast (t 0.33-0.73).
  LOD1 (`face_gate_all.sh lod1`; `review/face_graft/gate_clips_lod1.json`, `.log`): the 457-triangle face against
  Monk_LOD1 in the same 713 frames gives the same numbers (hood 4.15 mm, hood-to-face 10.84 mm, rest 4.15 mm, plate
  11.24 mm, 0 crossings, 0 outside): LOD1 kept LOD0's vertices round the opening (15 of the 17 hood vertices and all
  16 plate vertices within 30 mm of the face sit on LOD0 vertices; the other two are 1.6 mm off;
  `scripts/face_lod1_hood_match.py`).
- **Winding:** `check_winding.py` on the source: 0 inverted (`review/face_graft/winding.txt`); the face's normals
  point out of the hood (area-weighted, +z).
- **Fin fix:** the first graft (sha256 `04d6f8e4...`, then `fd7c5b1a...` with LOD1) kept one back-to-back triangle
  pair from the decimation (two triangles on one vertex set, opposite winding, hanging on one edge, lying flat in
  the surface); the body layout's upload dropped one of them (7,896 of 7,897). `decimate.py` now removes such pairs;
  `scripts/face_fin_fix.sh` rebuilt both faces, and moved the layout made from the finned source into
  `work/before/pre_fin_fix/` (`review/face_graft/fin_fix.log`). Checks: `face_dup_tris.py` (0 pairs in both faces),
  `face_weld_dups.py` (0 in the dump). The M1 head renders made from the finned source are pixel-identical to
  renders of the fixed one (`face_render_diff.py`), so `references_hd/head_renders/` stays.
- **Head split:** `scripts/head_split.json` parts are now [7, 8, 9, 10, 13] in the grafted dump's numbering: hood 7,
  face skin 8, plate 9 (was 8 before the graft), eye caps 10 and 13 (`scripts/face_split_parts.py` maps them;
  `l6_head_split.py monk --report`: 1,254 head triangles, no edge shared with the body;
  `review/face_graft/head_split_plot.png`).
- **Region mask plan (head set, made after the paint):** the head material keeps its own ramps list. R = hood cloth
  (the body's robe ramps), G = **face** (skin, beard, eyes: A and C fitted to their own head paints; B a near-black
  shadow ramp, about #050404-#141210, so the Penitent's hood reads as the void), B unused on the head, A = hood top
  (the Flagellant's gold gradient, as body channel 3). The plate stays out of every channel (painted black).
- **Renders for M1** (A and C head masters): `references_hd/head_renders/`, 1254 x 1254 RGBA, transparent, grey clay
  (hood and plate mid grey, face light), orthographic, bind pose, head-set geometry only (hood, plate, face):
  `00_three_quarter`, `01_front`, `02_back`, `03_left` (faces image left), `04_right` (faces image right) at one
  scale; `interior_front/three_quarter/profile` close on the opening (camera 8 degrees below); `cutaway_*` the same
  cameras without the hood (the cheeks the hood hides). Cameras in `views.json`; sheet
  `review/face_graft/head_renders_sheet.png`. The donor's own textured head views are in
  `rise_of_baa/work_l1/head_bases/mm6_sor1_codex/` (identity reference only; other scale).
- **Before/after:** `review/face_graft/before_after_hood.png` (Standing t=0, LOD0, base tier-A colour without ramps,
  face unpainted): game distance front and three-quarter, head front, three-quarter and profile.
- **Layouts (masters-free prep, `rise_of_baa/scripts/t2r_b1_prep_queue.sh monk`, log `work/t2r_prep_queue.log`):**
  body 2K `work/uv_rob1.npz` (PartUV + sparrow, 77 charts; upload `texturing/uv_rob1_body_upload.glb`, all 7,895
  triangles): atlas 79.8 %, 81 islands, fragments 0.1 %, stretch p90 1.18, density p10/p50/p90 1530/1624/1711,
  spread 1.12, 0 zero-area (`work/uv_rob1_layout_check.txt`, `review/uv_t2r/texq_uv_rob1.txt`): meets the
  texture-quality targets (atlas >= ~70 %, fragments <= 3 %, stretch p90 <= 1.3). Body AO `textures/tp_ao_2k.png`.
  Head 1K: split `work/before_texpass/mm6_mnk1_headsplit.glb` (1,254 head triangles: hood, face, plate, eye caps),
  `work/uv_head1.npz` (PartUV + sparrow, 35 charts; upload `texturing/uv_head1_body_upload.glb`, 1,254 triangles):
  atlas 71.9 %, 35 islands, fragments 0.4 %, stretch p90 1.24, density p10/p50/p90 898/947/993, spread 1.11, 0
  zero-area (`work/uv_head1_layout_check.txt`, `work/uv_head1_report.json`). The layout made from the finned source
  is in `work/before/pre_fin_fix/`.

## T2R

The original T export is archived in `work/before_t2r/rob_monk_t.glb`. The staged source includes the accepted
hood graft above. It has 7,895 triangles at LOD0 and 4,261 at LOD1. Body and head AO use the locked layouts above.
The final colour masks below supersede the earlier mask plan.

- Meshy returned all 5 requested 4K paints on the locked layouts (50 credits). The registered masters and
  request hashes are in `references_hd/` and `requests/uploads_*.json`. Task IDs by job follow.
  - `retexture_body_a_v1` — `01a26bc3-7087-77a6-80d2-a959803588bf`
  - `retexture_body_b_v1` — `01a26bc3-886b-7259-8a2a-631164a278bf`
  - `retexture_body_c_v1` — `01a26bc3-a0e8-7503-bb20-1a96bceacb4f`
  - `retexture_head_a_v1` — `01a26bc5-3b1f-7462-84bd-982976ddb6e4`
  - `retexture_head_c_v1` — `01a26bc5-51f5-70aa-b923-42a6b3258dd9`
- Replay `rise_of_baa/scripts/t2r_b1_paint.sh monk <tier>` for A/B/C, `l6_head_paint.sh monk <tier>` for A/C.
  The rear face plate is darkened on both painted heads. `scripts/penitent_hood.py` projects B's own blue and gold
  hood to the head layout on matching triangles. A's face takes a near-black luminance ramp and its cloth retains
  the A normal map on the same head layout. Run `l6_head_regions.py monk b` and `l6_finalize_head.py monk b`.
- After grading, run `scripts/robe_touch.py` once to match the intersecting sleeves to the neighbouring cloth.
  The four interior cowl triangles that picked up a yellow splash on C use dark red behind the gold trim.
  `review/t2r/touch_v2_{a,b,c}.png` shows the changes. Crossed arms obscure the Penitent's chest emblem at rest.
- The orchestrator approved v2 on 2026-12-12. Build via `t2r_b1_candidate.sh monk v2 "a b c" a b c a b c`.
  The v2 paint superseded v1 before the LOD rebuild in `work/t2r_candidate_v1.log`.
- Final r25_12 LOD0–3 triangles 7,895 / 4,261 / 1,972 / 986. Body atlas after splitting the head is 70.3%.
  The head stays at 71.9%. No escaping LOD0 faces. LOD1 projects 154 body and 66 head faces beyond the charts.
  Winding, texture, reduction UV, LOD, review and viewer checks passed. The T skin, 11 clips and 3,894 channels
  are unchanged. Weighted vertices, faces and edges match the accepted graft at both near levels
  (`review/gates/final/weighted_edges.txt`).
- Shared gates reported 1,920 failures against 1,922 on T. The 11 worse readings are the same right arm to torso
  overlap on every LOD2 shadow clip (25.85 → 28.83 mm). No colour measurement worsened beyond the comparison
  thresholds and no passing gate regressed (`directional_deltas.txt`).
- The orchestrator approved the exceptions above and the final LOD1 UV adjustment on 2026-12-12.
  After far-level repair, run `rise_of_baa/lanes/b2/b2_lod1.py monk <in.glb> <out.glb>`.
  It removed all LOD1 chart escapes (154 body, 66 head before fitting). All four levels now show zero escapes.
  LOD1 body colour error relative to LOD0 improved from 11.6 to 11.0 at p95 and from 0.83% to 0.51% over 40.
  `review/gates/final/before_fit/` holds the prior measurements. The shared motion gates are from that build.
  After fitting, `fit_equal.txt` confirms byte-identical attributes at all indexed triangle corners except UVs,
  unchanged animations, skin, materials and images. Winding, texture quality and the UV audit were run again.
- Installed with `tools/install_model.py --engine` and the existing cook sidecar. Source SHA256
  `3f0fe2f61a4e3c7c04c40851fbc88535560e63fa7975792203444cf7173016cf`, desktop
  `d0b0985aa547f8ed0ee273e79d155b4814aa4027309d434e276d675f0f344c5b`. Logs in
  `rob_titan_claude/work/install_batch.tj56Ht9x/` relative to `level_generation/creatures/`.
- Android cook and desktop verification passed for this batch. Of 36 retired keys, 72 files were removed
  across both profiles after the unreferenced check. No active or retired batch keys in `verify-final.log`.
  Installed viewer switched 33 times with no failures. Composite passed. All-world actor check had 0 refusals.
