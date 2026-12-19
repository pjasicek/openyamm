#!/bin/bash
# Start from the corrected paint, frozen rig and baked actions. No install or remote calls.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
heavy="$root/tools/heavy.sh"
run() { "$heavy" 8 python3 -B "$s/$1.py"; }
run paint_check
run candidate
bash "$s/rebuild.sh" bind_test
bash "$s/rebuild.sh" contacts 1
run acceptance
bash "$s/rebuild.sh" crest_gate
bash "$s/rebuild.sh" look_gate wide
bash "$s/rebuild.sh" look_gate
run runtime
bash "$s/ladder.sh"
bash "$s/contract.sh"
bash "$s/rebuild.sh" reimport
bash "$s/look4.sh"
run review4
run changes
"$heavy" 8 python3 -B "$p/../audit_mm678_20261111/lod_audit/shadow_check.py" 106.121 \
    "$p/export/mm6_sor1_astra.glb" > "$p/review/s4/shadow.json"
bash "$s/viewer.sh"
run delivery
