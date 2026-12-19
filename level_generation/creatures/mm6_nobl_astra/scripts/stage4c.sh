#!/usr/bin/env bash
# Stage 4c starts from the lead's approved snapshot, independently of previous rebuilds.
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$p/../../../tools/heavy.sh"
scripts="$p/../lod_repair_claude/scripts"
work="$p/work/lodcut"
out="$p/review/lods_4c"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
counts=(3600 1400 1100)
"$heavy" 4 python3 -B "$p/scripts/cut4c.py"
"$heavy" 4 python3 -B "$p/scripts/means4c.py" build
"$heavy" 4 python3 -B "$p/scripts/export4c.py" "${counts[@]}"
"$heavy" 16 env LOD_RENDER_CULL=1 PATH="$p/scripts/bin:$PATH" timeout 360 bash "$scripts/audit.sh" \
    "$work/audit" "$work/mm6_nobl_astra.glb"
cp "$work/audit/scores.tsv" "$out/scores.tsv"
"$heavy" 4 python3 -B "$p/scripts/gate4c.py" --publish
"$heavy" 8 python3 -B "$p/scripts/sheets4c.py" sheets "${counts[@]}"
bash "$p/scripts/parity4c.sh"
bash "$p/scripts/review_viewer.sh" --4c
"$heavy" 4 python3 -B "$p/scripts/receipt4c.py"
