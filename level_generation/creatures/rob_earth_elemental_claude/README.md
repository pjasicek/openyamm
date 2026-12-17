# rob_earth_elemental: Rise of Baa Cracked, Blight Terra and Magma Elemental (814-816), R route (lane B3)

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §5 ("magma emission" on C); lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md).

**Installed 2026-12-13.** See the final section for the R repaint. The original L8 notes describe the earlier T model.

## Base

- `assets_source/worlds/mm8/models/mm8_m504.glb` (MM8 earth elemental), sha256
  `437154a1d41e85107e949a732703493b417cb7cb5ef86dd84e0de8e08aa2c7db`; cooked `assets_dev/worlds/mm8/models/mm8_m504.glb`
  sha256 `20650bbf617ccd6bd68476ba4fc103c439651244f16ddeb27b34b89773d19ca9` (differs by design: the cook). Read only.
- One material per tier draws every LOD and the death rubble (one 2080 × 1024 atlas). Region 0 = the whole rock body:
  stone plates with a dark crack network between them.

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same bulky stone humanoid; MM8's is chunkier with large plates, Maestro's slimmer with pitted stone. Tiered.

## Colours

Maestro stand frame a, views 0 and 2, × 1.3 (`rob_rat_claude/scripts/maestro_colours.py`): whole figure mean and
darkest half; C split into dark stone (val < 0.3) and orange veins (hue 0-50, sat > 0.5, val > 0.45; 36 % of the
figure in view 0). Round 1 A (#5c4431) read too light and orange beside Maestro; round 2 darkened A and B.

| Box (× 1.3, v0 / v2) | A xm1037 | B xm1038 | C xm1039 |
|---|---|---|---|
| mean | #725741 / #735a45 | #504136 / #4c3e34 | #c1623b / #b7532e |
| darkest half | #493322 / #422e1f | #31261f / #29201a | stone #3c2b26 / #37241f, veins #ff773d / #ff6d35 |

| Skin | Row | Stone (region 0) | Glow |
|---|---|---|---|
| rob_earth_elemental_a | Cracked Elemental 814 | #4c3828 mid brown | none |
| rob_earth_elemental_b | Blight Terra Elemental 815 | #362d27 dark grey-brown, shadow #2a2622 | none |
| rob_earth_elemental_c | Magma Elemental 816 | #2c2220 near-black, shadow #6a1606 (red in the cracks) | crack network, factor 1.0, 0.2, 0.03, pulse 0.2 / 3 s |

## Magma emission (C only)

The engine glows per skin: emission is per material and each tier skin has its own material copy, so only
`EarthElemental_A_rob_earth_elemental_c` carries `emissiveFactor` and the mask; A and B have none. No engine or tool
change was needed.

- `scripts/magma_mask.py` (project script): region 0 texels dark against their local mean (Gaussian radius 8, 0.10
  → 0.30), kept only in connected pieces of at least 120 texels (the crack network; the pits are small dots), grown
  1 texel and blurred 1.2. 24 % of the atlas is above half. `xeen_tiers_claude/lava_cracks.py` (the Lava Golem's)
  was tried first: it also lit every pit and the body read as a fine orange net.
- `claude_shared/emission.py --material EarthElemental_A_rob_earth_elemental_c --mask work/build/magma_mask.png
  --color rob_earth_elemental_c=1.0,0.2,0.03 --pulse 0.2,3` (textured, so it blooms).
- The glow covers more than the 1-10 % of CLAUDE_CREATURE_TEXTURES.md on purpose: Maestro's veins are about a third
  of the figure and are the tier. Lane L8: check it in game with bloom on and off, day and a dark corridor.

## Build (`scripts/build.sh`)

`xeen_tiers.py` (`spec_earth_elemental.json`, all skins from `m504_a`) → `magma_mask.py` → `emission.py` →
`export/rob_earth_elemental.glb`; `m504_a/b/c` stay in the copy.

## Gates (2026-12-10)

- LOD0 4,500 triangles body + 5,132 rubble (the base's); 1 region; covers 100 % of the front silhouette.
- `check_winding.py`: 0 inverted closed parts.
- `clips_unchanged.py`: 10 clips, 2,192 channels, 1 skin, 16 primitives byte-identical.
- Viewer `review/viewer/`, `check_viewer.mjs` exit 0 (3 tiers, 30 switches, no console errors); three.js shows the
  emission as it is.
- Shots `review/shots/`, sheets `review/shots_sheet_{a,b,c}.png`, read; `review/tiers_vs_maestro.png`.
  `../rob_hydra_claude/scripts/review.sh earth_elemental ...` runs them all.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_earth_elemental_claude/export/rob_earth_elemental.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_earth_elemental.glb` sha256 `29e700a0a2d61ba6087490b449b60169ca7fcb7d61cc81f216018e0e9d98adf3` (= export); cooked `assets_dev/engine/models/rob_earth_elemental.glb` sha256 `46e1d6d01ca557d4068f4893ce723447685f2ecafacddfdc9008f9f73d960fb6`.
- Tier C (Magma) glows: only its skin material carries the emission (crack mask, pulse); check it in game with bloom on and off.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 earth_elemental` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Earlier T review notes

- MM8's stone is large plates with thin cracks; Maestro's is pitted, slimmer stone (shape and pattern).
- C's veins follow MM8's even crack network (a net over the whole body); Maestro's are wide, uneven flows with
  large black plates between. The death rubble glows too (same material).

## T2R prep (2026-12-12, lane B3)

- T export backed up in `work/before_t2r/` (`SHA256SUMS`: rob_earth_elemental `29e700a0`); base `mm8_m504.glb` in
  `base/` (`437154a1`); glb_diff base vs T: materials and variants only. Before sheet:
  `review/before_t2r/before_sheet.png`.
- Base layout: 44.1 % atlas (2080x1024), stretch p90 1.9. New layout `work/uv_rob2.npz` (texpass.json, body mesh
  EarthElemental only, 2048, partuv_threshold 1.1): 72.3 % / 0.2 % fragments / stretch p90 1.22 / spread 1.14,
  29 charts. Run 1 (threshold 1.25): 63.6 %, 17 large charts. AO `textures/tp_ao_2k.png` on uv_rob2. `work/uv_rob1.npz`
  is now a byte copy of uv_rob2 (the shared scripts read uv_rob1; the old run 1 is in `work/rejected_layouts/`).
- Rubble (`scripts/rubble_probe.py`): 68 % of its area lies on the body surface, 32 % is caps. At build its surface
  UVs are projected from the body layout and its caps mapped into the body atlas's stone charts (a build step to
  write after the paint). Far LODs share the LOD0 material.
- Requests (masters equal to `creature_3d_progress.json`): `requests/retexture_body_a.json` (references_hd) and
  `retexture_body_c.json` (references_hd/tier_c, after M2's lava touch-up) on `texturing/uv_rob2_body_upload.glb`
  (`3e311c06`). 2 jobs, 20 credits. C's emission mask comes from C's own lava paint; the magma emission stays.
- Grade note: A darker (median ~63), more mottled.

## Installed repaint (2026-12-13, lane B3)

The earlier two 4K body paints (20 credits) supply A and C. Blight Terra uses a dark grey-brown ramp on A.
The third Magma pass concentrates the widest, hottest cracks around the torso and hips. Against subdued
forehead seams, the glowing sockets follow the brow in bind space. Run `scripts/b3_rebuild.sh`, which
passes the flags in `scripts/magma_paint_args.txt` to `scripts/magma_paint.py`. The emission map and the
mask protecting red edges against the basalt ramp are separate. The death rubble UVs are carried by
`scripts/rubble_uv.py`, which also fits projected cap faces within painted charts. The larger rubble
node keeps its original four meshes. `scripts/b3_lod.py` explicitly targets EarthElemental for far
repair and checks both Magma material chains for the pulse and emission maps.
The scratch winding comparison in `work/rubble_winding.txt` traces the old Rubble_LOD3 warning
to a pair of triangles and their reverse copies. Their combined volume is zero. The old cooked
index order gave a rounding residual of −1.8 × 10⁻²⁰ m³. The new cooked check passes directly.
Compare the repaint against the accepted masters in `review/t2r/vs_masters_c.png`.

Accepted source `assets_source/engine/models/rob_earth_elemental.glb` matches the project export.
SHA-256 `e21cb5c66c6f0c8e0d6978d52f40c8afea86283236733b1e759c75e5efdba29e`.

- The LOD0 positions, weights, joints, triangles and clips match the original in `work/before_t2r/`.
  The UV changes split vertices, so the mesh byte comparison differs. See `review/gates/final/`.
- Far LOD repair selected `r25_12`. No escaping faces at LOD0, LOD2 or LOD3.
  The final LOD1 UV fit clears every chart escape. Compare the original and revised LOD1 in `work/t2r_lod1/`. The fitter in `rise_of_baa/lanes/b2/b2_lod1.py` runs after far repair. It preserves the ordered triangles, positions, normals, joints, weights and all texture images.
- Winding, desktop and Android cooks, stale texture checks, engine validation (1382 descriptors on 420 models, 0 refused)
  and 30 installed viewer switches passed. Receipts in
  `rob_skeleton_claude/work/install_batch.OJADIhNU` relative to `level_generation/creatures/`.
- Review images in `review/tiers_vs_maestro.png` and `review/t2r/`. Composite viewer
  `rise_of_baa/viewer/index.html#earth_elemental`.
