#!/usr/bin/env bash
# run.sh <script.py> [args]: a light numpy step of this project (a few seconds, under 2 GB) with the shared Python of the gltf tools; heavy ones go through ../opus_wave/wave_heavy.sh h.
export OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus/work/tmp
export CULL=${CULL:-1}; exec /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus/scripts/"$@"
