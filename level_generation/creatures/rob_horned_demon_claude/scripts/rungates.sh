#!/usr/bin/env bash
# Shared numeric gates (run_gates.py via B.sh) on the export. Log: work/rungates.txt, report review/gates/run/gates.md
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
bash "$here/scripts/B.sh" gates_wrap.py "${1:-$here/export/rob_horned_demon.glb}" --config "$here/gates.json" --out "$here/review/gates/${2:-run}" > "$here/work/rungates_${2:-run}.txt" 2>&1
echo END >> "$here/work/rungates_${2:-run}.txt"
