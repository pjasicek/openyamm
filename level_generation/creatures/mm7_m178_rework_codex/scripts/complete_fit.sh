set -eu
p=level_generation/creatures/mm7_m178_rework_codex
tools/run_creature_blender.sh "$p/scripts/arm_clearance.py"
python3 "$p/scripts/finish.py"
python3 "$p/scripts/protect.py"
cp "$p/work/finished.glb" "$p/work/second-fit.glb"
python3 "$p/scripts/ground.py" "$p/work/four.glb" "$p/work/grounded3.glb" --project-toe
python3 "$p/scripts/revise_input.py"
python3 "$p/scripts/cap_uv.py" "$p/work/revised-support.glb" "$p/work/polish-input.glb"
tools/run_creature_blender.sh "$p/scripts/wrist_search.py"
python3 "$p/scripts/wrist_finish.py" "$p/work/third-fit.glb"
python3 "$p/scripts/protect_mips.py" "$p/work/third-fit.glb" "$p/work/master-final.glb"
python3 "$p/scripts/mid_mask.py" "$p/work/master-final.glb" "$p/export/mm7_m178.glb"
tools/run_creature_blender.sh "$p/scripts/editable.py"
