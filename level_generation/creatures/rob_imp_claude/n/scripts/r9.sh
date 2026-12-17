#!/usr/bin/env bash
# r9: arm specks out of the paint (membrane on zone-0 faces only next to the wing roots), staged, plus body shots of
# the staged page. Promote with promote_stage.sh after reading them.
set -euo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
"$G" "$n/scripts/compose_imp.py" --stage final 2>&1 | grep "CLASSES\|FINAL\|Error\|Trace\|line"
bash "$n/scripts/stage_round.sh" r9
URL=http://127.0.0.1:8912/level_generation/creatures/rob_imp_claude/n/review/viewer_stage/
S=$n/review/shots_r9
node /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs "$URL" "$S" \
  st_q:Standing:0:quarter:body st_f:Standing:0:front:body st_b:Standing:0:back:body \
  head_f:Standing:0:front:head arms_q:Standing:0:quarter:arms arms_f:Standing:0:front:arms | tail -1
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_horned_demon_claude/scripts/montage.py
python3 "$M" "$n/review/r9_stand.png" "$S/st_q.png" "$S/st_f.png" "$S/st_b.png"
python3 "$M" "$n/review/r9_arms.png" "$S/head_f.png" "$S/arms_q.png" "$S/arms_f.png"
