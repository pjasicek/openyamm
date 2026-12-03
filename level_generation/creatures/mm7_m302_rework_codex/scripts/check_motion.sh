#!/usr/bin/env bash
set -euo pipefail
m=export/mm7_m302.glb
python3 ../claude_shared/motion_audit.py "$m" --out review/motion
python3 ../gait_rollout_20261031/h13/scripts/contact_probe.py "$m" Standing,Walking,Jog,Fidget,Hit,Death,Dead \
    Sword=export/mm7_m302_club.glb >review/limb_club.txt
python3 ../mm9_peasantdm1_claude/scripts/arm_hand_gate.py "$m" review/arms.json --side L=_L_ --side R=_R_ --fps 48 --outer-only
python3 ../gait_rollout_20261031/h13/scripts/stride_probe.py "$m" Walking,Jog > review/stride.txt
