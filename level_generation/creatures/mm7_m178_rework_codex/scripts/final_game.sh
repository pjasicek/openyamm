set -eu
p=level_generation/creatures/mm7_m178_rework_codex
python3 "$p/scripts/stage.py"
python3 "$p/scripts/contract.py"
bash "$p/scripts/regression.sh"
for place in out in charge combat pursuit gait; do python3 "$p/scripts/game.py" after "$place"; done
