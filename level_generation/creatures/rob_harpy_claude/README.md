# Rise of Baa Plague, Carrion and Evil Harpy (787-789)

The engine uses the B1 repaint described under [T2R](#t2r). The original L8 build is below for comparison.

## Original T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md). Status: **candidate** (batch 3, worker W2), not
installed. Pending row `work/row.json`.

## Base

- `assets_source/worlds/mm7/models/mm7_m262.glb` (MM7 harpy), sha256
  `80b9800e90f3740db98f765a5488b9cb828bdce036f5e606b7ba01a6157cf591`; cooked
  `assets_dev/worlds/mm7/models/mm7_m262.glb` sha256
  `b2b076a860bbe4260728e59c4eed1067e562547eb480bb5ee87e7f5e5f0207d0` (differs by design). Read only.
- Base regions: 0 the teal outer wing feathers, 1 the bracers. Skin, hair, bra, coverts, thighs and orange legs were
  unmasked. Clips: Attack, Dead, Death, Hit, Walking (her hover loop, the standing and default clip).
- **Scimitar:** the base binding (`assets_dev/worlds/mm7/models/actors.yml`, Harpy A-C) attaches
  `worlds/mm7/models/mm7_m262_sword.glb` at node `Sword`: a curved scimitar with a gold guard
  (`work/sword_preview.png`), no region mask, one material for every variant, so the rob skins fall back to its
  variant 0 and need no new skins. Lane L8's binding keeps that attachment. The review viewer draws no attachments.

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same winged woman on bird legs with a scimitar. Maestro's hair differs (A mohawk, C shorter blond), and his C wears a
skirt the base lacks. Tiered.

## Regions

The base's two regions could not carry Maestro's six colour areas, so the project copy `scripts/add_region_ext.py`
(xeen_tiers_claude/add_region.py plus `"extend": true`: union the classified texels into an existing channel and replace
that channel's ramp on every material) grows the two existing channels; `add_region.py` adds the other two:

| Ch | Part | Spec |
|---|---|---|
| 0 | whole wing: the teal outer feathers plus the brown coverts (wing boxes; at the shoulder roots only non-skin texels) | `body_harpy_coverts.json` (extend) |
| 1 | garments: bracers plus the silver bra and gold trims (front torso box) and the bikini bottom with the hips (y 0.86-1.03) | `body_harpy_garments.json` (extend) |
| 2 | thighs, tail feathers, bird legs and claws (lower body boxes, hands outside) | `body_harpy_legs.json` |
| 3 | skin: everything left but the grey hair (sat < 0.14) | `body_harpy_skin.json` |

The base skins `m262_a-c` stay in the copy but lose their bracer tint (channel 1's ramp is refitted to the base colour)
and are not bound from it.

## Colours (Maestro stand frame a, view 0, × 1.3 with hue filters, then taken down in the viewer)

| Skin | Row | Wings (0) | Garments (1) | Thighs and legs (2) | Skin (3) |
|---|---|---|---|---|---|
| rob_harpy_a | Plague 787 | #2a2827 (#262524 measured) | #32432d (#263422) | #36423f, shadow #34494b, highlight #5a4c42, contrast 0.6 (thighs #374b4c, legs #5f5146) | #2c4546 (#345153) |
| rob_harpy_b | Carrion 788 | #42352c (#372c25) | #6a221c red | #4c4038, contrast 0.6 (#574a40) | #80604e (#987665) |
| rob_harpy_c | Evil 789 | #423e1e (#4d482d) | #8a8279, contrast 1.1 (#7b736c) | #524622, contrast 0.7 (#544825) | #745f46 (#8f795c) |

Four rounds against `review/tiers_vs_maestro.png`: at the measured × 1.3 the viewer drew the skin cream and the legs
pale (the flat skin sits high on its ramp under the viewer's light), so skin, legs and C's wings were taken down until
the rendered skin (sampled in the head shots) sat near Maestro's.

## Build (`scripts/build.sh`; `scripts/round.sh` = build, gates, shots, sheet)

`xeen_tiers.py` (`spec_harpy.json`, three skins from `m262_a`) → `add_region_ext.py` coverts → `add_region_ext.py`
garments → `add_region.py` legs → `add_region.py` skin → `export/rob_harpy.glb`.

## Gates (2026-12-10, `scripts/gates.sh`)

- LOD0 7,312 triangles (unchanged); regions cover 96 % of the front silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 5 clips, 960 channels, skin and 8 primitives identical.
- Viewer `check_viewer.mjs` exit 0 (3 tiers, 15 switches). Shots `review/shots/` (Walking 0 front/quarter/right,
  Walking 0.5, Attack 0.6, Hit 0.3, Death 1.0, head quarter/front), sheets `review/shots_sheet_{a,b,c}.png`, read;
  `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_harpy_claude/export/rob_harpy.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_harpy.glb` sha256 `9b2d96b6c0c280992c662568307044178d173a8def9f8a4a681537baf17300d4` (= export); cooked `assets_dev/engine/models/rob_harpy.glb` sha256 `07b36d8ac21d996b0eea43da61ab90b1e4bac4a8984436db873eb8523de02b99`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 harpy` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- Hair: MM7's long white-grey hair on all three (Maestro A dark mohawk, C blond); no channel left.
- B's shorts and C's skirt are the hip feathers recoloured, not cloth; C's wings lack the yellow leading edge.
- A small orange spot at each ankle spur stays unmasked; a faint seam shows where the head atlas meets the chest.
- `add_region_ext.py` is a project copy: if lane L8 wants `extend` shared, it belongs in `xeen_tiers_claude/add_region.py`.
## T2R

- The T build is saved under `work/before_t2r/rob_harpy_t.glb`. The updated source uses MM7 M262 with T's clips,
  skin and animation rests. The body upload used the locked 2K atlas (72.5%, 188 islands, 1.5% fragments,
  p90 stretch 1.18, density spread 1.12). The 1K head layout includes 1,744 triangles (66.0%, 26 islands,
  1.8% fragments, p90 stretch 1.19, spread 1.07). Both have zero degenerate UV faces.
- Meshy returned all 6 requested 4K paints on the locked layouts (60 credits). The registered masters and
  request hashes are in `references_hd/` and `requests/uploads_*.json`. Task IDs by job follow.
  - `retexture_body_a_v1` — `01a26c1c-d257-7227-8479-e62c2be64fb1`
  - `retexture_body_b_v1` — `01a26c1c-e9c3-755a-ae93-8de36876b357`
  - `retexture_body_c_v1` — `01a26c1d-0077-7241-a7ed-4ffa599dbf5c`
  - `retexture_head_a_v1` — `01a26c1d-1812-753a-9d2d-e15defef0fdf`
  - `retexture_head_b_v1` — `01a26c1d-355f-733a-899c-d8bd3146863b`
  - `retexture_head_c_v1` — `01a26c1d-4fca-7627-96d3-3b099fa424df`

- Rebuild paints via `rise_of_baa/scripts/t2r_b1_paint.sh harpy <tier>`, then `l6_head_paint.sh harpy <tier>`
  for A/B/C. The separate head masks omit the wing and cloth ramps.
- On C, `scripts/cuffs.py` after body grading removes yellow wing highlights from the cuff shells and the
  skin underneath. The replacements use B's cuff detail tinted to C's dark leather and nearby skin sampled
  in bind pose. `review/t2r/touch_v2_c.png` compares the two versions in Attack. The orchestrator approved
  the repaint subject to this correction. The v2 paint superseded v1 before repair in `work/t2r_candidate_v1.log`.
- Build with `t2r_b1_build.sh harpy "a b c" a b c a b c` and `l6_lod.sh harpy` from `rise_of_baa/scripts/`.
- The first three far reductions lost too much of the wings. r40_25 passed with LOD2 outline 4.9%, colour 9.7,
  LOD3 outline 6.1%, colour 7.3. Final LOD0–3 triangles 7,312 / 3,652 / 2,920 / 1,824. The body atlas covers 64.6%
  after the head split, p90 stretch 1.17. Head coverage stays at 66.0%.
- Before the UV fit, LOD1 had 347 escaping body and 39 escaping head triangles. Run `t2r_b1_lod1_face.py harpy`
  to correct the LOD1 component rule (133 faces assigned to the body instead of the head, two in reverse), then
  `rise_of_baa/lanes/b2/b2_lod1.py harpy`, both with input and output GLB arguments. Zero chart escapes remain on
  any level. LOD1 body colour p95 66.4 → 65.1 and share above 40 11.24% → 10.94%.
- Winding, texture, reduction UV, LOD, review and viewer checks passed. All tiers have separate head and body paints
  at every LOD (`review/gates/final/variant_images.txt`). T's 5 clips, 960 channels, skin and oriented weighted
  triangles on both near levels, including shadows, all match. Shared checks report 576 failures against 582 on T.
  Only LOD2 shadow head overlap worsened, 29.07 → 32.79 mm in Death at 0.375 s. The orchestrator approved v2
  and the exception on 2026-12-12.
- Installed 2026-12-13 with `tools/install_model.py --engine` and the existing cook sidecar. Source SHA256
  `1b2c05319564de2067b8057d88abdbb675d1b4d5b5fb535d0d907ed42ec3a14a`, desktop
  `f0e0fe9c638b9a021a79a3bdc24a0adae5cea0555e656b5f7218bebe69cbf4b9`. Logs in
  `rob_storm_elemental_claude/work/install_batch.tUnGMtf2/` relative to `level_generation/creatures/`.
- Desktop and Android checks covered all 156 texture keys in the batch. Verification found no issues
  with any current or retired batch key. The installer removed 60 unreferenced files across both profiles.
  The installed viewer switched 15 times with no failures. The 59-family composite passed. The active
  actor check refused no models.
