#!/usr/bin/env bash
# Lane L6 grip fix for the crossbowman (mm7_m154 R body). Re-applies to any build of this body (same rig and clips;
# textures and LODs may differ), in order:
#   1. grip_fix.json (l6_grip_apply.py): the bow seated 10 mm deeper (socket Bow translation, every clip and rest);
#   2. grip_fix_ease.json (l6_key_fix_apply.py): in Death and Dead only, the thumb root (B_R_Finger0) eased out of the
#      bow (its skin is dragged into the grip by its ForearmTwist weight as the wrist bends): re-keyed on the hand's
#      key times, up to 30 deg in Death, 13 deg in Dead, smoothed (grip_audit_gate.py sink <= 0.7 cm).
# Idempotent: an input already fixed gives the same bytes. Exit 1 if the keys are neither the pre-fix nor the fixed
# values (the output may then be partly written: write to a temporary name and move it, as l6_build.sh does).
# Usage: grip_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
python3 "$S/l6_grip_apply.py" "$1" "$2" "$here/grip_fix.json"
python3 "$S/l6_key_fix_apply.py" "$2" "$2" "$here/grip_fix_ease.json"
