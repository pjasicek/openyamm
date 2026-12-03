set -eu
p=level_generation/creatures/mm7_m178_rework_codex
tools/run_creature_blender.sh "$p/scripts/editable.py"
tools/run_creature_blender.sh "$p/scripts/body_gates.py" after || python3 "$p/scripts/check_gate_receipt.py"
tools/run_creature_blender.sh "$p/scripts/posed.py" after
