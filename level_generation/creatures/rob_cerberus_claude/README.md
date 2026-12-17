# rob_cerberus: Rise of Baa Hell Hound (682-683) and Cerberus (684), R retexture (lane L6)

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4, §4.8 (bases from other worlds);
lane brief [rise_of_baa/lanes/L6.md](../rise_of_baa/lanes/L6.md). Status (2026-12-11): **installed** (user approved;
`../rob_soldier_claude/work/install_l6.sh`): `assets_source/engine/models/rob_cerberus.glb` (sha256 f0cd4dc9…), cooked;
review viewer rebuilt from the engine copy (`scripts/viewer_cerb.py`, `--candidate` for the export), composite row
`work/row.json` published, check_composite clean.
Lease `engine:rob_cerberus`, owner rob_L6. The earlier T candidate (lane L8, ramps on Hesper's paint) is kept as
`work/before/rob_cerberus_T_candidate.glb` and `work/before/tiers_vs_maestro_T.png`; its notes are at the end.

## Base

- `assets_source/worlds/hesper/models/hh_cerberus.glb` (Hesper), sha256 `aa6a60d4…`, copied to `base/` and
  `work/before/`. Read only: Hesper's model and its project (`hh_hound_claude`, `hh_cerberus_reduce_mr`) stay as they
  are; the retextured copy is the engine install (`install_model.py export/rob_cerberus.glb --engine`, on the word).
- The Cerberus body shares the one-headed hound's repacked uv_atlas layout texel for texel (`scripts/layout_probe.py`:
  UV coverage IoU 0.996 against `hh_hound_claude/texturing/hound_repacked_upload.glb`; the two extra heads reuse the
  head's texels). So the paid job retextures that upload (copied to `texturing/`), and its paint lands on all three
  heads. Atlas 65.5 %, stretch p90 1.42, fragments 0.6 % (thresholds met; no re-lay).

## Route (`scripts/`, all paths in the project)

1. Masters: L1's passed set (`references_hd/`, one-headed edits of hh_hound's masters; 01 horns conformed and 02
   graded after review r3), copied to `requests/masters_a/` (RGB already zero under alpha 0).
2. Meshy `retexture_body_a_v1` (meshy-7, original UV, PBR, 4K; front, left, back, right), 10 credits, task
   01a2623e-c369-7362-b800-21282aa224ed, `meshy/retexture_body_a_v1/`.
3. `make_layout.py` (layout and texel rasters from the upload), `compose.py meshy/retexture_body_a_v1`: colour 4K → 2K
   once, normal → 1K at the base's tilt (scale 0.61), metal/rough (hound AO, roughness ≥ 128), grade fine 0.6 local
   0.3 contrast 1.04 saturation 1.0 (gentle: the muzzle keeps a faint scale grain).
4. `regions.py`: mask from the NEW paint. R fur (80 % of texels): luminance-quantile match to the masters' fur, then
   flattened (contrast 0.6, gain 0.6 linear: Meshy's rope weave read as white flecks and mid grey in the viewer).
   G bone: the horn charts plus the horns' pale lower faces, whole paws (claws and pads) and the pale spine ridge →
   #3a3431, contrast 0.55. Teeth, gums, tongue, inner ears and eyes keep the paint. Emission mask: the red eyes only.
5. `apply.py work/applied.glb`: new LOD0 maps (gutter_fill.py last, on the Cerberus' own UVs), ramps, eye glow
   dim red [0.55, 0.05, 0.03] with Hesper's pulse kept, MawGlow [0.32, 0.035, 0.02] (was orange [1, 0.16, 0.01]),
   skins renamed cerberus/three_jaws/crown_cerberus → rob_cerberus_a/_b/_c (one Maestro set: same maps and ramps).
6. `work/run_lod_repair.sh` (lod_repair venv, accepted r25_12), `fix_variant_maps.py --all --param`, export, viewer
   (`viewer_cerb.py`, the family viewer builder with this row in memory). All of 3-6: `work/rebuild.sh`.
7. `work/shots_and_gates.sh`: shots, sheets and every gate below; `tiers_vs_maestro.py` → `review/vs_maestro.png`.

## Checks (export sha256 f0cd4dc9…, FUR_GAIN 0.35, `review/gates/`)

| Check | Result |
|---|---|
| clips_unchanged vs base | 9 clips, 972 channels, skin and 12 primitives byte for byte IDENTICAL |
| winding | 0 inverted |
| texture_quality body | atlas 65.5 %, stretch p90 1.42, fragments 0.6 % (LOD2/3 own maps 41.2 / 29.2 %) |
| reduction_uv_audit | LOD0 0 escaping; LOD1 body 355 and maw 25, the same as the installed base (its LOD1 is unchanged) |
| shared gates (`gates.json`) | base and candidate identical: 42 PASS, 2 FAIL (LOD3 lod_ratio 0.123 > 0.1, the base's), 546 UNVERIFIED (the runner has no quadruped joint map; the motion is Hesper's, unchanged) |
| far LODs | repair r25_12 accepted (colour error vs LOD0 1: 0.7, 2: 2.2, 3: 3.2) |
| viewer | `run_creature_review.py check` and `check_viewer.mjs`: 9 switches, 0 errors, 0 console errors |

Triangles: LOD0 12,425 + 360 (maws), LOD1 6,212 + 180, LOD2 3,091 + 90, LOD3 1,526 + 44 (the base's).
Sheets: `review/shots_sheet_a.png` (Standing four views, Walk, Bite, Hit, Death, head quarter and front),
`review/vs_maestro.png`; paint checks `review/splat_preview.png`, `review/splat_bone.png`. Viewer:
http://127.0.0.1:8912/level_generation/creatures/rob_cerberus_claude/review/viewer/

## Open

- Shape (user's choice, the base body stays): lean, hairless outline with three horns per head and a thin tail;
  Maestro's is heavy and maned with no horns.
- The fur is Meshy's rope-like banding along the old muscle layout (the masters show it too); close up the head still
  reads as fine bright strands in the viewer (three.js specular on the normal map; the engine material has
  `openyamm_specular` 0).
- Fur darkened 2026-12-11 (orchestrator): `FUR_GAIN` 0.6 -> 0.35 in `regions.py`; the 0.6 export and sheet are in
  `work/before/` (`rob_cerberus_gain060.glb`, `vs_maestro_gain060.png`). The back still reads a shade greyer than
  Maestro's under the viewer's top light.
- rob_cerberus_b/_c are copies of _a (Maestro drew one set); the draft binding uses _a for 682-684.
- The far LODs now carry the eye emission too (Hesper's far LODs had none).

## Earlier T candidate (lane L8, 2026-12-10, superseded)

Ramps on Hesper's own paint: hide ch 1 #0f0c0b and sheen ch 0 #110e0d (contrast 0.6), horns, spines and claws ch 2
#3a3431 (`body_cerberus_bone.json`, `spec_cerberus.json`, `scripts/build.sh`); golden pulse and orange maws unchanged.
