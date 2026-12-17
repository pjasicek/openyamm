# rob_troll: Brute / Berserker / Bonebreaker Troll (Rise of Baa 742-744, lane L9)

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed MM7/MM8 Troll
(`assets_source/worlds/mm7/models/mm7_m461.glb`, sha256 dec13f0a…, equal to `mm7_m461_animfix_claude/export/`; copies
in `work/before/`, `base/`, `work/before_texpass/`; `scripts/copy_base.sh`). Mesh, skin, sockets, clips and LOD0/LOD1
geometry stay the base's. One new body layout; each tier its own 4K Meshy paint, region mask and ramps from the new
paint. Skins `rob_troll_a/_b/_c` (KHR variants renamed from `m461_a/_b/_c`). Maestro sets: A `xm1250` (742), B `xm1251`
(743), C `xm1252` (744). Masters by L1 (`references_hd/`, `tier_b/`, `tier_c/`; reviews r1-r3 passed).

## State (2026-12-11): installed

Installed 2026-12-11 (coordinator: "install rob_troll") with `rise_of_baa/scripts/l9_install.sh`: `tools/install_model.py export/rob_troll.glb --engine` → `assets_source/engine/models/rob_troll.glb` (sha256 d1fdf7e6f68925838b6808e514682d174a2f888df092fc71dffa3f4c521630d9, equal to the gated export; `review/gates/final/install_sha256.txt`), runtime copy in `assets_dev/engine/models/`. Grip gate on the club (`rob_crusader_claude/scripts/grip_sheet.py`, `review/grip/grip_club.png/.json`): 0 mm over the back of the hand in every clip, handle on the palm side (channel 24-26 mm). The viewer is rebuilt from the engine copy (`review/viewer/rob_troll_<t>_installed.glb`, check_viewer passed, `review/gates/final/check_viewer_installed.log`); composite row published (`work/row.json`, check_composite.mjs: every family ready). Draft binding: `rise_of_baa/bindings_draft.yml` block "L9 troll" (the base's scale, clips, events and prop; MonList height and radius equal the base's). Lease released.

Before the install:

- Lease `engine:rob_troll` (owner rob_L9). The base lease `mm7:m461` was held only for the copy.
- UVs: the base atlas failed the gate (56.4 %, `review/uv_base/quality.json`): new layout `work/uv_rob1.npz`
  (`texpass.json`, `scripts/uv.py`: PartUV, seam pass, sparrow; head ×1.8 by B_Head weight, hands ×1.3):
  atlas 75.1 %, stretch p90 1.24, fragments 1.4 %, 155 islands. Upload `texturing/uv_rob1_body_upload.glb` (7,598
  triangles). AO `textures/tp_ao_2k.png` (`bake_ao.py`).
- No 1K head set on this base (the face is in the body atlas, head/body density 1.69 on the new layout), so no head job.
- Master edits before the upload (`scripts/prep_masters.py` zeroes RGB under alpha < 16 on every view):
  - B: the gold rope belt repainted as riveted bronze plates (`scripts/belt_plates.py` → `work/masters_b_belt/`,
    sheets `review/masters_prep/belt_*.png`);
  - C: the skull belt's 15-19 px overhang past the hips cut to the base outline (`scripts/clip_waist.py` →
    `work/masters_c_clip/`, from L1's 08:48 haze-cleared 01/02; `review/masters_prep/waist_c.png`).
- Meshy (10 credits each, balance 8022 before): `retexture_body_a_v1` 01a2641c-9afb-7037-bc07-9da68d5b20e2,
  `retexture_body_b_v1` 01a2641c-b5e0-7266-a847-45a8a043258a, `retexture_body_c_v1`
  01a2641c-cc5a-73b2-9779-ba2048720d56; all succeeded first time.
- Compose (`compose_tier.py`): colour 4K → 2K once, gentle grade (fine 1.0, local 0.3, AO 0.5, contrast 1.06,
  saturation 1.15), then `value_gain` A 0.69, B 0.72, C 0.79 (orchestrator, L7's lesson: torso and legs to Maestro's
  value; `scripts/value_vs_maestro.py` ratio 0.68/0.71/0.78 before, 0.98/0.98/0.99 after). New in this copy: `rob.json` `dark_floor` 0.85 keeps near-black paint (raw luminance < 40) at
  ≥ 0.85 of the raw colour, because the grade crushed B's and C's black dreadlocks to 0 (no strand detail left).
- Regions (`scripts/tier_regions.json`, from the new paint): A hair (matched to the masters' red-brown), skin, blue
  spots, leopard pelt; B hair (masters), skin, violet stripes, black loincloth; C hair (masters), tiger pelt, skull
  belt, skin.
- Far LODs: `work/run_lod_repair.sh` (lod_repair run `rob_troll_20261211_092257`, r25_12 accepted, not worse than
  the base), then `fix_variant_maps.py --all` → `work/rob_troll_lodfix.glb`. Pre-repair copy
  `work/before/rob_troll_abc_pre_lodrepair.glb`. `work/final_gates.sh` copies it to the export, rebuilds the viewer and
  runs every gate into `review/gates/final/`.
- Club: the base's meaty bone club matches Maestro's (`review/masters_prep/club_vs_maestro.png`); shipped unchanged
  as an engine copy `export/rob_troll_club.glb` (attaches to node `Club` as the base binding).

## Gates (`review/gates/final/`, export sha256 in `sha256.txt`)

| Gate | Result |
|---|---|
| texture_quality LOD0 | atlas 75.1 %, stretch p90 1.24, fragments 1.4 % (base 56.4 %); LOD2 39.3 %, LOD3 30.1 % (own far maps) |
| winding | 0 inverted closed parts (body and club) |
| lod_check | LOD1 mean 2.8 p95 13.4; LOD2 6.5 / 32.6; LOD3 8.5 / 42.4 |
| reduction_uv_audit | LOD0 0 escaping; LOD1 210 (projected onto the new layout; the base's own LOD1 has 121), far LODs 0 |
| lod repair | r25_12 accepted, not worse than the base (outline/colour LOD1 0.5/7.4, LOD2 3.2/9.9, LOD3 6.1/8.9) |
| shared gates | 739 FAIL rows against the base's 740 (same clips and rig; the base carries them) |
| check_viewer | 30 switches, 0 failed, no console errors |

 The arm and hand gate equals the base's (no contacts in any clip; `review/gates/arm_hand_base.log`
against `arm_hand_cand.log`). The shared gates are compared base against candidate (`review/gates/base/` has the
base's own rows: the base's clips carry the same FAIL rows, the R changes no geometry, rig or clip).

## Review

Viewer `review/viewer/` (http://127.0.0.1:8912/level_generation/creatures/rob_troll_claude/review/viewer/). Shots
`review/shots_sheet_{a,b,c}.png`, close-ups `review/shots_sheet_{a,b,c}_close.png`, Maestro comparison
`review/vs_maestro_{a,b,c}.png` (`tier_shots.sh`, `vs_maestro.py`).

Open: B's bronze plates read as a thin band on this mesh (the base has no belt geometry; Maestro's B wears a wide
bronze plate skirt); C's skulls show as a thin band at the back only.

## Grip fix (2026-12-11, grip lane; installed)

- Audit (`rise_of_baa/grip_audit_20261211.md`): the club sat in the right fist, but the thumb stood up to 1.9 cm off
  it and the index was lifted 0.9 cm (held frames 568/568 failing on thumb and index wrap).
- Fix `work/grip/fist_v3.glb` (`rise_of_baa/grip_audit/fixes/round2.sh`): `fist_solve_rob.py --fingers 0,1
  --near-hand 0.06 --radius 0.0258 --grip -0.04,0.04 --wrap --keep-motion --thumb-min-flex 15`: thumb and index
  only, curled round the grip; the other fingers and every clip's motion as they were.
- Gates: `grip_audit_gate.py` held frames 0/568 failing; prop in body unchanged (Run 4.1 cm into the loincloth at
  0.49 s, as before); arm and hand gate unchanged but the right-hand finger stretch (p99 1.38 to 1.36). Sheets:
  `rise_of_baa/grip_audit/fixes/troll_before_sheet.png`, `troll_after_sheet.png`, `troll_before_after.png`.
- Installed with `rise_of_baa/scripts/install_grip_fix.sh troll`: sha256 `575dc6fd6c72…` in `export/` and
  `assets_source/engine/models/rob_troll.glb`; old export kept as `work/grip/rob_troll_export_before_grip.glb`.
  The first validation run aborted at start-up (exit 134, `free(): invalid pointer`: the shared game binary was being
  relinked by another session); resumed at the validation (`install_resume.log`): actor validation 1378 descriptors,
  0 refused; viewer rebuilt, `check_viewer` 30 switches 0 failed; `check_composite` exit 0.

## Audit F5 (2026-12-12, paint lane)

Close-up audit rows (`rise_of_baa/audit_20261212/troll/REVIEW.md` rows 1 and 2):

- C hair crest brown: tier C's hair ramp took its master sample from rows 0.05-0.22 at value up to 0.45, which also
  caught the brown face skin, so luminance matching sent most hair texels to brown. `tier_regions.json` c/hair:
  `master_val` [0, 0.27] (dreadlocks only) and `islands` (every detached hair card whole, by geometry:
  `texlib.detached_islands`, components above y 1.0 with median value <= 0.12). `scripts/paint_fixes.py c` recolours
  the brown skin patches Meshy painted on the crest cards to the cards' own black paint (luminance-quantile matching,
  soft by value), so the ramp range is 0.001-0.029 again and keeps the strand speckle.
- A nose tip cream: the tan nose paint (hue ~43) fell into A's hair region (y >= 1.28, hue 0-48) and its ramp's top
  stop is cream. `scripts/paint_fixes.py a` recolours it to the surrounding green skin (luminance-quantile matching,
  soft by distance from the tip and by hue); it then joins the skin region by its colour.
- `tier_regions.py` and `finalize_maps.py` read `textures/rob_<t>_fixed.png` (paint_fixes output, gutter re-padded).
  Build: `work/f5_build.sh` (paint fixes, regions, final maps, then `scripts/swap_tier_maps.py` puts A's and C's new
  base colour, mask and ramps on the installed export so the repaired far LODs and the grip lane's fist_v3 clips stay
  byte-identical, `fix_variant_maps.py --all` with run 094127's param GLB, then `l9_final.sh` SKIP_REPAIR=1 gates).
  Backups in `work/before_f5/`.
- Export sha256 `754052f0e3d083296b5959858642cc37f747d9a6adbe72287a4c918500c2799b`. Gates equal to before:
  texture_quality LOD0 75.1 % / stretch 1.24 / fragments 1.4 %, LOD2 39.3 %, LOD3 30.1 %; winding 0; lod_check
  unchanged; reduction_uv LOD1 210 (as before); arm and hand as the grip fix; shared gates 739 FAIL vs base 740;
  check_viewer 30 switches, 0 failed. Proof sheets `rise_of_baa/audit_20261212/troll/fix_F5/`.

## F5 installation on 2026-12-12

Installed 754052f0 over 575dc6fd. The tier C crest is black and the tier A nose follows the green skin.
Rebuild with work/f5_build.sh over work/before_f5/. The review model includes the club on all three tiers.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 30 times with no failures. Composite viewer passed. Logs in
rob_troll_claude/work/install_batch.8WU8M5j4/.
