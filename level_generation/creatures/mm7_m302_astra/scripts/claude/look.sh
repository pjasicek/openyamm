#!/usr/bin/env bash
# mesh, clay GLB, close-ups
set -u
S=$(readlink -f "$(dirname "$0")"); P=$(readlink -f "$S/../.."); O=$P/work/film/claude; G=$P/work/claude/clay.glb; export OPENBLAS_NUM_THREADS=2
OLDRIG=1 python3 -B "$S/mesh.py" || exit 1
python3 -B "$S/clay.py" "$G" || exit 1
for w in ${*:-head hands body}; do python3 -B "$S/close.py" "$G" "$w" "$O/new_$w.jpg" clip=Standing & done
wait
