#!/usr/bin/env bash
# Audit fix lane F2 (2026-12-12) corpse fix for the bear: the legs no longer stand rigid in the air in Dead (the right
# hind leg lowers 35 deg at the hip and bends 54 deg at the knee onto the floor, the left one 19 deg; lower_chain on the
# thighs (reaching the shins) and the right shin), Death kept above the floor (death_lift). Writes the solved keys of
# scripts/corpse_fix_keys.json (corpse_fix.py solve <pre-fix glb> scripts/corpse_fix_spec.json scripts/corpse_fix_keys.json)
# into a copy. Idempotent. build_runtime.sh runs it last. Usage: corpse_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
python3 "$S/corpse_fix.py" apply "$1" "$2" "$here/corpse_fix_keys.json"
