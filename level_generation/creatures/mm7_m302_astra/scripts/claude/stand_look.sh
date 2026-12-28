#!/usr/bin/env bash
# stand_look.sh: mesh, Standing with its real clip, limb table and close-ups (quick look while the mesh changes)
set -u
S=$(readlink -f "$(dirname "$0")"); P=$(readlink -f "$S/../.."); G=$P/work/claude/try_Standing.glb; O=$P/work/film/claude; export OPENBLAS_NUM_THREADS=2
OLDRIG=1 python3 -B "$S/mesh.py" && python3 -B "$S/clips.py" "$G" Standing || exit 1
python3 -B "$S/widths.py" "$G" > "$P/work/claude/widths_try.txt" & python3 -B "$S/limbs.py" "$G" "$O/limbs_try.jpg" views=0,2,4 one=1 h=1000 & python3 -B "$S/close.py" "$G" head "$O/head_try.jpg" h=640 & python3 -B "$S/close.py" "$G" body "$O/body_try.jpg" h=900 &
wait
