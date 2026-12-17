#!/usr/bin/env bash
# Lane L6 grip fix for the devotee (mm6_sor1 R body): re-applies the recorded little-finger tip curl (grip_fix.json)
# to any build of this body (same rig and clips; textures and LODs may differ). Idempotent: an input already fixed
# passes through with the same values. Exit 1, nothing written, if the finger keys are neither the pre-fix nor the
# fixed values.
# Usage: grip_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
python3 "$S/l6_grip_apply.py" "$1" "$2" "$here/grip_fix.json"
