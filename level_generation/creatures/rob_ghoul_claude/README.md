# Rise of Baa Plague, Rotting and Pestbringer Ghoul (745–747)

The engine uses the B1 retexture described under [T2R](#t2r). The original L8 build is retained below for comparison.

## Original T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5, §4.7; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md). Status: **installed** in the engine 2026-12-10 (user approved the T pilot: "Approve, install T families").
Composite viewer `rise_of_baa/viewer/index.html#ghoul`.

## Base

- `assets_source/worlds/mm7/models/mm7_m470.glb` (MM7 ghoul), sha256
  `e0ac9cd12e0068f1d091919398b47b244c622de3768f0f47501bca9f32be29e8`; cooked sha256
  `a4f0e69f9c3e2fe74e540fa34feea978d1614f31fbf3e02e4d5bace2409e434a` (differs by design). Read only.
- Base region 0 = hair only; skin and the brown ringed suit are unmasked.

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same slender, pointy-eared humanoid. Differences ramps cannot reach: MM7's long mane (Maestro: short mohawk / short
hair), the Pestbringer's closed black top and shoulder pad. Tiered, with those noted.

## Colours (Maestro stand frame a, view 0, mean × 1.3 with hue filters)

| Skin | Row | Skin (ch 1) | Suit (ch 2) | Lower legs + torso straps (ch 3) | Hair (ch 0) |
|---|---|---|---|---|---|
| rob_ghoul_a | Plague 745 | #ab9db0 | #3d4277 blue (shorts) | skin #ab9db0, contrast 0.15 | #cfd0cf |
| rob_ghoul_b | Rotting 746 | #ad9fb2 | #6c1717 red | suit | #cfd0cf |
| rob_ghoul_c | Pestbringer 747 | #9c8c98 | #1e1c1c black | suit | #252624 |

Skin: measured chest #e6ddf5 / arm #c3b4c7 (lit); first set near those it read white in the viewer, so it was taken
down to the lavender grey the eye reads. Suit C: dominant near-black (darkest half #141211).

## Rise clip

As `rob_zombie_claude`: Death played backwards (`reverse_clip.py --src Death --name Rise --slow 1.1:2.15:1.8
--hold-end 0.2`), 4.79 s. The ghoul's Death is the same Mixamo source retargeted onto its rig.

## Build (`scripts/build.sh`)

`xeen_tiers.py` (`spec_ghoul.json`) → `add_region.py` skin (`body_ghoul_skin.json`) → suit (`body_ghoul_suit.json`,
everything below the head outside 0/1) → split (`body_ghoul_split.json`: ch 2 below the knee and on the torso) →
`reverse_clip.py` → `export/rob_ghoul.glb`.

## Gates (2026-12-10)

- LOD0 6,290 triangles (unchanged); regions cover 94 % of the front silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py --added=Rise`: 9 clips, 1,512 channels, skin and 8 primitives
  byte-identical.
- Viewer `check_viewer.mjs` exit 0 (3 tiers, 30 switches). Shots `review/shots/`, sheets
  `review/shots_sheet_{a,b,c}.png`, `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_ghoul_claude/export/rob_ghoul.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_ghoul.glb` sha256 `0678d8a13eddda3d5a62d5414e946b04a511a46eec394f1a0029c455704a2921` (= export); cooked `assets_dev/engine/models/rob_ghoul.glb` sha256 `be1373e51431d1442c7a71dbb90df8e2585b09750503f8710ee4ce3b90941697`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 ghoul` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1,378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- Hair shape (mane vs mohawk); Pestbringer's closed top and shoulder pad; bracers on A and B take the suit colour.
- A's skin-coloured lower legs and straps keep a faint trace of the suit pattern and its rings.

## T2R

- Source `work/source_mm7_m470.glb` (base + T weights/rests/clips, `t2r_carry_t.py`), staged in `work/before_texpass/`.
- Body layout done: `work/uv_rob1.npz` 2K atlas 76.7 %, fragments 1.2 %, stretch p90 1.23, spread 1.21, 0 zero-area;
  body AO `textures/tp_ao_2k.png`; upload `texturing/uv_rob1_body_upload.glb`.
- Head layout `work/uv_head1.npz` uses 3,114 triangles and 16 islands, 74.6% coverage, 0% fragments, p90 stretch
  1.20 and density spread 1.17. The ears and neck join the hair and eyes on the 1K head set.
- Meshy returned all 6 requested 4K paints on the locked layouts (60 credits). The registered masters and
  request hashes are in `references_hd/` and `requests/uploads_*.json`. Task IDs by job follow.
  - `retexture_body_a_v1` — `01a26bc5-cc85-75ed-bac8-04a7b7fa05ea`
  - `retexture_body_b_v1` — `01a26bc5-e484-7232-ba71-23a9c720dad7`
  - `retexture_body_c_v1` — `01a26bc6-2ff2-74f3-9895-c098b3a8c716`
  - `retexture_head_a_v1` — `01a26bcd-6246-7462-aa98-eeffab2b8bec`
  - `retexture_head_b_v1` — `01a26bcd-7f0b-74ac-af4b-8741660e9e51`
  - `retexture_head_c_v1` — `01a26bcd-9bc7-7350-a746-f8e04698bc31`
- Replay `rise_of_baa/scripts/t2r_b1_paint.sh ghoul <tier>` and `l6_head_paint.sh ghoul <tier>` for A, B and C.
  A keeps the bare torso and indigo knee shorts, B the slashed red suit and C the black top, single bracer and
  red foot covers. The clothing ramps stay off the faces. The base's long swept-back hair and raised laces remain.
- The orchestrator approved v2 on 2026-12-12. For A run `scripts/chest_laces.py` once after body grading to take
  each raised lace's colour from the adjacent skin and soften the painted shadow under it (`review/t2r/touch_v2_a.png`).
  Build via `t2r_b1_candidate.sh ghoul v2 "a b c" a b c a b c`. The v2 paint superseded v1 before the LOD rebuild
  in `work/t2r_candidate_v1.log`. T's 10 clips include the custom Rise animation.
- Final r25_12 LOD0–3 triangles 6,290 / 3,145 / 1,564 / 760. After splitting the head, body atlas 61.7% and
  head atlas 74.6%. Winding, texture, reduction UV, LOD, review and viewer checks passed. The skin, 10 clips and
  1,680 channels match T. The oriented weighted triangles also match at LOD0 and LOD1, colour and shadow.
- Shared checks reported 349 failures against 326 on T. Of the 42 flagged differences, 31 refer to shadow0,
  reported separately only on R. T and R have identical weighted shadow0 triangles. The remainder are on far
  levels. The directional comparison also picks up running contact at LOD3 (23.3 → 20.5%). Walking shadow3
  right foot depth rises by 3.6 mm and its yaw changes by up to 52.8° in Running, from 121.3° to 174.2°.
- At Walking's peak right-foot lift the knee reading on LOD3 changes from 15.7° at frame 32 to 66.7° at frame 19
  (48 fps). This gate reads the angle at the time selected by a sole sample with one vertex instead of two.
  At both frames T and R give identical knee angles and minimum right foot heights (frame 19, 10.0 mm, frame 32,
  3.2 mm). At Sprint frame 16 the sampled airborne gate rises 533.1 → 566.8 mm while the right foot minimum
  remains 471.4 mm on both builds. See `review/gates/final/sole_sampling.txt`.
- Use `rise_of_baa/scripts/t2r_b1_lod1_face.py ghoul <after_far_repair.glb> <corrected.glb>` before the fitter
  below. The head's area is
  under 10% of its welded component, so the shared whole-component rule assigned 970 head triangles to the body
  on LOD1. Reclassifying each LOD1 face by its nearest same-facing LOD0 face and projecting onto that material's
  charts restores 1,568 head and 1,577 body triangles, with the same ordering applied to the shadow.
- The orchestrator approved the exceptions above and the final LOD1 UV adjustment on 2026-12-12.
  After far-level repair, run `rise_of_baa/lanes/b2/b2_lod1.py ghoul <in.glb> <out.glb>`.
  It removed all LOD1 chart escapes (1,153 body, 27 head before reassignment before fitting). All four levels now show zero escapes.
  LOD1 body colour error relative to LOD0 improved from 49.2 to 32.0 at p95 and from 6.77% to 3.48% over 40.
  `review/gates/final/before_fit/` holds the prior measurements. The shared motion gates are from that build.
  After fitting, `fit_equal.txt` confirms byte-identical attributes at all indexed triangle corners except UVs,
  unchanged animations, skin, materials and images. Winding, texture quality and the UV audit were run again.
- Installed with `tools/install_model.py --engine` and the existing cook sidecar. Source SHA256
  `1437684203dbb2f77df3b74271c6efcfb72092a76baad0a9a386b074f1531fa3`, desktop
  `c978a3a1233476c7b3f56e8a8c4b0ee89783e64131d4e8a05f24f365108752fc`. Logs in
  `rob_titan_claude/work/install_batch.tj56Ht9x/` relative to `level_generation/creatures/`.
- Android cook and desktop verification passed for this batch. Of 36 retired keys, 72 files were removed
  across both profiles after the unreferenced check. No active or retired batch keys in `verify-final.log`.
  Installed viewer switched 30 times with no failures. Composite passed. All-world actor check had 0 refusals.
