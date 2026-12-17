#!/usr/bin/env bash
# Audit fix lane F2 (2026-12-12) corpse fix for the servant: the staff lies on the floor in Dead and never passes
# through it in Death (prop_rest, the hand keeps it), and both legs rest on the floor (lower_chain on the thighs).
# Writes the solved Death/Dead keys of scripts/corpse_fix_keys.json (corpse_fix.py solve <pre-fix glb>
# scripts/corpse_fix_spec.json scripts/corpse_fix_keys.json) into a copy. Idempotent. l6_build.sh and l6_lod.sh run it
# after grip_fix.sh. Usage: corpse_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
python3 "$S/corpse_fix.py" apply "$1" "$2" "$here/corpse_fix_keys.json"
