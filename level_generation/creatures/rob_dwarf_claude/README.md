# rob_dwarf: Dwarf Brute / Raider / Warleader of Baa (Rise of Baa 715, 716, 717, lane L7)

## F5 and F2 installation on 2026-12-12

Installed d583aa55 over 46129376. Retouched the beard beads, knuckles and white hair. All three props now settle with the hand.
Rebuild with work/f5_rebuild.sh. Apply f5_paint.py after grade_steel.py. The solve includes all three attachments at their common socket. Final pose checks at 96 Hz in work/corpse_fix/dw9.*.json show no floor penetration, no hand or arm contact, and a 53.8 degree maximum wrist bend. All 374 other tracks, 8 meshes and the near textures match the final paint. Atlas 72.0%, stretch p90 1.2, fragments 0.6%. Shared comparison in work/dw9_shared found the same 1,622 failures and four missing hammer blow times as the baseline. Non-death animation is identical. All four levels have zero chart escapes before the visibility split (work/dw3.pre_split.uv.log). The audit of the split version still reports the separate horn, spike and cap primitives as in F4. name_lod1.py identifies the separate first reduction atlas so each variant gets its own maps. C retains white hair without stray horn tips. All 482 channels and triangle attributes checked against the horn fix before the map transfer.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 30 times with no failures. Composite viewer passed. Logs in
rob_dwarf_claude/work/install_batch.d8OWumpz/.

Earlier build notes below describe their individual revisions.

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed MM7 Dwarf
(`assets_source/worlds/mm7/models/mm7_m190.glb`; copies in `work/before/`, `base/`, `work/before_texpass/`). Mesh,
skin, horned helm, clips and LODs stay the base's; the body gets new UVs (`work/uv_rob1.npz`) and each tier its own 4K
Meshy retexture. Skins `rob_dwarf_a/_b/_c` (KHR variants renamed from `m190_a/_b/_c`). Maestro sets: A `xm1031` (715),
B `xm1032` (716), C `xm1033` (717). Masters by L1 in `references_hd/`, `references_hd/tier_b/`, `references_hd/tier_c/`;
the hammer's profile masters in `references_hd/prop_hammer/`.

## State (2026-12-11): installed

Installed on the coordinator's word ("Install rob_dwarf now: the hammer and mace as engine models, bound per tier"):

- `assets_source/engine/models/rob_dwarf.glb` (sha256 6d90e9d1…), cooked into `assets_dev`;
- `assets_source/engine/models/rob_dwarf_hammer.glb` (fb500ec0…) and `rob_dwarf_mace.glb` (41f6eccb…), engine
  models, cooked.

Review viewer rebuilt from the engine copies (`review/viewer/`, `rob_dwarf_{a,b,c}_installed`; check_viewer clean).
Composite row `dwarf` in `../rise_of_baa/viewer/families.json` (check_composite: 40 families, exit 0). Draft bindings
in `../rise_of_baa/bindings_draft.yml` (`# >>> L7 dwarf`): 715, 716, 717 with heights 131, 141, 181 and radii 48, 51,
66 from the Rise of Baa MonList. The MM7 Dwarf A row (height 70) does not match its model (1.413 m with horns at scale
104.69), so the draft scales put the model at the MonList height: 92.7, 99.8 and 132.5 (C without horns, 1.366 m).
Check them against the validator when the layer is built. Lease `engine:rob_dwarf` released.

Per tier, on node Sword: A the hammer, B the mace, C the base axe `worlds/mm7/models/mm7_m190_axe.glb`. Grip audit
2026-12-11 (`../rise_of_baa/grip_audit_20261211.md`, rows 19-21): PASS on all three.

How it was made:

- Meshy `retexture_body_{a,b,c}_v1` (10 credits each) on `texturing/uv_rob1_body_upload.glb`.
- Paint fixes on the 4K paint before the single downsample: `scripts/helmet_fix.py` (the smooth steel dome had a
  mail-like weave; the coif's mail was hard black and white), `scripts/decal_masters.py` (the chest griffin Meshy left
  out on A and B, and A's sash red smeared over the quilting, projected back from the masters).
- `compose_tier.py`, `grade_steel.py`; value against Maestro (`value_vs_maestro.py`) A 0.91, B 0.94, C 0.99
  (Maestro/ours).
- Far LODs: `lod_repair_claude` r25_12 accepted, then `swap_lod0_maps.py` and `fix_variant_maps.py --all`.
- Horns on C: `scripts/hide_horns_c.py`. The base's two horns are separate LOD0 pieces (about 210 triangles each);
  every primitive is split into body and horns, and the horn primitive maps tier C to `Dwarf_Hidden` (alpha 0, MASK).
  Far LODs follow the nearest LOD0 vertex. `work/rob_dwarf_horned.glb` → `work/rob_dwarf_hornsplit.glb` → export.
- Hammer: `scripts/build_hammer.py` (Blender, from L1's profile masters; no Meshy), `prop_atlas.py`, `prop_lods.py`.
  512 / 306 / 171 / 93 triangles.
- Mace (coordinator: a Blender variant of the hammer): `scripts/build_mace.py` with the hammer's haft, rings, butt
  spike and grip origin; a ball head with six flanges (outer edges chamfered, 7 mm) and seven spikes, the leather wrap
  up the haft. 512 / 306 / 171 / 93 triangles; the box-flange version is `work/prop/rob_dwarf_mace_boxflanges.glb`.
- Gates (`review/gates/final/`, `scripts/final_gates.sh`, `work/regates_horns.sh`): winding 0; texture quality 72.0 %
  / stretch p90 1.2 / fragments 0.6 %; reduction_uv clean; shared gates equal to the base but for weight-sum rows on
  the new horn primitive (pass); check_viewer clean. Grip sheets `review/grip/grip_{a,b,c}.png`.

Triangles: LOD0 8,535, LOD1 4,449, LOD2 2,130, LOD3 1,064. Meshy: 30 credits.

## Audit fix F4 (2026-12-12): tier C's helmet spike

The close-up audit (`../rise_of_baa/audit_20261212/dwarf/REVIEW.md` row 1, blocker) found the helmet's top spike still
drawn on C's white-hair dome. The spike is not a separate piece: it is the apex of the helmet's own surface, so hiding
it opens a hole. `scripts/hide_spike_c.py` (run after `hide_horns_c.py`, on its output) hides it on tier C and closes
the dome with a cap only tier C draws:

- Spike: the LOD0 vertices within 3 edge rings of the helmet apex (cone, gold collar and the bead where it meets the
  dome: 37 welded vertices, 89 triangles); far LODs and shadow meshes by the nearest LOD0 vertex. The spike primitive
  keeps A and B's materials and maps C to `Dwarf_Hidden`.
- Cap: a primitive of its own vertices over the hole's rim (LOD0 17 rim vertices, 3 interior rings on a sphere fitted
  to the dome round the spike, R 0.112 m, rms 3.3 mm; 69 vertices, 119 triangles), weights and normals from the rim
  (all on `B_Head`), wound opposite to the dome along every rim edge. It maps C to C's material and A, B and the
  default to `Dwarf_Hidden`. Every LOD and shadow mesh gets one.
- Paint: the cap's own UV chart in free atlas space (LOD0 at 0.70 of the dome's texel density: the largest free disk
  of the 2K atlas; LOD1 0.77, LOD2 0.63, LOD3 0.67), painted in every map of tier C at that LOD by mirroring the dome
  across the rim (a cap point at radius rho reads the dome at R + 0.35 (R - rho)), from the dome's outer surface
  only (the scalp under the hole is skipped) and only its hair (samples more saturated than the rim band's hair or
  darker than its 5th percentile, the horn socket plates, are skipped). The hair runs on into a crown whorl. LOD1's
  maps are the shared ones, but the cap's texels are free texels nobody else reads.

Order: `work/rob_dwarf_hornsplit.glb` → `hide_spike_c.py` → `work/rob_dwarf_spikecap.glb` = `export/rob_dwarf.glb`
(the installed export before it: `work/rob_dwarf_export_before_f4.glb`). The far LODs need no new LOD repair: the
step runs after it and edits every LOD itself. A lane that rebuilds the body runs `hide_horns_c.py` then
`hide_spike_c.py`. Report `work/spikecap_report.json`; proof `../rise_of_baa/audit_20261212/dwarf/fix_f4/`
(audit head, body and motion panels before/after; crown shots from above, the audit has none).

Gates (`scripts/final_gates.sh`, log `work/final_gates_f4.log`; the installed version's logs kept in
`review/gates/final_pre_f4/`): winding 0; texture quality as before (body atlas 72.0 %, stretch p90 1.2; the cap's
chart is the 0.1 % `Dwarf_Hidden` group); shared gates against the pre-F4 candidate (`work/gates_vs_pre_f4.txt`):
FAIL 1622 = 1622, the 16 differing rows are the new primitives' weight sums (PASS); check_viewer clean. The
reduction UV audit lists the spike and cap faces of LOD1-3 as escaping (their own primitives, as the horns' split
already did before F4); no other face escapes that did not before. Export sha256 46129376000d499e...

Installed 2026-12-12 on the coordinator's word ("Dwarf C accepted ... Install"): `scripts/install_f4.sh` (logs
`work/install_f4/`): `tools/install_model.py --engine` (source `assets_source/engine/models/rob_dwarf.glb` = export
46129376..., cook sidecar kept, runtime `assets_dev/engine/models/rob_dwarf.glb` 1f1c051c...); actor-model validation
1382 descriptors on 420 models, 0 refused; review viewer rebuilt from the engine copy (check_viewer 30 switches, 0
failed); check_composite exit 0; Android cook. `cook_models.py --verify` then listed the replaced version's 17 cooked
textures (desktop and Android, the same 17 keys) as unreferenced: removed, list in
`work/install_f4/stale_dwarf_textures.txt`. The other problems it lists belong to other sessions' models.

## Audit F5 (2026-12-12, stopped before gates): paint, region masks, ramps

Built, not gated or installed: `export/rob_dwarf.glb` 8b03ab93...; the installed F4 export and every file it came from
are kept in `work/before_f5/`. Fixes audit rows 2-6:

- C: the cloth region, copied from A, caught hand and knee skin, so its red ramp bled onto skin.
- B: the kilt and leather regions caught the hands. The pale web came from unmasked chart-border texels and from eye
  whites pulling the skin ramp pale.
- A: the bead band was flat skin-ramped paint; it is repainted as red beads from the master.
- C: the brim front and the socket plates are repainted from the dome hair.

The regions now drop texels weighted to the hand, finger and arm bones (`exclude_bones` in `tier_regions.json`) or
inside given masks (`exclude_masks`); the masks are padded into the gutter ring. `scripts/f5_paint.py` turns
`rob_<t>_steel.png` into `rob_<t>_fixed.png` (plus C's fixed normal, metal-rough and metallic maps), and
`tier_regions.py` and `finalize_maps.py` read these.

Rebuild order: `grade_steel` → `f5_paint` → `build_candidate.sh` → `swap_lod0_maps` → `fix_variant_maps --all` →
`hide_horns_c` → `hide_spike_c` (`work/f5_rebuild.sh`). `glb_diff` against the F4 export shows only the region ramps
changed, and `lod_check` is unchanged. `final_gates.sh` has not run yet. Next steps:
`../rise_of_baa/handoff_20261212/F5b.md`. The paint fixes listed under "How it was made" (`helmet_fix.py`,
`decal_masters.py`) appear to be soldier copies that were never run for the dwarf.

## Scripts (`scripts/`)

The lane's shared R-route scripts (compose_tier, grade_steel, tier_regions, finalize_maps, apply, add_tiers,
viewer_rob, tier_shots, value_vs_maestro, swap_lod0_maps, final_gates, grip_sheet) and this family's own:
`helmet_fix.py`, `decal_masters.py`, `hide_horns_c.py`, `build_hammer.py`, `build_mace.py`, `prop_atlas.py`,
`prop_lods.py`. Work scripts: `work/regates_horns.sh`, `work/horn_parts.py`, `work/binding.py`, `work/family_row.py`,
`work/model_height.py`.
