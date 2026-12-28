#!/bin/bash
# Reproject the saved sheet onto the frozen head.
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
exec bash "$C/opus_wave/lane_e.sh" server 4 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 "$C/claude_shared/gltf_venv/bin/python" -B "$P/scripts/project.py" > "$P/review/stop_b/projection.txt"
