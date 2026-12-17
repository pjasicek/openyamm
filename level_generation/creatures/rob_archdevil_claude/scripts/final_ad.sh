#!/usr/bin/env bash
# Archdevil candidate ad1: viewer, shots, numeric gates, run_gates, viewer check. Log: work/ad1.txt
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
L="$here/work/ad1.txt"; : > "$L"
bash "$here/scripts/viewer.sh" ad1 >> "$L" 2>&1
bash "$here/scripts/all_shots.sh" >> "$L" 2>&1
bash "$here/scripts/gates_py.sh" >> "$L" 2>&1
echo "== run_gates" >> "$L"
CAP=8 CUT=300 bash "$here/scripts/B.sh" gates_wrap.py "$here/export/rob_archdevil.glb" --config "$here/gates.json" --out "$here/review/gates/run" >> "$L" 2>&1
echo "== check_viewer" >> "$L"
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$here" --token "$(cat "$here/work/token")" check >> "$L" 2>&1
echo "check exit $?" >> "$L"
echo END >> "$L"
