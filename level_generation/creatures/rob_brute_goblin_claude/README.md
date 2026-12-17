# rob_brute_goblin: Brute / Raider Goblin of Baa (Rise of Baa 796, 797, lane L7)

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed MM7 Goblin
(`assets_source/worlds/mm7/models/mm7_m246.glb`; copies in `work/before/`, `base/`, `work/before_texpass/`). Mesh,
skin, clips and LODs stay the base's; the body gets new UVs and each tier its own 4K Meshy retexture. Skins
`rob_brute_goblin_a/_b` (KHR variants renamed from `m246_a/_b`). Maestro sets: A `xm1073` (796), B `xm1074` (797).
Masters by L1 in `references_hd/`, `references_hd/tier_b/`; the flail's profile masters in `references_hd/prop_flail/`.

## State (2026-12-11): installed

Installed on the coordinator's word ("install rob_brute_goblin"):

- `assets_source/engine/models/rob_brute_goblin.glb` (sha256 deea339f…), cooked into `assets_dev`;
- `assets_source/engine/models/rob_brute_goblin_flail.glb` (28f38305…), the flail's handle, engine model, cooked.

Review viewer rebuilt from the engine copies (`review/viewer/`, `rob_brute_goblin_{a,b}_installed`; check_viewer
clean). Composite row `brute_goblin` in `../rise_of_baa/viewer/families.json` (check_composite: 50 families, exit 0).
Draft bindings in `../rise_of_baa/bindings_draft.yml` (`# >>> L7 brute_goblin`): 796 and 797, MonList height 170 and
radius 60 (as the MM7 Goblin A row), so the base's scale 110.0 stays. Lease `engine:rob_brute_goblin` released.

The flail: the handle is the attachment on node Sword; the chain and the ball are in the body, skinned to four joints
under Sword (Flail_1, Flail_2, Flail_3, Flail_Ball) and keyed in every clip, so the engine needs nothing new.

How it was made:

- Meshy `retexture_body_{a,b}_v1` (10 credits each); `compose_tier.py`, `tier_regions.py`, `finalize_maps.py`; far
  LODs from `lod_repair_claude`, `swap_lod0_maps.py`, `fix_variant_maps.py`.
- Flail (no Meshy): `scripts/build_flail.py` (Blender, from L1's profile masters: handle, three links, spiked ball),
  `prop_atlas.py`, `prop_lods.py` (handle 400 / 240 / 140 / 80 triangles), `flail_tex.py`. `scripts/flail_build.sh`
  grafts the chain (`flail_graft.py`: links and the full ball on LOD0 and LOD1, a 20-triangle ball on LOD2 and LOD3,
  shadow meshes the low ball) and keys it (`flail_keys.py`): a chain simulation per clip at 384 Hz keyed at 48 fps,
  with gravity, drag, body capsules and the skin as colliders, the floor, a 110 degree fold limit, the first link
  within 85 degrees of the handle and hung 1.5 cm off the cap, the ball pulled into line for the Attack's contact
  (1.1 s); loops crossfaded into their first frame with the joints' roll spread over the clip (seam 0 degrees).
- Grip: the right fist solved round the haft (`work/grip/solve_g3.sh`, g3a), the arm kept clear of the body in Attack
  and Death (g5), then `restore_rest.py` (rob_druid_claude/work/spearfix): the solve had written the fist pose into the
  finger nodes' default rotations, which Blender's import takes as the rest, so the defaults are the base's again.
- Gates (`review/gates/final/`, `work/grip/gates_g7.sh`): winding 0 (body and handle); texture quality atlas 71.4 % /
  stretch p90 1.23 / fragments 0.1 %; reduction_uv clean; shared gates against the base: 9 rows FAIL→PASS (Attack prop
  and arm_body R, Death arm_body R), 8 new weight-sum rows on the chain (pass), material 8 only on the base (three
  skins to our two), and 7 Hit L rows PASS→FAIL that are sampling only: the swinging chain makes the gate add 48 Hz
  frames in Hit (25 samples to the base's 20), and the base's body at those times has the same depths (floor 2.54 mm
  at 0.021 s, `work/grip/low_cmp.py`); accepted by the coordinator. Grip audit PASS (`../rise_of_baa/grip_audit/runs/
  goblin_flail`); grip sheet `review/grip/g7/` (same fist as g3a). Flail sheets `review/flail_attack_{right,quarter}.png`,
  `review/flail_moves.png`, `review/flail_dead.png` (the ball rests on his chest in Dead).

Triangles: LOD0 9,003 with the chain (8,715 without), LOD1 4,701, LOD2 2,157, LOD3 1,088. Meshy: 20 credits.

## Scripts (`scripts/`)

The lane's shared R-route scripts (compose_tier, grade_steel, tier_regions, finalize_maps, apply, add_tiers,
viewer_rob, tier_shots, value_vs_maestro, swap_lod0_maps, final_gates, grip_sheet) and the flail's: `build_flail.py`,
`prop_atlas.py`, `prop_lods.py`, `flail_tex.py`, `flail_graft.py`, `flail_keys.py`, `flail_build.sh`. Work scripts in
`work/grip/` (gates_g7.sh, shots_g7.sh, dead_shots.sh, low_cmp.py, clip_ranges.py, dead_probe.py, ball_support.py),
`work/binding.py`, `work/family_row.py`.

## Tighter fist (2026-12-12, F1, included in the combined installation)

- Audit row 1 (`rise_of_baa/audit_20261212/brute_goblin/REVIEW.md`): a loose hook on the haft; from the palm side the
  haft lay across open fingers. The grip gate had passed it (wraps 116-159 deg); under its new front-cover limit (35 %,
  lane F1) the installed fist fails: 32.6 % (`audit_20261212/brute_goblin/fix_F1/gates/grip_installed_new_limits.txt`).
- Fix (`audit_20261212/fix_f1/goblin_solve.sh f1a --place --wrap --pack`): `fist_solve_rob.py` on the export with the
  g3 settings plus `--place` (the haft 0.26 cm toward the knuckles, palm clearance 0.05 cm), the fingers one constant
  pose in every clip as before, then `restore_rest.py` (joint defaults back to the base's). `export/rob_brute_goblin.glb`
  sha256 `c7f30976bc92…`; the previous export kept as `work/grip_f1/rob_brute_goblin_export_before_f1.glb`. Tried and
  dropped: `--wrap-target 200` (front 37.4), `--enclose` (sink 0.94 fails), a deeper channel (front 26.8).
- Gates: grip gate held frames 0/706 (front cover 32.6 -> 38.4, wraps 157/131/140/114, sink 0.36); arm and hand gate
  as before (right finger stretch p99 1.44-1.50, before 1.42-1.46); prop in body as before (pre-existing handle
  contacts: Running head 4.54 -> 5.32 cm at 0.083 s, Walking thigh 3.01 -> 3.27, Jog 3.53 -> 1.27, Death 5.86 -> 5.80).
  Mesh, UVs, LODs and the chain keys unchanged. Proof: `rise_of_baa/audit_20261212/brute_goblin/fix_F1/`.

## F1, F2 and F5 installation on 2026-12-12

Installed 0470fb64 over deea339f. Tighter grip, lowered shoulders and hips, bare hands on A and ivory tusks on B.
From work/corpse_fix/rob_brute_goblin_pre_corpse.glb (F1), run scripts/corpse_fix.sh, then work/paint_audit.sh with its output and work/paint_far.sh. The final file is work/paint_far.glb. Front coverage 38.4%, all 706 held frames pass. After redoing the chain simulation the low end is 2.74 cm up. No contact with either hand in Dead. During Death the right hand still passes into the body by up to 2.6 cm (6 frames above 1 cm, previously 22). Shared failures fell from 1,645 to 1,636 with 4 unverified. The paint pass preserves all 1,750 tracks, 8 meshes and skin bindings. The normal sidecar is included.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 20 times with no failures. Composite viewer passed. Logs in
rob_archdevil_claude/work/install_batch.Tzk4CyLc/.
