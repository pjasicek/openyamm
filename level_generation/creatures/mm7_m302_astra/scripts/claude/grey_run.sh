#!/usr/bin/env bash
# grey_run.sh [hands]: (free hand), mesh, all clips and the grey gates
S=$(readlink -f "$(dirname "$0")"); P=$(readlink -f "$S/../.."); export OPENBLAS_NUM_THREADS=4
[ "${1:-}" != hands ] || HANDS=L bash "$S/hands.sh" 780
OLDRIG=1 python3 -B "$S/mesh.py" && bash "$S/gates.sh"; python3 -B "$S/backs.py" "$P/export/mm7_m302_c.glb" "$P/work/tmp/${TAG:-b2}_backs.jpg"
