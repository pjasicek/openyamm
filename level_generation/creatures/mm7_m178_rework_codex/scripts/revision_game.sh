set -eu
p=level_generation/creatures/mm7_m178_rework_codex
bash "$p/scripts/regression.sh"
bash "$p/scripts/revision_passes.sh" revision
for place in out in charge combat pursuit gait; do python3 "$p/scripts/game.py" after "$place"; done
