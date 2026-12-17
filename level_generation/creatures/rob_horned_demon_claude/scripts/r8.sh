#!/usr/bin/env bash
# Final candidate: Running grounded (floor_ops), rebuild -> shots -> numeric gates -> run_gates -> viewer check.
# Log: work/r8.txt
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
L="$here/work/r8.txt"; : > "$L"
BLEND="$here/work/uv_v2.blend" bash "$here/scripts/rebuild_all.sh" r8 >> "$L" 2>&1
bash "$here/scripts/all_shots.sh" >> "$L" 2>&1
bash "$here/scripts/gates_py.sh" >> "$L" 2>&1
python3 "$here/scripts/clip_lows.py" "$here/export/rob_horned_demon.glb" Running > "$here/review/gates/running_lows.txt" 2>&1
echo "== run_gates" >> "$L"
bash "$here/scripts/B.sh" gates_wrap.py "$here/export/rob_horned_demon.glb" --config "$here/gates.json" --out "$here/review/gates/run" >> "$L" 2>&1
echo "== check_viewer" >> "$L"
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$here" --token "$(cat "$here/work/token")" check >> "$L" 2>&1
echo "check exit $?" >> "$L"
echo END >> "$L"
