# Lane rob_fix_anim (fix lane for animation and grip faults, 2026-12-12)

Four faults the user reported, all fixed and installed on the orchestrator's word (the succubus install was finished on his order after the stop). Each project README has a dated
section; each install is a LEDGER line. No Meshy credits spent. All leases released.

## rob_wolf_raider: AttackMelee r7 (installed)

- The user said "not a swing". r6 aimed the blade separately on every frame, so the wrist turned the scimitar in the
  fist. r7 rebuilds the clip from key poses with the shoulder and elbow driving the arc (`ATT_MODE=swing` in
  `scripts/rider_clips_solve.py`, keys in `scripts/swing_keys.py`, build `work/build_r7.sh`).
- Installed sha256 `16782ec3…fe1a81` (export = assets_source). The scimitar is unchanged.
- `gates.json` held the scimitar's `tip` and `grip_point` in the wrong axes. They are now in the Sword node frame;
  r6's earlier blow rows were measured across the blade.
- **Open, for lane F1:** grip_audit_gate fails its new `front_cover` rule on every held frame (24.8 against 35). The
  fist belongs to the rider rig (`scripts/rider_solve.py`, baked into `work/rider_uv_v7*.blend`) and was not changed.
  r6 failed it identically.
- **Open, accepted:** AttackMelee's hand rotation step (28.8 deg per 1/48 s) and angular acceleration (27–45k deg/s²)
  are still over the shared limits, at the snap of the slash. Both are lower than r6's.
- `scripts/swing_check.py` gives the blow, contact and step numbers offline with the real scimitar mesh.

## rob_troglodyte: spear grip (installed)

- Cause: `spear_build.py` twisted the forearm and hand by −45° each, so the palm faced outward. `spear_regrip.py`
  turns the hand 180° about its finger axis (the socket turns to match) and swings the arm out 9°.
- Installed sha256 `1f4d6f554c1e133a099156715c56b250b305123ea00b19bec9dacc6d439021ca`. Grip gate: 0 of 1091 held frames fail.
- **Open:**
  - In Taunt's knee lift the claw goes 2.2 cm into the thigh on 2 frames. Swinging the arm out further didn't fix it.
  - The spike gate fails on LOD3 only (Hit at 0.625 s, 8.6 cm). The spear butt stays at least 4.7 cm from the spike on
    every LOD, so the gate's inside test on the coarse LOD3 spike looks wrong. The gate was not changed.
  - The extra wrist turn grew: AttackMelee2 29.8° (was 14.5°), Hit2 35.3° (was 17.0°).

## rob_witch v9: wand fist (installed)

- The stray finger was the middle finger, through the wand. Fix: the fist solve now runs with
  `--channel-back 2.2 --open 30 --palm-shift=-1.7`. `fist_solve_rob.py` gained these options; they are off by
  default.
- Installed sha256 `195445e8d983e7a185dec213de735d53ed2d73784e8c5cedcd6663e971abb2b6`. Grip gate: 0 of 763 frames fail.
- **Open:** in Fidget at 1.44 s the wand's upper end goes 13.5 mm into the gown at the hip (was 5 mm). The thumb-web
  spike from v8 is still there.

## rob_succubus v10: staff fist and gown clearance

- The same fist fix as the witch. `scripts/staff_clear.py` opens the staff arm 6° in Standing and Fidget and 8° in
  Walking and Running.
- Staff into the gown: Fidget 6.0 mm, Standing 0, Walking 0, Running 6.6 (before: 34 / 12 / 38 / 67).
- Export sha256 `46dc8128abb6417f16d2db642d3878086991d86d5b0899f2c054454cc3ce45e2`; the staff is unchanged.
- Installed through `scripts/install_v10.sh` at ordinary priority: winding 0; actor validation 1382, 0 refused;
  check_viewer and check_composite exit 0; Android cooked; 0 stale textures. The v7 copy is kept in
  `work/install_v10/`.
- `cook_models --verify` reports 48 problems, all other models' textures.
- **Open, accepted by the orchestrator:**
  - AttackMelee's staff goes 17.1 mm into the gown. Also not reworked: AttackRanged 13.5, Death and Dead 14.5.
  - The grip gate fails one held frame, Death 0.60 s, as the staff drops.
