# rob_crusader: Crusader of Baa (Rise of Baa 722, lane L7)

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed MM6 Knight
(`assets_source/worlds/mm6/models/mm6_kni.glb`, sha256 1aeaa401…, equal to `mm6_kni_animfix_claude/export/`; copies in
`work/before/`, `base/`, `work/before_texpass/`). Mesh, skin, sockets, clips, sword and LODs stay the base's; one tier,
one 4K Meshy retexture on a new layout, region mask and ramps from the new paint. Skin `rob_crusader_a` (KHR variant
renamed from `kni_a`; `kni_b`, `kni_c` dropped). Maestro set `xm1063`. Masters by L1 in `references_hd/` (from
`mm6_kni_codex`), reviews in `references_hd/reviews/` (passed; notes: thigh plates lighter banded silver as Maestro's,
the plume reads as a braid, acceptable).

## State (2026-12-11): installed

Installed on the coordinator's word ("install rob_crusader", after grade round 1 was approved):
`assets_source/engine/models/rob_crusader.glb` (sha256 599a6e41…), cooked into `assets_dev`. The review viewer is
rebuilt from the engine copy (`rob_crusader_a_installed`); the composite viewer row is in
`../rise_of_baa/viewer/families.json` (check_composite: 29 families, exit 0, `../rise_of_baa/work_l7_check_composite.json`);
the draft binding is in `../rise_of_baa/bindings_draft.yml` (`# >>> L7 crusader`, scale 115.8, height 165, radius 45).
Lease `engine:rob_crusader` released.

Grade round 1 (coordinator, no Meshy): Maestro's dark gunmetal and a toned-down engraving, a visible eye slit.
- `scripts/grade_steel.py a 85 0.3 10`: metal texels (Meshy metallic, smoothstep 0.35-0.65) get a plate value from a
  masked low-pass (sigma 10 px) scaled to a median of 85 (sRGB) and the engraving as detail on top at 0.17 of its
  contrast, so the lines sit about 30 % above the plate. `scripts/value_vs_maestro.py xm1063` (mean luminance of the
  torso and legs, rows 25-95 % of the figure, Maestro's stand frames against our viewer shots): front 1.01, quarter
  0.97; side, rear and back 1.4 (the black plume covers the back; Maestro has none). Regions: cuisses gain 1.25,
  steel 1.0.
- `scripts/eye_slit.py` reads the graded paint (`rob_a_steel.png`), glow x1.4 plus orange; then emission
  (`claude_shared/emission.py --material KnightPlate_A --mask review/plan/eye_slit_a.png --color 1.0,0.35,0.05`), and
  `scripts/strip_far_emission.py` removes it from the far-LOD copies (their own UVs).
- No second far-LOD repair: `scripts/swap_lod0_maps.py` puts the new LOD0 maps and ramps into the accepted r25_12
  step, then `fix_variant_maps.py --all --param` again. All of it: `work/regrade.sh` (TARGET=85 LINES=0.3).
- Checks (`review/gates/regrade1/`): atlas 78.2 %, stretch 1.21, fragments 0.3 %; winding 0; check_viewer clean.
  LOD renders (`lod_audit_noemit/`, the same GLB without emission: lod_render.py's Workbench texture mode shows the
  emissive mask as the colour): 7.3 / 9.6 / 7.7 against LOD0 (first candidate 10.0 / 12.5 / 8.2).

## First candidate (2026-12-11)

- Lease `engine:rob_crusader` (owner rob_L7). Base lease `mm6:kni` held only for the copy.
- UVs: the base layout failed (atlas 57.8 %, stretch 2.01, fragments 8.6 %). New layout `work/uv_rob1.npz`
  (`scripts/uv.py out=uv_rob1`: PartUV, seam pass, sparrow; 115 charts): 78.2 %, stretch p90 1.21, fragments 0.3 %.
  LOD1 projected onto it by `apply.py`; LOD2/3 re-transferred after the far-LOD repair.
- AO `textures/tp_ao_2k.png` (`bake_ao.py`).
- Meshy `retexture_body_a_v1` (task 01a26408-e754-77c8-af11-1b7d713d1a57, 10 credits): returned layout equal to the
  upload (78.0 % at 4K).
- Maps: the base is metallicFactor 1 with metal in B, so `compose_tier.py` writes R = B = metal (rob.json `mr`), B at
  `b_scale` 0.5: at full metal the engraved paint read almost white-on-black under the engine's metal shading.
- Regions (`scripts/tier_regions.json`): 1 cuisses (thighs y 0.60-0.97, |x| <= 0.22, metal, saturation <= 0.35,
  linear gain 2.0: Maestro's lighter banded silver, the review note), 2 steel (all other metal, gain 1.15),
  3 plume (dark non-metal above 1.45 m). Gain = a linear factor on the ramp target (new `gain` field).
- Eye slit: Meshy lost the masters' orange glow; `scripts/eye_slit.py a 1.5 0.02` projects the front master's orange
  pixels onto the front-most helmet texels (Standing pose at 0 s, `master_projection.py` fit, 2 cm down to meet the
  mesh's slit) into `textures/rob_a_fixed.png` (1,753 texels), which `finalize_maps.py` and `tier_regions.py` take.
- Build: `scripts/build_candidate.sh a a` (regions, finalize, apply, add_tiers, export, viewer). Far LODs:
  `work/run_lod_repair.sh` (run `lod_repair_claude/work/rob_crusader_20261211_085659/`, r25_12 accepted), then
  `work/fix_maps.sh` (`fix_variant_maps.py --all --param`). Pre-repair copy `work/before/rob_crusader_pre_lodrepair.glb`.
- Gates: `gates.json` + `scripts/final_gates.sh` into `review/gates/final/` (the shared gates and the arm and hand gate
  run on the candidate and on the installed base: the motion is the base's, rows must match).
- Shots: `review/shots_sheet_a.png`, `review/shots_sheet_a_close.png`, `review/vs_maestro_a.png`; viewer
  `review/viewer/`.

## Grip check (2026-12-11, coordinator, after the devil's whip)

`scripts/grip_sheet.py review/viewer/rob_crusader_a_installed.glb review/grip/grip_zoom --span 0.16 --size 320`: every
clip at 48 fps in the hand's frame. The sword and the fingers are rigid on B_R_Hand in all ten clips (the numbers
are equal in every frame). Nothing of the handle is above the back of the hand (0 mm; the handle's surface sampled, the
back taken as the palm block and fingers 1-4). The handle runs through the
closed fingers (fingers 1-4 cover 138-172 degrees of it). The thumb is folded over the top of the index finger,
19 mm off the handle surface; the coordinator ruled that a correct hammer grip (no thumb fix; mm6_kni untouched).
Sheet: `review/grip/grip_sheet_crusader.png` (one row per clip at mid clip); `grip_zoom.png/.json` hold all of it.

## Grip fix (2026-12-11, grip lane; installed)

- Audit (`rise_of_baa/grip_audit_20261211.md`, the validated gate): the fingers close round the handle, but the thumb
  stood 1.1 cm off it (limit 0.8). The palm channel reads 3.8 cm off the handle on every frame, because of where
  this gauntlet's knuckle joints sit. The coordinator accepted that offset: by eye, the handle sits in the
  gauntlet's finger curl. He asked for the thumb alone to be closed.
- Fix `work/grip/fist_v2.glb` (`rise_of_baa/grip_audit/fixes/round2.sh`, through `solve_fix.sh crusader v2
  crusader`): `rise_of_baa/scripts/fist_solve_rob.py --fingers 0 --radius 0.0112 --grip -0.08,0.07 --keep-motion
  --thumb-min-flex 15`. The thumb alone curls over the index. The fingers and every clip's motion stay as they were.
- Gates: `grip_audit_gate.py` thumb 0.33 cm on every held frame (1.11 before). The channel offset (3.79 cm) still
  fails on 543/543 frames; that is the accepted reading. Prop in body 0 on every clip and the left arm unchanged.
  Right-hand finger stretch p99 1.55-2.15 before, 1.48-1.87 after. Sheet:
  `rise_of_baa/grip_audit/fixes/crusader_before_after.png`.
- Installed with `rise_of_baa/scripts/install_grip_fix.sh crusader` (`grip_audit/fixes/install_round3.sh`): sha256
  `6880206aadd6…` in `export/` and `assets_source/engine/models/rob_crusader.glb`. The old export is kept as
  `work/grip/rob_crusader_export_before_grip.glb`. Actor validation 1378 descriptors, 0 refused. Viewer rebuilt,
  `check_viewer` 10 switches, 0 failed; `check_composite` exit 0.

## Open

- The binding is a draft: whoever builds H3 runs --headless-validate-actor-models on it (scale 115.8 from the
  KnightPlate's 152 height) and checks the eye slit's bloom in game, by day and in a dark corridor.

## F2 and F5 installation on 2026-12-12

Installed c494a5a0 over 6880206a. Matched the hip plates to the dark steel and lowered both legs to the floor.
Rebuild with TARGET=85 LINES=0.3 bash work/regrade.sh. Keep the last grip and fall when transferring paint to the finished model. Without that step a regrade drops 30 thumb channels. All 1,740 tracks, the 8 meshes and skin bindings now match the corrected fall. No additional shared failures above the baseline of 1,156 with 83 unverified.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 10 times with no failures. Composite viewer passed. Logs in
rob_crusader_claude/work/install_batch.dQGIRUXX/.
