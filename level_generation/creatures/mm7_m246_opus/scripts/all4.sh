export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
D=$(dirname "$(realpath "$0")"); L=$D/../work/logs
bash "$D/all3.sh"; bash "$D/gates.sh" > "$L/gates_run.txt" 2>&1 && bash "$D/stopa.sh" > "$L/stopa.txt" 2>&1 && bash "$D/gates3.sh" > "$L/gates3.txt" 2>&1; echo ALLDONE
