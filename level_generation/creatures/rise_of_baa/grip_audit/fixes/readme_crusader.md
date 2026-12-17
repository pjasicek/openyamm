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
