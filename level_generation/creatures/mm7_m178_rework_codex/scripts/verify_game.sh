set -eu
p=level_generation/creatures/mm7_m178_rework_codex
bash "$p/scripts/check.sh"
python3 "$p/scripts/contract.py"
for place in out in combat charge pursuit; do python3 "$p/scripts/game.py" after "$place"; done
python3 "$p/scripts/game.py" before combat
python3 "$p/scripts/game.py" before charge
python3 "$p/scripts/game.py" after gait
python3 "$p/scripts/game.py" before gait
