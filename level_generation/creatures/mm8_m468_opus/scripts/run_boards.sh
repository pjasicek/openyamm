export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONUNBUFFERED=1
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_opus; V=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python; B="$V -W ignore $P/scripts/boards.py"
$V -W ignore $P/scripts/gates_own.py > $P/work/logs/own.txt 2>&1 & $V -W ignore $P/scripts/energy.py mm8_m468_opus clay.glb - R .5 > $P/work/logs/energy.txt 2>&1 &
$V -W ignore $P/scripts/arm_in_body.py Attack .5 R > $P/work/logs/armR.txt 2>&1 & $V -W ignore $P/scripts/arm_in_body.py Attack .5 L > $P/work/logs/armL.txt 2>&1 &
$B body & $B head,hands & $B web,trace,blow & $B clips & wait
