set -eu
p=level_generation/creatures/mm7_m178_rework_codex
bash "$p/scripts/final_body.sh"
tools/run_creature_blender.sh "$p/scripts/revision_signed.py"
