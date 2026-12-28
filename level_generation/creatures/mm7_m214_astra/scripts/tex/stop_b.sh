#!/bin/bash
# stop_b.sh: all boards of STOP B from work/cand/mm7_m214.glb (lane_e.sh local 16)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore"
for b in ${B:-head face top women body accepted looks materials attack poses close f_walk f_run f_shot f_death}; do $PY $P/scripts/tex/stop_b.py $b & while [ $(jobs -rp | wc -l) -ge 5 ]; do wait -n; done; done; wait
