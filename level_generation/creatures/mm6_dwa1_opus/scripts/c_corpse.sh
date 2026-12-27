#!/bin/bash
# the corpse's skirt solved again and filmed (review/b_dead.png)
P=$(dirname "$(dirname "$(readlink -f "$0")")"); export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
"$P/../claude_shared/gltf_venv/bin/python" -B "$P/scripts/corpse_skirt.py" || exit 1
bash "$P/scripts/c_dead.sh"
