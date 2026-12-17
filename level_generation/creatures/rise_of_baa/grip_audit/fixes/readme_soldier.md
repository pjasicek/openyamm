## Left-hand support fix (2026-12-11, grip lane; installed as v3)

- Audit (`rise_of_baa/grip_audit_20261211.md`): the right-hand grips passed, but the left hand met the haft open. In
  Attack and Attack2 the haft ran over the back of the open fingers. In AttackThrust the hand's own place lay inside
  the glaive's blade and hook.
- Solver `rise_of_baa/scripts/support_hand_rob.py` (docstring has the method):
  - It finds the windows where the left hand reaches the haft.
  - It places the palm channel on the shaft axis by arm IK. The main hand and the prop stay where they were.
  - It closes a fist keyed to the haft radius, with the thumb over the index. The fist is eased in and out.
  - It keeps the free frames clear of the prop surface, sampled every 3 mm.
  - Only the left arm's and fingers' rotation keys in these three clips change; everything else keeps its keys.
- Run `rise_of_baa/grip_audit/fixes/soldier_work/run_v31.sh` (`solve.sh v31`: one pass per clip, Attack2, AttackThrust
  with both props, then Attack). Output `soldier_work/run_v31.out`.
- AttackThrust: the wrist moves 8 cm down and off the glaive's head between 0.13 and 0.66 s, eased in and out over
  0.06 s (`--nudge 0.13,0.66,0.06,-0.04,0.034 --vector-spread`). `nudge_search.py` found no shorter move that clears
  both blade and hook. The glaive tiers (B, C) never play AttackThrust in game; their clip overrides map every attack
  to Attack. Tier A's spear plays it. The review viewer shows the clip with both props.
- Gates:

  | Check | Result |
  |---|---|
  | Support rule (`offhand_verdict.py`): lock frames pass the audit gate, in and out frames have no back or sink | spear PASS (lock 0/6, in/out 0/3); glaive PASS (lock 0/21, in/out 0/5) |
  | Right-hand grips (`grip_audit_gate.py`) | PASS on both props |
  | Free frames touching the prop (`touch_audit.py`: within 3 mm of the surface, or over 8 mm into the shaft core) | AttackThrust 0 with either prop (nearest 1.29 cm spear, 1.45 cm glaive); Attack 0 |
  | Arm and hand gate, left forearm in AttackThrust | 3.9 cm before, 0.0 after |
  | Arm and hand gate, Attack and Attack2 | equal to v23, the version the coordinator read by eye |

- Residuals:
  - Attack2 0.312 s is one release frame, with the hand still on the haft and opening. The left thumb tip is
    1.1-1.3 cm into the shaft there (since v23).
  - The audit gate's "sink" in the glaive's AttackThrust (2.5-3.3 cm at 0.208-0.604 s) is not real contact. Its
    local shaft slab takes in the blade; the hand's surface distance there is at least 1.45 cm.
  - `prop_body_rob.py`'s AttackThrust rows (spear 2.31 cm at the left hand, glaive 4.62 cm at the left thumb;
    before 4.72 / 4.64) come from its nearest-normal inside test on the open hand. The surface distance shows no
    contact.
- Sheets in `rise_of_baa/grip_audit/fixes/`: `soldier_{spear,glaive}_L_before_sheet.png` and
  `soldier_{spear,glaive}_L_v31_sheet.png`.
- Installed 2026-12-11 with `rise_of_baa/grip_audit/fixes/install_soldier.sh` (lease `engine:rob_soldier` taken over
  from L6), log `work/grip/install.log`. The steps:
  - winding check, 0 inverted;
  - `export/rob_soldier_v3.glb` = `export/rob_soldier.glb` = `assets_source/engine/models/rob_soldier.glb`, sha256
    `92987fb2caf0…`; the v2 export is kept as `work/grip/rob_soldier_export_before_grip.glb`;
  - `tools/install_model.py --engine`, cooked with rob_POLISH's `rob_soldier.cook.yml` sidecar;
  - actor validation 1378 descriptors, 0 refused;
  - viewer rebuilt (spear / glaive / glaive), `check_viewer` 36 switches, 0 failed;
  - row republished with the v3 sha (`scripts/write_rows.py`, `publish_row.py soldier`), `check_composite` exit 0;
  - `rise_of_baa/bindings_draft.yml` names the v3 sha.
