#!/bin/bash
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
exec bash "$P/../opus_wave/lane_e.sh" server 4 env TMPDIR="$P/work/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$@"
