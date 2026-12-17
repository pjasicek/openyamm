## Grip fix (2026-12-11, grip lane; installed)

- Audit (`rise_of_baa/grip_audit_20261211.md`): a loose fist round the flamberge, the same rig and prop as the fallen
  angel. The fingers stood 0.7-0.9 cm off the grip (wraps 137/126/137/117 deg against 150) and the thumb 0.9 cm off
  it, on all 581 held frames.
- Fix `work/grip/fist_v2.glb` (`rise_of_baa/grip_audit/fixes/round2.sh`, through `solve_fix.sh corrupted_angel v2
  corrupted_angel`): `rise_of_baa/scripts/fist_solve_rob.py --radius 0.0108 --grip -0.07,0.07 --wrap --pack
  --keep-motion --thumb-min-flex 15`. The fingers close round the grip, keyed to its radius, and the thumb curls over
  the index. Every clip's motion is kept.
- Gates: `grip_audit_gate.py` held frames 0/581 failing (wraps 158/141/222/149 deg, thumb 0.05-0.09 cm). Prop in
  body and the left arm unchanged. Right-hand finger stretch p99 1.44-2.96 before, 1.01-1.17 after. Sheet:
  `rise_of_baa/grip_audit/fixes/corrupted_angel_before_after.png`.
- Installed with `rise_of_baa/scripts/install_grip_fix.sh corrupted_angel` (`grip_audit/fixes/install_round3.sh`), under
  rob_L8's lease: sha256 `4a853269b7bf…` in `export/` and `assets_source/engine/models/rob_corrupted_angel.glb`. The
  old export is kept as `work/grip/rob_corrupted_angel_export_before_grip.glb`. Actor validation 1378 descriptors,
  0 refused. Viewer rebuilt, `check_viewer` 7 switches, 0 failed; `check_composite` exit 0.
