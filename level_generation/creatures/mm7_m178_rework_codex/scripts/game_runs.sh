set -eu
p=level_generation/creatures/mm7_m178_rework_codex
for side in before after; do
    for place in out in combat charge pursuit gait; do
        python3 "$p/scripts/game.py" "$side" "$place"
    done
done
