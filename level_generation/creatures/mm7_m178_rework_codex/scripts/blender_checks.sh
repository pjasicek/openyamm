set -eu
p=level_generation/creatures/mm7_m178_rework_codex
for side in before after; do
    tools/run_creature_blender.sh "$p/scripts/body_gates.py" "$side" || test -s "$p/review/$side/body-gates/gates.json"
    tools/run_creature_blender.sh "$p/scripts/posed.py" "$side"
done
