# rob_drake: Rise of Baa Plague, Venom and Black Drake (751-753), R route (lane B3)

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md).

**Installed 2026-12-12.** See the final section for the R repaint. The original L8 notes describe the earlier T model.

## Base

- `assets_source/worlds/mm8/models/mm8_m560.glb` (MM8 wyvern), sha256
  `6555347621ddc125535438a8f1b7825eca416a4de5fb3878951b73c1c27b217d`; cooked
  `assets_dev/worlds/mm8/models/mm8_m560.glb` sha256
  `528c12d1354cb0fa5ce4fc95eddfb472fb991c4dae0b2812e3b11a02853c0b9a` (differs by design). Read only.
- Base regions: 0 the wing membrane, 1 the body and wing bones. Spikes, horns and claws unmasked (bone, as Maestro's).
- Clips: Fly (the idle and default clip), Attack, Hit, Death (0.75 s), Dead.

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same long-tailed two-legged wyvern with spiked back. Maestro holds the wings up; MM8's Fly frame 0 spreads them. Tiered;
the base's two regions match Maestro's split (body with bones, membrane), so no region was added.

## Colours (Maestro stand frame a, view 2, region means with hue filters)

| Skin | Row | Membrane (ch 0) | Body and bones (ch 1) |
|---|---|---|---|
| rob_drake_a | Plague 751 | #eadcd4, contrast 0.5, lift 0.6 (#f1dfd6 measured) | #40782a (#3a6c1f) |
| rob_drake_b | Venom 752 | #90ec74, contrast 0.5, lift 0.5 (#99f97e) | #28821f (#22741b) |
| rob_drake_c | Black 753 | #aca4d6, contrast 0.5, lift 0.5 (#a39ac7) | #3c3a22 (#3c3922; darkest half #282815) |

All three skins come from `m560_b` (its grey-blue membrane ramp is lighter than `m560_a`'s brown). Three rounds: the
first membranes read mid-grey and veined in the viewer, so they were flattened (contrast) and lifted until they read
pale as Maestro's.

## Build (`scripts/build.sh`; `scripts/round.sh` = build, gates, shots, sheet)

`xeen_tiers.py` (`spec_drake.json`) → `export/rob_drake.glb`.

## Gates (2026-12-10, `scripts/gates.sh`)

- LOD0 9,071 triangles (unchanged); regions cover 97 % of the front silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 5 clips, 381 channels, skin and 8 primitives identical.
- Viewer: the wyvern hovers 0.32 above its bind pose in Fly (node "Scene Root"), so the shared viewer's head focus
  framed the legs. The project copy `scripts/rob_review_viewer_drake.py` (written by `scripts/make_viewer_copy.py`)
  lifts the head focus by Fly's root offset; nothing else differs. `check_viewer.mjs` exit 0 (3 tiers, 15 switches).
- Shots `review/shots/` (Fly 0 front/quarter/right, Fly 0.5, Attack 0.6, Hit 0.3, Death 0.7, head quarter/front),
  sheets `review/shots_sheet_{a,b,c}.png`, read; `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_drake_claude/export/rob_drake.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_drake.glb` sha256 `bfb844de0c0578b485d14d3b7780a51c37c872b248f97cb3a79e79d71d4e0843` (= export); cooked `assets_dev/engine/models/rob_drake.glb` sha256 `0e3af248ff364a7ef65dcc9be09d9a6c86e798b71343ff2e8e0f653487ece53f`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 drake` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Earlier T review notes

- The membranes keep MM8's vein texture (a little blotchier than Maestro's smooth membranes); MM8's red eyes stay.
- The shared viewer now corrects the Fly camera using the hovering root offset.

## T2R prep (2026-12-12, lane B3)

- T export backed up in `work/before_t2r/` (`SHA256SUMS`: rob_drake `bfb844de`); base `mm8_m560.glb` in `base/`
  (`65553476`); glb_diff base vs T: materials and variants only. Before sheet: `review/before_t2r/before_sheet.png`.
- Base layout: 60.8 % atlas. New layout `work/uv_rob4.npz` (texpass.json, 2048, partuv_threshold 1.05): 68.2 % /
  1.1 % fragments / stretch p90 1.15 / spread 1.07, 266 charts, no fallbacks. Runs 1-3 (63.3, 64.8, 64.0 %) lost
  space to branched wing-bone and leg charts (`review/uv_rob2_layout.png`); a lower threshold cut them into simpler
  charts. AO `textures/tp_ao_2k.png` on uv_rob4. `work/uv_rob1.npz` is now a byte copy of uv_rob4 (the shared scripts
  read uv_rob1; the old run 1 is in `work/rejected_layouts/`).
- Request: `requests/retexture_body_a.json` on `texturing/uv_rob4_body_upload.glb` (`30144924`), masters
  `references_hd/` (equal to the accepted hashes). 1 job, 10 credits. The paint succeeded.
- Grade note: body less yellow, toward hue ~97°.

## Installed repaint (2026-12-12, lane B3)

One 4K Meshy paint (10 credits) supplies all three skins. Compose the body with
`l6_compose.py drake a meshy/retexture_body_a_v1`, then run `b3_build.sh drake a a a a` and
`b3_candidate.sh drake`. The two regions in
`scripts/b3_regions.json` separate wing membranes from the body and wing bones. Plague's green moves to hue 97°,
Venom has bright green membranes and Black has lavender membranes. The far wing can read white in the viewer's key
light. The shared viewer now tracks the hovering root in Fly.

Accepted source `assets_source/engine/models/rob_drake.glb` matches the project export.
SHA-256 `64fadbb928162086159fdb550a8dc95aa9f7bb89404afd7f1abaaed9ee55f4bb`.

- The LOD0 positions, weights, joints, triangles and clips match the original in `work/before_t2r/`.
  The UV changes split vertices, so the mesh byte comparison differs. See `review/gates/final/`.
- Far LOD repair selected `r25_12`. No escaping faces at LOD0, LOD2 or LOD3. The shared-map LOD1
  still has 183 escaping faces.
- Winding, desktop and Android cooks, stale texture checks, engine validation (1382 descriptors on 420 models, 0 refused)
  and 15 installed viewer switches passed. Receipts in
  `rob_drake_claude/work/install` relative to `level_generation/creatures/`.
  The global cook check during concurrent installs reported 22 unrelated issues and none for this model.
- Review images in `review/tiers_vs_maestro.png` and `review/t2r/`. Composite viewer
  `rise_of_baa/viewer/index.html#drake`.
