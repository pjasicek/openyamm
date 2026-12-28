#!/usr/bin/env bash
# peek.sh <tag> [closeup ...]: mesh.py, Standing only into work/tmp/peek/mm7_m302_c.glb, close-ups beside the native bitmap in work/tmp/<tag>_<what>.jpg
P=$(readlink -f "$(dirname "$0")/../.."); S=$P/scripts/claude; T=$1; shift; mkdir -p "$P/work/tmp/peek"; export OPENBLAS_NUM_THREADS=4
OLDRIG=1 python3 -B "$S/mesh.py" 2>&1 | tail -3 | cut -c1-400 || exit 1
python3 -B "$S/clips.py" "$P/work/tmp/peek/mm7_m302_c.glb" Standing | tail -2; cp -u "$P/export/mm7_m302_club_c.glb" "$P/work/tmp/peek/"
for w in ${@:-head shoulder feet hand}; do python3 -B "$S/closeup.py" "$P/work/tmp/peek/mm7_m302_c.glb" "$P/work/tmp/${T}_$w.jpg" $w & done; wait
