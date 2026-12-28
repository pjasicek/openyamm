#!/bin/bash
# Thief workflow adapted to one sheet. Submit the sheet inside the current Codex session.
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
exec bash "$C/opus_wave/lane_e.sh" server 4 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 "$C/claude_shared/gltf_venv/bin/python" -B "$P/scripts/views.py"
