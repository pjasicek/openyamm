D=$(dirname "$(realpath "$0")"); L=$D/../work/logs
"$D/chain.sh" 8 skin.py high.py low.py rig_mesh.py && bash "$D/gates.sh" > "$L/gates_run.txt" 2>&1 && bash "$D/stopa.sh" > "$L/stopa.txt" 2>&1 && bash "$D/gates3.sh" > "$L/gates3.txt" 2>&1; echo ALLDONE
