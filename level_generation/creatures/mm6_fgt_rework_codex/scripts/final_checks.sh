#!/bin/bash
set -eu
p=level_generation/creatures/mm6_fgt_rework_codex
s=level_generation/creatures/claude_shared
python3 -u "$p/scripts/bindings.py" > "$p/review/gates/bindings.log"
python3 "$p/scripts/viewer.py"
python3 "$p/scripts/stage.py" > "$p/work/stage.log" 2>&1
python3 -u "$p/scripts/gait_review.py" > "$p/work/gait-review.log" 2>&1
python3 "$p/scripts/socket_check.py" > "$p/review/gates/socket.log" 2>&1
bash "$p/scripts/gates.sh"
