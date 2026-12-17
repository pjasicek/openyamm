#!/usr/bin/env bash
# Audit fix lane F2 (2026-12-12) corpse fix for the crossbowman: B's kite shield moves to a new socket
# Socket_Shield (child of B_Spine2, identity rest, Spine2's inverse bind; the binding and xb_viewer.py attach it there)
# and settles onto the face-down back in Death and Dead (worn_rest: slid toward the pelvis, dropped onto the body);
# the crossbow comes to rest on the floor (prop_rest) as the right hand opens (release); the roots are lifted where
# Death dipped 6 cm under the floor (death_lift). Writes the solved keys of scripts/corpse_fix_keys.json
# (corpse_fix.py solve <pre-fix glb> scripts/corpse_fix_spec.json scripts/corpse_fix_keys.json) into a copy.
# Idempotent. xb_finish.sh (and l6_build.sh / l6_lod.sh) run it last. Usage: corpse_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
python3 "$S/corpse_fix.py" apply "$1" "$2" "$here/corpse_fix_keys.json"
