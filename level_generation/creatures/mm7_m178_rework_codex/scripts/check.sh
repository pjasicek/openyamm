set -eu
p=level_generation/creatures/mm7_m178_rework_codex
python3 "$p/scripts/stage.py"
bash "$p/scripts/regression.sh"
