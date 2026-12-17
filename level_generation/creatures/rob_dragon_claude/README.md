# rob_dragon: Rise of Baa Venom, Frost, Inferno, Rotting, Void and Ashen Dragon (748-750, 754-756), R route (lane B3)

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md).

**Installed 2026-12-13.** See the final section for the R repaint. The original L8 notes describe the earlier T model.

## Base

- `assets_source/worlds/mm7/models/mm7_m182.glb` (MM7 dragon, about 30 MB), sha256
  `5c77f0d74dfe10eccd5686dfc9a2588930f5c7a783a4fe9aa7270fed6211e22a`; cooked `assets_dev/worlds/mm7/models/mm7_m182.glb`
  sha256 `de79739750a0c5898c10cfbac4b4a58a14ef76ee313a36588023d09b5af6f37b` (differs by design: the cook). Read only.
- Three materials per LOD (body, head, wings), each with its own atlas. All four region channels are used: 0 body
  scales with the wing bones and edges, 1 wing membranes, 2 belly, 3 back and tail spines with the head crest. Horns,
  claws and eyes are unmasked (they keep the source skin's: m182_a red eyes, b green, c yellow). No channel is free,
  so no region was added.

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same winged dragon. Maestro's Ashen Dragon (xm1262) is a longer, slimmer white dragon with long narrow wings, one
white and one black; ours keeps MM7's shape and one membrane colour. MM7's back and tail spines are a tall frill
(Maestro's are small spines); the Venom Dragon's green tail tip is the spines' colour on ours.

## Colours

Maestro stand frame a, view 2 (side): wings = the upper box, body = the lower box, with hue filters
(`scripts/sample_maestro.sh`, `rob_rat_claude/scripts/maestro_colours.py`), × 1.3. Bodies between the darkest half and
the mean (the hydra's round 1 showed the mean reads light in the viewer). Round 2 darkened the Venom Dragon's body,
membranes and chest, deepened the Inferno membranes' violet and lifted the Void membranes.

| Set (× 1.3) | body darkest half / mean | membranes | other |
|---|---|---|---|
| a xm1025 Venom | #575624 / #6e6d32 | #858244 | spines #29cd2d |
| b xm1026 Frost | #185cab / #267ee0 | #61a2da | head frill #883eab, chest #aab6bb |
| c xm1027 Inferno | #b8150f / #e93620 | #b774cc | bones #b83030, belly #8d7f1e, spines #fe9458 |
| d xm1431 Rotting | #adac1d / #e7e539 | #bfc4ce | bones #b7b64b |
| e xm1432 Void | #161411 / #342f2e | #4f4a76 | chest #453f14 |
| f xm1262 Ashen | body #e0dedd (lit) | white wing #efedec, black wing #181818 | back spines black |

| Skin | From | Body + bones (ch 0) | Membranes (ch 1) | Belly (ch 2) | Spines + crest (ch 3) |
|---|---|---|---|---|---|
| rob_dragon_a Venom 748 | m182_a | #565428 olive-khaki | #6a6732 | #2a7a2a green | #29b82c bright green |
| rob_dragon_b Frost 749 | m182_b | #1e66c0 sky blue | #5590c8 | #8fa0b0 grey-blue | #5a4cc0 blue-violet |
| rob_dragon_c Inferno 750 | m182_c | #c8241a red | #9050b0 violet | #8a7a20 olive-yellow | #e08048 orange |
| rob_dragon_d Rotting 754 | m182_c | #c0be28 yellow | #b0b4bc pale grey | #d0cc40 | #c0be28 |
| rob_dragon_e Void 755 | m182_c | #241f1e near-black | #504a80 dark violet | #453f14 olive | #241f1e |
| rob_dragon_f Ashen 756 | m182_b | #c0bebc white-grey | #a8a8aa pale grey | #d0cecc | #1c1c1c black |

The Frost Dragon's violet head frill shares channel 3 with the back and tail spines: a blue-violet between Maestro's
violet frill and his blue spines, so the tail does not turn purple.

## Build (`scripts/build.sh`, through heavyslot)

`xeen_tiers.py` (`spec_dragon.json`) → `export/rob_dragon.glb`; `m182_a/b/c` stay in the copy.
`scripts/rebuild_review.sh` runs the build and every gate (`../rob_hydra_claude/scripts/review.sh`).

## Gates (2026-12-10)

- LOD0 7,056 triangles (3,885 body + 1,807 head + 1,364 wings, the base's); 4 regions; covers 92 % of the front
  silhouette.
- `check_winding.py`: 0 inverted closed parts.
- `clips_unchanged.py`: 9 clips, 972 channels, 1 skin, 16 primitives byte-identical.
- Viewer `review/viewer/` (six GLBs, through heavyslot), `check_viewer.mjs` exit 0 (6 tiers, 54 switches, no console
  errors).
- Shots `review/shots/`, sheets `review/shots_sheet_{a..f}.png`, read; `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_dragon_claude/export/rob_dragon.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_dragon.glb` sha256 `92b0dd633d895d29c8cf67572de1b82b013e01100bfbf68244abf750bb8d2cfc` (= export); cooked `assets_dev/engine/models/rob_dragon.glb` sha256 `ea34a7593f5be03a894c460fec25d11285a290801d82159f097fce3bc5fe61b1`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 dragon` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Earlier T review notes

- Ashen Dragon: Maestro's shape (long, slim, long narrow wings) and his one white, one black wing; ours pale grey
  membranes on both (one membrane channel for both wings).
- Frost Dragon: the violet head frill and the back spines share one channel (blue-violet on both).
- MM7's spines are a tall frill; Maestro's are small spines (Venom: his green tail tip is not separate).
- Eyes, horns and claws are unmasked and keep the source skin's (Venom red eyes from m182_a).
- A few pale streaks near the wing roots and along the wing edges (unmasked base texels) show on the dark tiers (C, E) in the head shots.

## T2R prep (2026-12-12, lane B3)

- T export backed up in `work/before_t2r/` (`SHA256SUMS`: rob_dragon.glb `92b0dd63`); base `mm7_m182.glb` copied to
  `base/` (`5c77f0d7`); glb_diff base vs T: materials and variants only. Before sheet: `review/before_t2r/before_sheet.png`.
- Base layouts (`review/uv_base/texq_base.log`): body 32.4 % atlas, 8.6 % fragments; head 62.4 %, 11.8 %; wings 29.6 %.
- New layouts (PartUV + seam pass + sparrow, 2048, no fallbacks): body `work/uv_body1.npz` 77.1 % / 0.3 % fragments /
  stretch p90 1.20 / spread 1.10; wings `uv_wings1` 67.2 % / 0 % / 1.15 / 1.07; head `uv_head2` (max_stretch 1.5,
  retry 2.0) 73.4 % / 3.7 % / 1.33. Head fragments accepted by the orchestrator: 70 % of them on folds over 90° (cheek
  spikes, jaw frills; `review/uv_head2_fragments.png`); after the paint show head close-ups (teeth, horns, eyes;
  front, profile) at full size.
- AO: `textures/tp_{body,wings,head}_ao_2k.png`. Carried base regions: `work/approved_<set>_*.png`
  (`review/carried_base_regions.png`).
- Tiers: only A (Venom) is painted; B-F are ramps. Wings: the membranes are two-layer geometry (each piece ~49/51 % area
  per facing side), so Ashen's black upper / white underside is a face-side split (`work/wings_layer.npz`; left/right in
  `work/wings_side.npz`). Wing bones: cut from A's painted bones after the paint. Frill, back spines (body pieces 1-40)
  and belly (carried base ch2): by mesh location; the head crest from head geometry at build.
- Requests (whole-dragon uploads per set, other sets scaled into the largest free square): `requests/retexture_{body,
  wings,head}_a.json` on `texturing/whole_{body,wings,head}_upload.glb` (`10274590`, `19179b13`, `0ab42c08`), masters
  `references_hd/` (accepted hashes). 3 jobs, 30 credits. The paint succeeded.
- Grade notes: frill and back spines less saturated.

## Initial T2R build (2026-12-12, lane B3, initial candidate)

- Paid: 3 jobs (body, wings, head of tier A), 30 credits (`LEDGER.md`). Composed per set by `scripts/dragon_compose.py`
  (`scripts/compose_all.sh`): 4K paint to 2K once, gentle grade, normals and metal/rough at 1K.
- Regions and six skins' ramps per set: `rise_of_baa/scripts/b3_regions.py` with `scripts/b3_regions_{body,wings,head}.json`
  (spec_dragon.json mids as the start; frill and spines less saturated than T, A's own at 0.7 saturation):
  - body: spines = body pieces 1-40 (`work/pieces_body.npz`), belly = carried base ch2 on piece 0, scales = ch0 on piece 0;
  - wings: bones = carried base bones plus A's painted finger bones inside the membrane (saturation >= 0.55, value <= 0.5);
    membrane upper / underside by face side (`work/wings_layer.npz`): Ashen black above, white below;
  - head: crest = the spike and frill pieces (0, 2, 4-6, 9, 10, 12-14 of `work/pieces_head.npz`) plus A's bright green on
    the head piece facing up (normal y >= -0.2); throat = that green facing down, belly colours; scales = olive head piece
    texels. Eyes, teeth, mouth and the horns (pieces 3, 7, 8, 11) stay unmasked.
- `scripts/dragon_build.sh`: regions, `scripts/dragon_finalize.py` per set (re-pad, base burn map carried, gutter_fill
  last), apply.py per set (TEXPASS per set config), `scripts/dragon_tiers.py` (54 skin materials, variants
  rob_dragon_a..f; the base's m182_a/b/c skins dropped) -> `export/rob_dragon.glb`. Then `b3_candidate.sh dragon`
  (lod_repair, viewer, shots, gates; log `work/b3_candidate.log`).

## Installed repaint (2026-12-13, lane B3)

Three 4K paints (30 credits) supply Venom's body, wings and head, with six skins on those maps.
Run `scripts/b3_rebuild.sh` to rebuild from the composed paints. The region selectors fit the ramps.
`scripts/dragon_masks.py` then cleans the edge masks before the gutter fill. It follows the green belly
plate paint through gaps in the old mask and separates the dark fingers from the wing web. The cheek
fins take the crest colour. The four horns keep an ivory finish. Frost's crest is violet and Venom's
olive scales are darker. Ashen has a dark upper sail and pale underside. The two surfaces cross in
Standing, so the pale underside wraps around the fold at each wing root.
The unchanged geometry had already failed r25, r30 and r35 on silhouette. The new paint was checked at
the first passing ratio, r40_25. Earlier scores are in `work/review_dfaf2a06/lod_repair.log`.
See `review/t2r/head_closeups.png` for all six faces.

Accepted source `assets_source/engine/models/rob_dragon.glb` matches the project export.
SHA-256 `7585c1f04719ffd04f8f8554e8b2004189910d1fa0cbec666b175bbdef1b8633`.

- The LOD0 positions, weights, joints, triangles and clips match the original in `work/before_t2r/`.
  The UV changes split vertices, so the mesh byte comparison differs. See `review/gates/final/`.
- Far LOD repair selected `r40_25`. No escaping faces at LOD0, LOD2 or LOD3.
  The final LOD1 UV fit clears every chart escape. Compare the original and revised LOD1 in `work/t2r_lod1/`. The fitter in `rise_of_baa/lanes/b2/b2_lod1.py` runs after far repair. It preserves the ordered triangles, positions, normals, joints, weights and all texture images.
- Winding, desktop and Android cooks, stale texture checks, engine validation (1382 descriptors on 420 models, 0 refused)
  and 54 installed viewer switches passed. Receipts in
  `rob_skeleton_claude/work/install_batch.OJADIhNU` relative to `level_generation/creatures/`.
- Review images in `review/tiers_vs_maestro.png` and `review/t2r/`. Composite viewer
  `rise_of_baa/viewer/index.html#dragon`.
