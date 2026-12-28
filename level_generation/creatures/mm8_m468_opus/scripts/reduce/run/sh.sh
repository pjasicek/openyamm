P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_opus; export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=6
for l in ${@:-1 2 3}; do $P/../claude_shared/gltf_venv/bin/python -W ignore $P/scripts/reduce/shape.py $l ${CFG:--} $P/work/reduce/${T:-s}$l.npz > $P/work/reduce/tmp/${T:-s}$l.txt 2>&1 & done; wait; for l in ${@:-1 2 3}; do cut -c1-900 $P/work/reduce/tmp/${T:-s}$l.txt; done
