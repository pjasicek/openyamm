# Rise of Baa Whispering, Tempest and Storm Elemental (817-819)

The engine uses the B1 repaint described under [T2R](#t2r). The original L8 build is below for comparison.

## Original T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §5 (wave 2, T); lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[lanes/L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md). Status: **candidate** (2026-12-10), not
installed; pending row `work/row.json`.

## Base changed

The first run planned MM6's air elemental (`mm6_aie1`) and was flagged before tiering: a faceless whirlwind cone,
where Maestro's storm elementals are a muscular torso with fists over a tornado tail. **The user decided on
2026-12-10** to tier MM6's djinn instead, which has that torso-over-whirl shape. It is also the base of the Rise of Baa
djinns (`rob_djinn_claude`, installed), so the two families share a body. Files of the flagged run carry an
`old_flagged_` prefix in `work/`; `review/silhouette_vs_maestro.png` is that first check (against the air elemental),
`review/silhouette_alt_mm6_djn.png` the check against this base.

## Base

- `assets_source/worlds/mm6/models/mm6_djn.glb` (MM6 djinn), sha256
  `4b4d91f14fa4b78106e83bc7419a227087cceea797468e2dc8295fabc62eac84`; cooked `assets_dev/worlds/mm6/models/mm6_djn.glb`
  sha256 `3dde7a135632185fbf02240bf651f01040570f7bc646b57bb323cf707f58ae04` (differs by design: the cook). Read only.
- Base regions 0 = the skin, 1 = the armband gems; the grey swirl tail, gold bands, waistband, earrings, topknot,
  eyebrows and beard are unmasked. LOD0/1, LOD2 and LOD3 each have their own atlas. No attachments.

## Silhouette check (`review/silhouette_alt_mm6_djn.png`)

Same muscular, bald torso with fists over a whirl. Maestro's tornado is a straight column; MM6's tail curls to a
point. MM6's topknot, beard and pointed ears stay as shapes. Tiered, whole body (D-10).

## Colours (Maestro stand frame a, view 0, `scripts/measure.sh`)

The frames are near white already, so × 1.3 clips; the measured mean and darkest half are used directly (C without
its streaks: sat > 0.25, val < 0.75). Round 1 (A #5ad6e2 and B #96d8da with white highlights, C #428a8e) read pale
and grey beside Maestro's saturated cyan; round 2 made A full cyan without the white highlight, B a paler cyan with
a light highlight, and C a more saturated teal (#2a8c94, tail #38a0a8); round 3 took C down to a darker teal, as it still read close to A.

| Skin | Row | Skin (0), gems (1) | Tail (2) | Bands, belt, earrings, beard (3) | Glow (tail strands) |
|---|---|---|---|---|---|
| rob_storm_elemental_a | Whispering 817 (xm1034) | #2cc8dc (#8bf2f6 / #50eaf0) | #40d0e0 (#98eaee / #67dbe1) | #2cc8dc | cyan 0.02, 0.55, 0.70 |
| rob_storm_elemental_b | Tempest 818 (xm1035) | #62d2da, highlight #e4ffff (#97ecec / #5edede) | #80d8de, highlight #e4ffff (#94e1e1 / #6bd1d0) | #62d2da | pale cyan 0.15, 0.60, 0.65 |
| rob_storm_elemental_c | Storm 819 (xm1036) | #1e6a72 (#3c8385, x1.3 #4fabac / #457577) | #2c8088 (#469296 / #5a8185) | #1e6a72 | blue-white 0.40, 0.50, 0.85 |

Skin contrast 0.8; gems and channel 3 `lift` 0.6, contrast 0.5 (the beard's black comes up to 0.6 of the body
colour, the gold's relief flattens), so no jewellery or hair reads as such. Emission factors are linear, × 0.5.

## Build (`scripts/build.sh`)

`xeen_tiers.py` (`spec_storm_elemental.json`: skin, gems) → tail (`body_storm_tail.json`: low saturation below the
waistband, the box rob_djinn used) → the rest (`body_storm_rest.json`: every texel no other channel holds) →
`scripts/tail_glow_masks.py` (per LOD atlas: tail channel × a smoothstep of the base luminance 0.2 → 0.5, the swirl's
light strands; about 8 % mean over the LOD0 atlas, 4 % above half) → `claude_shared/emission.py` three times (one mask
per LOD atlas, on the `Genie_A[_LODn]_rob_storm_elemental_*` tier materials only; pulse 0.2 / 2.5 s) →
`export/rob_storm_elemental.glb`. `djn_a/b/c` stay in the copy unchanged. `scripts/round.sh` runs the build and every
gate; `scripts/viewer.py` builds the viewer from the pending row (the published row in `viewer/families.json` still
names the base as `viewer_source`).

## Gates (2026-12-10)

- LOD0 8,443 triangles (unchanged); 4 regions; cover 100 % of the front silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 9 clips, 1,620 channels, 1 skin, 8 primitives identical.
- Viewer `review/viewer/`, `check_viewer.mjs` exit 0 (3 tiers, 27 switches, none failed). Shots `review/shots/`
  (Standing, Walking, Attack, Hit, Death, head), sheets `review/shots_sheet_{a,b,c}.png`, read;
  `review/tiers_vs_maestro.png`, read over three rounds.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_storm_elemental_claude/export/rob_storm_elemental.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_storm_elemental.glb` sha256 `c68884de7fb77f84749c36177d4bd9116e6fb42a441dab41ff4dda406dc88a04` (= export); cooked `assets_dev/engine/models/rob_storm_elemental.glb` sha256 `790ec47c8262a526b5a70b1bcbf325a825f0221ac78b6d4dfc1c0eb7b08face0`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 storm_elemental` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- Translucency is not reachable with ramps: the body is opaque cyan / teal.
- Storm Elemental's white, pink and blue lightning streaks are a pattern: not carried; its tail glows blue-white
  along the swirl strands instead.
- Shapes: MM6's curled tail (Maestro: a straight tornado column), topknot, pointed ears and beard stay as relief in
  the body colour; the arm and wrist bands and the waistband still show as raised rings.
- Tempest Elemental: the bands, topknot and beard read a shade more cyan than its whitened skin (channel 3 has no
  white highlight); Maestro's B is about as cyan as A with white patches, ours is paler throughout.
- The glow covers the tail's light strands (MM6's swirl, not lightning). Lane L8: check it in game with bloom on and
  off, day and a dark corridor; `STRENGTH=0` in `scripts/build.sh` turns it off (or drop the three emission steps).

## T2R

The original T export is archived in `work/before_t2r/rob_storm_elemental_t.glb`. This B1 retexture keeps the selected
MM6 djinn silhouette including topknot, beard, bands and curled tail. The effect material covers all of those parts.
The smoothed wind face uses 1.5× density in the body atlas as specified by `references_hd/TIERS.md`.

- PartUV and Sparrow packed the 2K atlas at 67.3%, 70 islands, 0% fragments, p90 stretch 1.22, density spread 1.19
  and no zero areas. Upload with `t2r_prep_uploads.py storm_elemental <tier> --swap-lr` for A and C.
- Meshy returned all 2 requested 4K paints on the locked layouts (20 credits). The registered masters and
  request hashes are in `references_hd/` and `requests/uploads_*.json`. Task IDs by job follow.
  - `retexture_body_a_v1` — `01a26bfe-9803-76dc-be2b-f7058ddc5044`
  - `retexture_body_c_v1` — `01a26bfe-b565-754f-b68c-7d96b49966aa`
- Replay `t2r_b1_paint.sh storm_elemental <tier>` per paint. `scripts/ramp_b.py` anchors the middle of the tail and
  wind ramps to the former Tempest colours at A's regional medians and adds the pale white highlight. It extracts
  each mask channel separately before resizing, checks the medians and rejects non-finite stops. The initial local
  preview had empty selections because resizing the RGBA mask multiplied by the unused alpha channel.
- `t2r_b1_build.sh storm_elemental "a c" a a c` shares A's wind paint with B. C's branching lightning uses the second
  paint. After `l6_lod.sh storm_elemental` run `scripts/finish_t2r.py export/rob_storm_elemental.glb` once. The latter
  keeps each T tier's pulse and strength and derives the bright strands from the new tail's lightest texels at
  every level. LOD0 mean mask 0.062 on A/B, 0.060 on C. The orchestrator approved v2 on 2026-12-12.
- Final r25_12 LOD0–3 triangles 8,443 / 4,220 / 2,108 / 1,050. Run `rise_of_baa/lanes/b2/b2_lod1.py` after
  the glow pass. All 336 LOD1 UV escapes cleared. LOD1 colour error at p95 went from 37.4 to 36.1, with 4.06%
  over 40 (previously 4.34%). No chart escapes on any level. The tail glow stays bright across LODs, mean mask
  0.066 / 0.068 for A and B at LOD2 / 3, 0.055 / 0.054 for C. `review/gates/final/variant_images.txt` verifies
  A and B share images with different ramps at each LOD, and C uses its own paint throughout.
- Winding, texture, reduction UV, LOD, review and viewer checks passed. T's 9 clips, 1,620 channels, skin and
  both near levels' weighted positions, faces and edges match exactly. Shared checks report 142 failures against
  138 on T. The four increases are left arm p99 stretch on colour and shadow LOD0 in Attack and Cast
  (1.975 → 2.110). The seams change the number of indexed edges from 17,568 to 18,002 but leave the 13,223
  unique weighted edges identical. The orchestrator approved this sampling difference.
- Installed 2026-12-13 with `tools/install_model.py --engine` and the existing cook sidecar. Source SHA256
  `66c5d8b413cf380d9b84e30d71257fc9d118d240946f6208ffb68f056b2a4d2e`, desktop
  `40e3a2930df9e97ce00cd74106bf645d2178a36b60ad772cf26570a619c03f84`. Logs in
  `rob_storm_elemental_claude/work/install_batch.tUnGMtf2/` relative to `level_generation/creatures/`.
- Desktop and Android checks covered all 156 texture keys in the batch. Verification found no issues
  with any current or retired batch key. The installer removed 60 unreferenced files across both profiles.
  The installed viewer switched 27 times with no failures. The 59-family composite passed. The active
  actor check refused no models.
