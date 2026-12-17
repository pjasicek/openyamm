#!/usr/bin/env bash
# Audit fix lane F2 (2026-12-12) corpse fix for the wraith: the corpse lay 13 cm up on its robe with the skirt standing
# open, its dark inside facing up (audit row 1). Dead: torso and pelvis lowered toward the floor (ground), the eight
# skirt panels turned 85 % of the way toward the body's long axis (gather: the hem closes), panels kept out of the
# floor (lift_chain), the dagger laid on the floor in the fist (prop_rest carried by the hand, wrist bend 59 and roll
# 33 deg with the forearm rolled 50; its Death dip of 13 cm under the floor at 2.57 s blends away), the body grounded,
# Death kept above the floor (death_lift). Writes the solved keys of scripts/corpse_fix_keys.json (corpse_fix.py solve
# <pre-fix glb> scripts/corpse_fix_spec.json scripts/corpse_fix_keys.json) into a copy. Idempotent.
# build_candidate.sh and rise_of_baa/scripts/l9_final.sh run it on the export. Usage: corpse_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
python3 "$S/corpse_fix.py" apply "$1" "$2" "$here/corpse_fix_keys.json"
