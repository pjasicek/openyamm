#!/usr/bin/env bash
# Round 2, paint tune (fur highlights, tier metals, eye protection): compose final -> rebuild -> shots -> gates.
# Log: work/r10.txt
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
L="$here/work/r10.txt"; : > "$L"
bash "$here/scripts/tex.sh" compose_hd.py --stage final 2>&1 | grep -E "PLATE|FUR|NORMAL|CLASSES|FINAL|DONE|Trace|Error" >> "$L"
BLEND="$here/work/uv_v2.blend" bash "$here/scripts/rebuild_all.sh" r10 >> "$L" 2>&1
bash "$here/scripts/all_shots.sh" >> "$L" 2>&1
bash "$here/scripts/shots.sh" hd_a sh_q:Standing:0:quarter:shoulders sh_f:Standing:0:front:shoulders legs_q:Standing:0:quarter:skirt legs_l:Standing:0:left:skirt head_q:Standing:0:quarter:head >> "$L" 2>&1
bash "$here/scripts/gates_py.sh" >> "$L" 2>&1
python3 "$here/scripts/clip_lows.py" "$here/export/rob_horned_demon.glb" Running > "$here/review/gates/running_lows.txt" 2>&1
python3 "$here/scripts/pose_numbers.py" "$here/export/rob_horned_demon.glb" Standing:0 Running:0 Running:0.167 > "$here/review/gates/posture.txt" 2>&1
/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/reduction_uv_audit.py "$here/export/rob_horned_demon.glb" "$here/export/rob_horned_demon.glb" > "$here/review/gates/reduction_uv.txt" 2>&1
bash "$here/scripts/rungates.sh" >> "$L" 2>&1
echo "== check_viewer" >> "$L"
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$here" --token "$(cat "$here/work/token")" check >> "$L" 2>&1
echo "check exit $?" >> "$L"
echo END >> "$L"
