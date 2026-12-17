#!/usr/bin/env bash
# Audit fix lane F2 (2026-12-12) corpse fix for the crusader: the legs rest on the floor (they floated 14-16 cm, as in
# the installed MM6 Knight's Dead), the right arm lowered and the sword laid on the floor in the fist, tilted 10 deg on
# its edge. Rotate about the wrist and put the roll on B_R_ForearmTwist so the elbow keeps its plane and the hand
# stays attached. Death stays above the floor (death_lift). Writes the solved keys of
# scripts/corpse_fix_keys.json (corpse_fix.py solve <pre-fix glb> scripts/corpse_fix_spec.json
# scripts/corpse_fix_keys.json) into a copy. Idempotent. build_candidate.sh and work/fix_maps.sh run it on the export.
# Usage: corpse_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
python3 "$S/corpse_fix.py" apply "$1" "$2" "$here/corpse_fix_keys.json"
