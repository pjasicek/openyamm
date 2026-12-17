#!/usr/bin/env bash
# Audit fix lane F2 (2026-12-12) corpse fix for the crimson lord: both legs lowered onto the floor inside the coat (they
# floated 12-15 cm above it in Death and Dead; lower_chain on the thighs, reaching the calves), Death kept above the
# floor (death_lift). Writes the solved keys of scripts/corpse_fix_keys.json (corpse_fix.py solve <pre-fix glb>
# scripts/corpse_fix_spec.json scripts/corpse_fix_keys.json) into a copy. Idempotent. build_candidate.sh and
# rise_of_baa/scripts/l9_final.sh run it on the export. Usage: corpse_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
python3 "$S/corpse_fix.py" apply "$1" "$2" "$here/corpse_fix_keys.json"
