# rob_skeleton: Rise of Baa Blight Skeleton, Bone Knight and Grave Knight (799-801), R route (lane B3)

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[lanes/L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md).

**Installed 2026-12-13.** See the final section for the R repaint. The original L8 notes describe the earlier T model.

## Base

- `assets_source/worlds/mm7/models/mm7_m398.glb` (MM7 skeleton warrior), sha256
  `5b5cf3f8255240c50d112f0d3af7f931126c0d24605e2ee8ee79c0b2c1cce041`; cooked `assets_dev/worlds/mm7/models/mm7_m398.glb`
  sha256 `c8e3ef7eb82c9869ce6cffd0e8d04475af332b03cad2b13428b392d07e3d0452` (differs by design). Read only.
- Base region 0 = the trousers; bones, steel, gold trim and lining unmasked. Attachments in the base binding:
  `mm7_m398_sword.glb`, `mm7_m398_arrows.glb`, `mm7_m398_arrows_flank.glb`.

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same skeleton warrior. Maestro's Blight Skeleton is bareheaded in a torn shirt and rags; the Bone Knight wears a
breastplate, a spiked helmet and one greave; the Grave Knight full plate with a horned helmet. The base's cap,
breastplate, gauntlets and boots stay on every tier (D-10: skeletons tier the whole body).

## Colours (Maestro stand frame a, view 0, mean × 1.3; darkest half for the dark parts)

| Skin | Row | Bones (ch 1) | Breastplate (ch 2) | Helmet, gauntlets, boots (ch 3) | Trousers (ch 0) |
|---|---|---|---|---|---|
| rob_skeleton_a | Blight Skeleton 799 (xm1199) | #b4a698 (#b7a799) | shirt #64747a (#828d8d), contrast 0.8 | dull bone #8e8174, contrast 0.7 (none drawn) | #4a1a16 (#4c3b35 / darkest #250c0c) |
| rob_skeleton_b | Bone Knight 800 (xm1200) | #bcab9e (#b9a89b) | #5a4643 (#776661 / #4a312c) | #654e49 (helmet #735f5a, arm #887570, greave #4a3935) | #5a4b46 (#6e5d58 / #4a3d39) |
| rob_skeleton_c | Grave Knight 801 (xm1201) | #5a3d34 (#87675a / #5e3c33) | #3c2925 (#5f4d49 / #3e2925) | #45302b (#7b6b67 / greave darkest #4d312c) | #2e1c19 (#584945 / #201614) |

Contrast 0.85-0.9 except where noted. First round (A shirt #7a8a90, C plate #4a322e) read too light and too red in
the viewer against Maestro; taken down once.

## Build (`scripts/build.sh`)

`xeen_tiers.py` (`spec_skeleton.json`) → bones (`body_skeleton_bone.json`: warm tan, light, moderate saturation; the
gold trim is more saturated and stays out) → breastplate (`body_skeleton_torso.json`: the rest inside the torso box)
→ helmet, gauntlets and boots (`body_skeleton_limbs.json`: the rest on the head, arms and lower legs; the hips stay
out) → `export/rob_skeleton.glb`. `scripts/round.sh` runs the build and every gate.

## Gates (2026-12-10)

- LOD0 8,187 triangles (unchanged); regions cover 97 % of the front silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 11 clips, 636 channels, skin and 8 primitives identical.
- Viewer `check_viewer.mjs` exit 0 (3 tiers, 33 switches). Shots `review/shots/` (Death at 0.7 s: the clip is
  0.75 s), sheets `review/shots_sheet_{a,b,c}.png`, `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_skeleton_claude/export/rob_skeleton.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_skeleton.glb` sha256 `cf3a4f7ae441ff26faa691806ed5887fa2f5a32ef3dde20190cc32b699a7ac36` (= export); cooked `assets_dev/engine/models/rob_skeleton.glb` sha256 `1af15ac5f4b057b165b47e046f0e889270f027435bc7fc4a21d2ab006231b55e`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 skeleton` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Earlier T review notes

- Shapes ramps cannot change: A's breastplate is a plate in shirt colour, and A keeps a cap, gauntlets and boots
  (dull bone); B's and C's helmets are MM7's round spiked cap; C has no thigh or arm plates.
- Holes in the base's trouser mask show its blood spots in red on every tier.
- Weapons: the base's sword and arrows; Maestro's Grave Knight has a spiked mace (binding choice).

## T2R prep (2026-12-12, lane B3)

- T export backed up in `work/before_t2r/` (`SHA256SUMS`: rob_skeleton `cf3a4f7a`); base `mm7_m398.glb` in `base/`
  (`5b5cf3f8`); glb_diff base vs T: materials and variants only. Before sheet: `review/before_t2r/before_sheet.png`.
- Base layout: 58.9 % atlas, density spread 2.37. Body `work/uv_rob1.npz` (texpass.json, 2048, head 1.5x):
  70.2 % / 2.9 % fragments / stretch p90 1.26 / spread 1.37 (head factor included); AO `textures/tp_ao_2k.png`.
- Head set (one per tier): split by `rise_of_baa/scripts/l6_head_split.py` with `scripts/head_split.json` (skull,
  helmet, rivets, teeth: 2290 tris, no shared edges; neck/ribcage piece 10 stays body; `review/head_split_selection.png`).
  Layout `work/uv_head1.npz` (texpass_head.json, 1024): 74.1 % / 0.6 % / 1.14 / spread 1.23, 59 charts; head AO
  `textures/tp_head_ao_1k.png`.
- Requests (masters equal to `creature_3d_progress.json`): `requests/retexture_body_{a,b,c}.json` on
  `texturing/uv_rob1_body_upload.glb` (`1f6679f4`); `requests/retexture_head_{a,b,c}.json` on
  `texturing/uv_head1_body_upload.glb` (`5c85cd40`). Bodies submitted within the lane's 130-credit cap; the three
  heads were left unsubmitted after review of the skulls in the body maps.
- Grade notes: B plate greyer steel with red rust; C skull a little darker.

## Installed repaint (2026-12-13, lane B3)

Three 4K body paints (30 credits) include the skulls, helmets and teeth at 1.5× density. The close-ups in
`review/t2r/after_{a,b,c}_head_quarter.png` retain the tooth gaps and helmet rivets, so the three additional
head requests were left unsubmitted. Each tier uses its own paint. Bone Knight's steel is less saturated with the
rust retained, and Grave Knight's bone value is scaled by 0.85. Run `b3_build.sh skeleton "a b c" a b c` with
`B3_REGIONS="scripts/b3_regions_a.json scripts/b3_regions_b.json scripts/b3_regions_c.json"`, then
`b3_candidate.sh skeleton`. The body comparison sheets isolate the paint. The installed viewer adds the MM7
hand attachment, while the draft binding also keeps both MM7 arrow attachments. The helmet and boots remain on
all three tiers.

Accepted source `assets_source/engine/models/rob_skeleton.glb` matches the project export.
SHA-256 `cebbbc2d8ed783c4e03b2a36dbea693e15f98a6afd167e9ed5172b59deae1191`.

- The LOD0 positions, weights, joints, triangles and clips match the original in `work/before_t2r/`.
  The UV changes split vertices, so the mesh byte comparison differs. See `review/gates/final/`.
- Far LOD repair selected `r25_12`. No escaping faces at LOD0, LOD2 or LOD3.
  The final LOD1 UV fit clears every chart escape. Compare the original and revised LOD1 in `work/t2r_lod1/`. The fitter in `rise_of_baa/lanes/b2/b2_lod1.py` runs after far repair. It preserves the ordered triangles, positions, normals, joints, weights and all texture images.
- Winding, desktop and Android cooks, stale texture checks, engine validation (1382 descriptors on 420 models, 0 refused)
  and 33 installed viewer switches passed. Receipts in
  `rob_skeleton_claude/work/install_batch.OJADIhNU` relative to `level_generation/creatures/`.
- Review images in `review/tiers_vs_maestro.png` and `review/t2r/`. Composite viewer
  `rise_of_baa/viewer/index.html#skeleton`.
