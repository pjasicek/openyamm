# Rise of Baa Corrupted, Withered and Fallen Djinn (766-768)

The engine uses the B1 repaint described under [T2R](#t2r). The original L8 build is below for comparison.

## Original T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[lanes/L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md). Status: **candidate** (batch 3, worker W1),
not installed.

## Base

- `assets_source/worlds/mm6/models/mm6_djn.glb` (MM6 djinn), sha256
  `4b4d91f14fa4b78106e83bc7419a227087cceea797468e2dc8295fabc62eac84`; cooked `assets_dev/worlds/mm6/models/mm6_djn.glb`
  sha256 `3dde7a135632185fbf02240bf651f01040570f7bc646b57bb323cf707f58ae04` (differs by design). Read only.
- Base regions 0 = the skin, 1 = the armband gems; the grey swirl tail, gold bands, waistband, topknot and beard are
  unmasked. No attachments.

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same bald, muscular djinn on a swirl tail. Maestro's Corrupted Djinn is female with a huge beaded ponytail and a red
halter; the Withered Djinn wears a cap and an open vest over a flame tail; the Fallen Djinn sits cross-legged on a
carpet in a turban, an open vest and patterned trousers. Pose, ponytail, cap, turban and carpet are not reachable by
ramps (look); colours tiered.

## Colours (Maestro stand frame a, view 0, mean × 1.3; darkest half for dark parts)

| Skin | Row | Skin (ch 0) | Tail (ch 2) | Vest / top (ch 3, contrast 0.6) |
|---|---|---|---|---|
| rob_djinn_a | Corrupted 766 (xm1067) | #617e9c (#7593b0 / #6481a0) | white cloud #d4e2ec (#ebffff / #92b2cc) | red #c82c44 (halter #ff3c5e) |
| rob_djinn_b | Withered 767 (xm1068) | #1a4886 (#215fa7 / #1d4f8f) | cyan #2898d6 (#3bdaff / #2aa1e7) | brown-red #4a2219 (#43211a / #381b16) |
| rob_djinn_c | Fallen 768 (xm1069) | #567078 (#60767c / #49555e) | trousers brown #3a2c1e (darkest #24160d) | lilac #8a86d0 (#918eda / #8b88d7) |

First round A skin #6a87a6, B skin #2058a0, B tail #30b4e6 read too light in the viewer; taken down once.

## Build (`scripts/build.sh`)

`xeen_tiers.py` (`spec_djinn.json`: skin) → tail (`body_djinn_tail.json`: low saturation below the waistband) → vest
split out of the skin (`body_djinn_vest.json`, `include_channels: [0]`, boxes; this fits the ramps) →
`scripts/vest_channel.py` redraws channel 3 smoothly from the bind-pose position (shoulders to y 1.25, arms out at
|x| 0.34, a V opening down the front, `--half-open 0.03 --v-slope 0.3`): the boxes alone left saw edges on the long
torso triangles → `export/rob_djinn.glb`. `scripts/round.sh` runs the build and every gate.

## Gates (2026-12-10)

- LOD0 8,443 triangles (unchanged); regions cover 91 % of the front silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 9 clips, 1,620 channels, skin and 8 primitives identical.
- Viewer `check_viewer.mjs` exit 0 (3 tiers, 27 switches). Shots `review/shots/`, sheets
  `review/shots_sheet_{a,b,c}.png`, `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_djinn_claude/export/rob_djinn.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_djinn.glb` sha256 `0b87d4842a93870b260b93c879e6dcb172ad052d5bea64e1146a0b38c7a73135` (= export); cooked `assets_dev/engine/models/rob_djinn.glb` sha256 `b06e998d2ede473f1198cb59115841a8bafb8de6efa0c79b58de4bbec13eb880`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 djinn` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- Not reachable by ramps: A's female figure, beaded ponytail and diadem; B's cap and yellow eyes; C's turban,
  moustache, cross-legged pose and carpet. The tail stays MM6's swirl (A's clouds and B's flames are its colour only;
  C's trousers are the tail in trouser colour).
- The vest is the same open V on every tier; A's halter is closed at the centre in Maestro. The gold armbands stay.

## T2R goatee split (lane B1, 2026-12-12)

Orchestrator ruling (b): tier A (Maestro xm1067) is female and beardless; B (xm1068) and C (xm1069) keep the base's
goatee. The goatee, sculpted into the head surface, is now its own shell (hidden on A later through the head set's
alpha), and a chin cap closes the head under it. Geometry only; no UV layout, AO, Meshy or install.

- Script `scripts/t2r_goatee_split.py` with the cap builder `scripts/t2r_goatee_cap2.py` (base `base/mm6_djn.glb`,
  untouched) → `work/source_mm6_djn.glb` (v2, sha256
  `87a807ebe3a1e275fb99793bd80f03368815dc7f83902ed6713682b54e97025d`); `scripts/t2r_goatee_build.sh` runs it, stages it
  with `rise_of_baa/scripts/t2r_b1_texpass.sh djinn` (copy to `work/before_texpass/mm6_djn.glb`, dump
  `work/lod0_before.npz`; texpass.json kept, toolkit scripts identical to rob_prophet's) and runs the gates.
- Cut: head-piece faces below the lower lip (centre y < 1.797) whose tier A base colour texel is beard-dark
  (luminance < 60), connected to the goatee tip, outline cleaned; faces with all three corners on the cut line stay
  with the head. Goatee y 1.715-1.798, front z up to 0.179. The moustache stays with the head: it is paint on the
  skin around the mouth, not a sculpted shape, so each tier's head paint decides it (A none, B none, C painted).
- Goatee: LOD0 129 tris, LOD1 23, in their original face slots; its cut-line corners are duplicates lifted 0.3 mm
  along the surface normal (own positions, so its own piece: dump piece 10).
- Cap (v2, after the orchestrator's review of the v1 sheet: v1 reused the goatee's 129 triangles and read as a flat
  plate with a crease under the lip): an even disc mesh, the goatee disc flattened (Tutte) and filled with a
  hexagonal lattice (Delaunay), LOD0 337 tris / 157 inner vertices, LOD1 45 tris / 19 inner vertices, on the head's
  own 25 / 9 cut-line vertices (welded, no T-junctions). Shape: a biharmonic fill of the original surface around the
  cut, sampled at the lattice points and faired on the new mesh (`--fidelity 0.1`), the rim fixed; soft targets then
  keep every vertex >= 1.5 mm and every face sample >= 0.2 mm behind the goatee. Where the rounder chin would touch
  the goatee (thin beard under the lower lip) the goatee is inflated outward instead, at most 1.0 mm, on 53 LOD0 and
  8 LOD1 goatee vertices (blended over two rings, cut-line corners never moved). Normals recomputed on the cap and the
  cut line. Weights: each cap vertex blends the goatee's weights at the same disc point, then 40 Laplacian passes
  with the rim fixed (`--weight-smooth 40`), so the cap stretches like the goatee instead of carrying its seams.
- Triangles: LOD0 8,443 → 8,780 (v1 8,572); LOD1 4,220 → 4,265 (+45, v1 4,243) (and their shadow copies, rebuilt
  from the colour meshes); LOD2/3 and their shadows untouched (lod_repair rebuilds them from LOD0).
- `scripts/head_split.json`: the split renumbered the dump's pieces 10-14 to 11-15 (`scripts/t2r_piece_map.py`); parts
  now earrings 9, 15, eyes 11, 14, mouth 12, 13 and the goatee 10. `t2r_head_islands.py djinn`: one filled island,
  34 tris at y 1.75 (the cap's lower centre, B_Head < 0.5 like the goatee tip; head set 3,399 of 8,780 tris).

Gates (`review/chin_t2r/`, `gates.txt`; v1's kept as `gates_v1.txt`):

- Clips and skin identical (`scripts/t2r_clips_only.py`: 9 clips, 1,620 channels; LOD2/3 meshes identical);
  `clips_unchanged.py` says DIFFERENT only for "mesh geometry or weights differ" (by design). `check_winding.py`: 0
  inverted. Topology: goatee and cap one disc each (1 boundary loop, Euler 1, no non-manifold edges).
- Folds (`cap_folds.json`, each cap face's normal against its edge neighbours, cap and head): min dot 0.53 (LOD0),
  0.34 (LOD1), none below 0.3. Shading normals (`corner_normals.json`): no cap corner below 0.5 on LOD0, one LOD1 cap
  face at 0.38; the head faces below 0.5 are the base's own (inner lower lip, y 1.805: 319 on LOD0 and 844 on LOD1
  in the base and after, `scripts/t2r_normal_diff.py`), one LOD1 under-jaw face at the cut line made worse (0.21).
  The dark shards under the jaw on the v1 sheet were that v1 cap's own sharp crease and coarse fill at the cut line
  seen from below with the goatee hidden, not folded faces.
- Cap inside goatee, bind pose (`cap_inside.json`, 21 samples per face): 0 outside; worst -0.22 mm (LOD0),
  -0.20 mm (LOD1; -0.196 on a face touching the cut line, where the gap closes to the 0.3 mm lift); median -4.6 /
  -7.8 mm. Z-buffer, 8 views (`zbuf_lod0.png`, `zbuf_lod1.png`): no cap pixel inside the goatee outline; the 306
  (LOD0) and 187 (LOD1) visible cap px, at 0.46 mm per px, are a 1-2 px hairline on the cut line itself.
- Deformation, every clip (`deform.json`, 269 frames per LOD; the 18 shrunken Dead/Death frames skipped): seam
  (goatee rim to head) changes <= 0.002 mm; cut-line edge stretch 0.86-1.20 (LOD0), 0.87-1.15 (LOD1); cap edge
  stretch 0.78-1.27 (LOD0), 0.79-1.24 (LOD1) (target <= 1.4; v1 2.35), the goatee's own 1.25 / 1.20; cap stays inside
  in every frame (worst -1.33 mm LOD0, -4.16 mm LOD1).
- Sheet `chin_A_vs_BC.png` (headless Blender, `scripts/t2r_chin_render.sh`; v1's kept as `chin_A_vs_BC_v1.png`): A
  without the goatee in clay and base texture, B/C with it (clay with the cap in red, and B, C base textures), front,
  three-quarter, profile, close-up and game distance. The base's B and C variant textures carry the same blue skin as
  A (the tiers differ by ramps), so rows 4-5 match row 2 apart from the goatee. In row 2 the beard-dark paint around
  the mouth and under the lower lip is the base texture; A's head paint replaces it.
- Accepted by the orchestrator (chin v2, 2026-12-12; the single red pixel at the cut line accepted). Ruling (b): the
  goatee (piece 10) goes transparent on A only (alphaMode MASK on A's head material, alpha 0 on its texels); A's head
  paint from M1's bare-chin masters (sha256 prefixes 72715ac5 5505f646 9ffe6946 0231e4ae) must remove the painted
  moustache: check after the paint.
- Stopped 2026-12-12 by the release scope-down (`rise_of_baa/handoff_20261212/B1.md`) during the body UV layout
  (no `work/uv_rob1.npz`). Next: `bash rise_of_baa/scripts/t2r_b1_prep_queue.sh djinn` (new lease), then uploads with
  `t2r_prep_uploads.py djinn <t> --swap-lr` (the masters' 03_left/04_right are mirrored) and six jobs (60 credits).
## T2R

- Resumed after the handoff with the accepted cap above. The original T export is archived in
  `work/before_t2r/rob_djinn_t.glb`. Body atlas 65.3% on 2K, 73 islands, p90 stretch 1.21, spread 1.16.
  The head uses 3,399 triangles and 76.7% of the 1K atlas, 16 islands, p90 stretch 1.23 and spread 1.15.
  Both layouts have zero fragments and zero degenerate UV faces. The uploads use `--swap-lr`.
- Meshy returned all 6 requested 4K paints on the locked layouts (60 credits). The registered masters and
  request hashes are in `references_hd/` and `requests/uploads_*.json`. Task IDs by job follow.
  - `retexture_body_a_v1` — `01a26c0a-66c1-7388-acde-8fa398a5f6ed`
  - `retexture_body_b_v1` — `01a26c0a-aa1d-7054-be45-48433b48d555`
  - `retexture_body_c_v1` — `01a26c0a-c4b3-76e0-b7cc-182ac4c998a2`
  - `retexture_head_a_v1` — `01a26c30-469e-7414-855b-7e8194f767d7`
  - `retexture_head_b_v1` — `01a26c30-6080-74ad-b090-9aa6a82b0a41`
  - `retexture_head_c_v1` — `01a26c30-7cb7-7527-bfbd-cdb04ab74327`

- Replay `rise_of_baa/scripts/t2r_b1_paint.sh djinn <tier>` for A/B/C, then `l6_head_paint.sh djinn <tier>`.
  Run `scripts/finish_t2r.py prepare` after head grading. It carries the goatee shape through the repair in the
  fourth channel of A's otherwise empty head mask.
- The first preview showed a dark crescent under A's mouth. The hidden shell still shaded the chin in the AO
  bake and the separate neck paints did not agree near the seam. After the body build, `scripts/neck.py` grades
  A's cap with the adjacent skin's measured shift, clears occlusion from the hidden shell and blends all three
  necks from their corresponding body maps. Rerun `l6_finalize_head.py djinn a b c` and `finish_t2r.py prepare`.
  Rebuild via `t2r_b1_build.sh djinn "a b c" a b c a b c` and run `scripts/finish_t2r.py <model> names`.
  The latter puts LOD suffixes last on the head materials (mesh Body.002, materials Genie).
- `review/t2r/goatee_raw.png` shows the raw heads with the goatee excluded on A. The orchestrator approved v2
  (`review/t2r/touch_v2_{a,b,c}.png`). v3 trims A's short red collar projection onto its right shoulder with local
  skin samples on both sides of the seam. Run `scripts/collar.py <in.glb> <out.glb>` on v2 before far repair.
  The accepted near build used v1's geometry with the v2 head maps swapped in followed by this v3 correction.
  `work/rob_djinn_v3_preview.glb` is the input to the far build (SHA256
  `c28a00f46c2239136c4dea9e03365a6b42c58bbd7676d1c0e15e344f9b4290eb`).
- `rise_of_baa/scripts/l6_lod.sh djinn` selected r25_12 (run `rob_djinn_20261212_230313`, LOD2 outline 5.7%,
  colour 16.0 and LOD3 outline 9.8%, colour 14.4). After an interruption, `fix_variant_maps.py --all` resumed
  from that same approved reduction. Then `scripts/finish_t2r.py <model>` restores the head mask to A's
  base-colour alpha and empties the temporary region channel. B and C remain opaque. LOD1 uses each tier's own
  near textures. Each far level has distinct body and head paints for each tier, verified by image hashes in
  `review/gates/final/variant_images.txt`.
- LOD0–3 triangles 8,780 / 4,265 / 2,195 / 1,098. Final atlas coverage 61.8% body (2K), 76.7% head (1K).
  Initial LOD1 had 279 body and 89 head triangles crossing atlas boundaries. In addition, four face triangles
  projected onto the clear goatee area and one goatee triangle onto opaque skin. Before the chart fit, use
  `scripts/chin_uv.py <input> <output>` to project those five back onto the correct surfaces. Then run
  `rise_of_baa/lanes/b2/b2_lod1.py djinn <input> <output>`. The final chart audit found zero escapes at
  all levels. LOD1 colour p95 went from 50.6 to 44.0, share above 40 from 6.37% to 5.61%.
- `scripts/chin_uv.py <final>` now passes 91 mask samples per triangle across the near heads, including all
  129 and 23 transparent triangles on A. `scripts/lod_chins.py <final>` produced `review/t2r/lod_chins.png`.
  The chin is bare on A across all levels. At LOD1 the red jewel on C's turban has a second partial impression
  beside it in a magnified view.
- Winding, texture, reduction UV, LOD, review and viewer checks passed. T's nine clips, 1,620 channels, joints and
  inverse binds are unchanged. The T triangle comparison differs at the accepted chin split. Both near levels
  match the approved split source in every weighted vertex, triangle and edge. The final fit changed only LOD1
  UVs and vertex duplication. Every oriented triangle's non-UV attributes, materials and images match
  (`review/gates/final/fit_equal.txt`).
- Shared motion checks reported 116 failures vs 138 on T. Six arm stretch p99 measurements crossed the threshold
  in Attack and Cast (colour and shadow LOD0 1.975 → 2.110 at 0.667 s, shadow LOD2 1.824 → 2.001).
  UV seam duplication changes the near sampling on identical weighted edges. The remaining worse measurement
  is left-arm overlap with the torso in Death at 0.25 s on shadow LOD2, 21.358 → 22.725 mm.
  The orchestrator approved v3 with the chin remap and the listed exceptions on 2026-12-12.
- Installed 2026-12-13 with `tools/install_model.py --engine` and the existing cook sidecar. Source SHA256
  `4002c5bb18a6f4f0edec28f9c570fb878e041490b8bc9ff49b5c545f067d9de2`, desktop
  `7734c21cc2346f6c726f194f2914e8e6f1b70f9960006f8977ae56f594089423`. Logs in
  `rob_storm_elemental_claude/work/install_batch.tUnGMtf2/` relative to `level_generation/creatures/`.
- Desktop and Android checks covered all 156 texture keys in the batch. Verification found no issues
  with any current or retired batch key. The installer removed 60 unreferenced files across both profiles.
  The installed viewer switched 27 times with no failures. The 59-family composite passed. The active
  actor check refused no models.
