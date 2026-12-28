#!/usr/bin/env bash
# build_final.sh: from the frozen near mesh and its maps to the finished files: clips, far levels, their paint, GLBs with all levels (export/mm7_m302_p.glb, mm7_m302_club_p.glb)
set -e
S=$(dirname "$(realpath "$0")"); P=$(realpath $S/../..); export OPENBLAS_NUM_THREADS=3
[ -n "${KEEPCLIPS:-}" ] || python3 -B $S/clips.py $P/export/mm7_m302_c.glb | tail -1 | cut -c1-120
python3 -B $S/far/far_mesh.py | cut -c1-90; for w in 1 2 3 club; do python3 -B $S/far/far_bake.py $w | cut -c1-60 & done; wait
NOLINE=1 python3 -B $S/tex/glb.py $P/work/tmp/noline.glb > /dev/null; OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -B $S/far/far_line.py $P/work/tmp/noline.glb write | cut -c1-160; python3 -B $S/tex/glb.py; echo BUILT
