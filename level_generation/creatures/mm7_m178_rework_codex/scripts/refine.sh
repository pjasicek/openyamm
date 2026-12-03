set -eu
p=level_generation/creatures/mm7_m178_rework_codex
python3 "$p/scripts/fit.py" "$p/work/fitted.glb"
python3 "$p/scripts/claw_shape.py" "$p/work/fitted.glb" "$p/work/four.glb"
python3 "$p/scripts/ground.py" "$p/work/four.glb" "$p/work/grounded.glb"
