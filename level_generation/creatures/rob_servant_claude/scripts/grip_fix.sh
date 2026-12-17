#!/usr/bin/env bash
# Lane L6 grip fix for the servant (mm7_m274 R body): closes the left hand round the staff. Re-applies to any build of
# this body (same rig, clips and LOD0 geometry; textures may differ; far LODs may be rebuilt from LOD0), in order:
#   1. grip_fix_rig.json (l6_rig_fix_apply.py): the left finger joints moved onto the mesh fingers (rest translation,
#      translation keys, inverse binds) and finger weights by connectivity on every mesh (LODs and shadows by the
#      nearest LOD0 point);
#   2. grip_fix_keys.json (l6_grip_apply.py): the constant hand post-rotation onto the staff (57.7 deg, every
#      B_L_Hand key and its rest), the Staff socket counter-rotated and (pass 2, l6_fist_gate.py) seated on
#      grip_audit_gate.py's palm channel, the fist re-solved round it by the gate's measures (finger and thumb
#      rotations, constant);
#   3. grip_fix_sleeve.json (l6_sleeve_joint.py apply): the joint B_L_HandSleeve (child of the hand, the turn undone)
#      and the sleeve flaps' hand weight moved onto it, so the sleeve deforms as before the fix.
# Idempotent: an input already fixed gives the same bytes. Exit 1 if the body is neither the pre-fix nor the fixed one
# (the output may then be partly written: write to a temporary name and move it, as l6_build.sh does).
# Usage: grip_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
python3 "$S/l6_rig_fix_apply.py" "$1" "$2" "$here/grip_fix_rig.json"
python3 "$S/l6_grip_apply.py" "$2" "$2" "$here/grip_fix_keys.json"
python3 "$S/l6_sleeve_joint.py" apply "$2" "$2" "$here/grip_fix_sleeve.json"
