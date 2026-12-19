#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
preview="$p/export/mm7_m426_astra.glb"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
r="$p/review/s4"
"$heavy" 4 python3 "$s/wrist4.py"
"$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$p/../mm6_cle_astra/scripts/lead_wrist_gate.py" -- "$p/work/wrist_alias.glb" "$r/lead_wrist.csv" > "$r/lead_wrist.txt"
test "$(grep -c 'ok 0/' "$r/lead_wrist.txt")" = 18
