#!/usr/bin/env bash
# Bear gates on export/rob_bear.glb (summary in review/gates/summary.txt; after rob_spider_claude/n/scripts/gates.sh):
# motion audit + MM9 non-biped attack ratio and region excess, gait and floor (gait_floor_bear.py at the draft scale),
# texture quality, reduction UV audit, detached parts, winding, bone lengths, run_gates (a biped gate set: only its
# generic checks apply to a quadruped).
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude; repo=/home/pjasicek/github/OpenYAMM
C="$repo/level_generation/creatures/claude_shared"; G="$C/gltf_venv/bin/python"
M=rob_bear; SCALE=${SCALE:-300}
E="$n/export/$M.glb"; O="$n/review/gates"; mkdir -p "$O" "$n/review/motion"
S="$O/summary.txt"; : > "$S"
"$G" "$C/motion_audit.py" "$E" --out "$n/review/motion" > "$O/motion_audit.txt" 2>&1
echo "== motion (MM9 non-biped attack median; region excess over Standing)" >> "$S"
python3 "$n/scripts/motion_ratio.py" "$n/review/motion/$M.json" AttackMelee >> "$S" 2>&1
echo "== gait and floor (scale $SCALE)" >> "$S"
python3 "$n/scripts/gait_floor_bear.py" "$E" --scale "$SCALE" --spd 250 --spd 300 --spd 350 2>&1 | grep -v Unexpected >> "$S"
echo "== texture_quality" >> "$S"; "$G" "$C/texture_quality.py" "$E" 2>&1 | grep -v Unexpected | tail -6 >> "$S"
echo "== reduction_uv_audit" >> "$S"; "$G" "$C/reduction_uv_audit.py" "$E" "$E" --json "$O/reduction_uv.json" 2>&1 | grep -v Unexpected | grep "LOD" | cut -c1-150 >> "$S"
echo "== detached" >> "$S"; "$G" "$C/detached_parts_audit.py" "$E" --fps 24 2>&1 | grep -v Unexpected | tail -8 >> "$S"
echo "== winding" >> "$S"; "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$E" 2>&1 | tail -2 >> "$S"
echo "== bone lengths" >> "$S"; python3 "$C/bone_length_audit.py" "$E" 2>&1 | tail -3 >> "$S"
bash "$n/scripts/B.sh" gates_wrap.py "$E" --config "$n/gates.json" --out "$O/run" > "$n/work/rungates_$M.txt" 2>&1
echo "== run_gates" >> "$S"; grep -E "FAIL|PASS|WARN|Error" "$n/work/rungates_$M.txt" | tail -5 >> "$S"; sed -n 3p "$O/run/gates.md" >> "$S" 2>/dev/null
echo DONE >> "$S"
