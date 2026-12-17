# rob_plate_woman: Veteran / Zealot / Executioner of Baa (Rise of Baa 718, 719, 723, lane L7)

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed MM7 Fighter Plate
(`assets_source/worlds/mm7/models/mm7_m230.glb`, sha256 add4d66a…; copies in `work/before/`, `base/`,
`work/before_texpass/`). Mesh, skin, sockets, clips and LODs stay the base's; the body gets new UVs (`work/uv_rob1.npz`,
`scripts/uv.py out=uv_rob1`) and each tier its own 4K Meshy retexture, with a region mask and ramps from the new paint
on top. Skins `rob_plate_woman_a/_b/_c` (KHR variants renamed from `m230_a/_b/_c`). Maestro sets: A `xm1055` (718),
B `xm1056` (719), C `xm1057` (723). Masters by L1 in `references_hd/`, `references_hd/tier_b/`,
`references_hd/tier_c/` (see `references_hd/TIERS.md`).

## State (2026-12-11): installed

Installed on the coordinator's word ("install rob_plate_woman"): `assets_source/engine/models/rob_plate_woman.glb`
(sha256 1832cc1d…), cooked into `assets_dev`. Review viewer rebuilt from the engine copy
(`rob_plate_woman_{a,b,c}_installed`); composite row `plate_woman` in `../rise_of_baa/viewer/families.json`
(check_composite: 34 families, exit 0); draft bindings in `../rise_of_baa/bindings_draft.yml`
(`# >>> L7 plate_woman`: 718, 719, 723 at scale 90.2, height 142, radius 43 from the Rise of Baa MonList; the base
Fighter Plate A is height 165 at scale 104.8). Lease `engine:rob_plate_woman` released.

Base-shape departures (coordinator, the base's own; matching Maestro would need a new model):
- mm7_m230 is a bulky full-plate figure; Maestro's three are slim and feminine.
- The Zealot (B) has an open helm and a blue plume; Maestro's Zealot is bareheaded with long hair. Her hair at the
  face opening is painted Maestro's grey-silver.
- Every tier has the base's crest plume.
- The Executioner (C) has no spiked pauldrons.
- All three carry the base sword `mm7_m230_sword.glb`.

How it was made:
- Meshy `retexture_body_{a,b,c}_v1` (10 credits each) on `texturing/uv_rob1_body_upload.glb`.
- `compose_tier.py`, then `grade_steel.py a 60 1.0 10`, `b 60 1.0 10`, `c 85 1.0 10` (copied to `rob_<t>_fixed.png`):
  value against Maestro (`value_vs_maestro.py`) A 0.92, B 1.03, C 1.02 (Maestro/ours).
- Faces (A and B): `scripts/face_smudge.py a 0.42 3` and `face_smudge.py b` fill Meshy's dark round smudges beside the
  eyes (blobs of darker skin within |x| < 0.045 m, y 1.385-1.44 m; nearest light skin texel, then a soft blend).
  `scripts/face_layers.py a|b`: the base's face opening holds two face sheets 1 mm apart that Meshy painted a little
  differently (thin rings like spectacles where they cross); the front sheet's paint is copied onto the other by the
  nearest 3D point. Order: smudge, then layers.
- Regions (`scripts/tier_regions.json`): steel (identity) on every tier; B adds the hair at the face opening
  (`target: silver`, grey-silver from the texel's value, `scripts/tier_regions.py`).
- Far LODs: `lod_repair_claude` run `rob_plate_woman_20261211_112444`, r25_12 accepted (LOD2/3 pass; LOD3 mean/p95
  8.5/10.4 against the base's 7.8/10.1); the final paint went into that step by `scripts/swap_lod0_maps.py`, then
  `fix_variant_maps.py --all` (`work/rebuild_lodkept.sh`).
- Gates (`review/gates/final/`, `scripts/final_gates.sh`, `gates.json`): winding 0; texture quality 73.3 % / stretch
  p90 1.2 / fragments 0 %; reduction_uv LOD1 286 escaping; arm and hand gate identical to the base; shared gates equal
  to the base but for 8 rows (3 better arm stretch, 5 grip penetration 3-5 mm on the far shadow mesh shadow3);
  grip gate (`scripts/grip_sheet.py`, `review/grip/grip_a.png`): 0 mm over the back of the hand in every clip, fingers
  111-160 degrees, the thumb along the side as the base; check_viewer clean.

Triangles: LOD0 7,492, LOD1 3,745, LOD2 1,873, LOD3 933. Meshy: 30 credits.

## Scripts (`scripts/`)

The lane's shared R-route scripts (compose_tier, grade_steel, tier_regions, finalize_maps, apply, add_tiers,
viewer_rob, tier_shots, value_vs_maestro, swap_lod0_maps, final_gates, grip_sheet) and this family's own:
`face_smudge.py`, `face_layers.py`. Work scripts: `work/round4.sh` (build, regions, shots, values),
`work/run_lod_repair.sh`, `work/rebuild_lodkept.sh`, `work/finish.sh`, `work/binding.py`, `work/family_row.py`.
