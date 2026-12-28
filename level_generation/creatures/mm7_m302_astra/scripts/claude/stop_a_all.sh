#!/usr/bin/env bash
# stop_a_all.sh: mesh, clips, gates, detailed mesh, all pictures of STOP A and of the fix log (hands_low.npz from hands.sh must exist)
set -u
S=$(readlink -f "$(dirname "$0")"); P=$(readlink -f "$S/../.."); W=$P/work/claude; G=$P/export/mm7_m302_c.glb; export OPENBLAS_NUM_THREADS=2
mkdir -p "$P/review/claude/stop_a3"; python3 -B "$S/club.py" > "$W/club.log"; OLDRIG=1 python3 -B "$S/mesh.py" > "$W/mesh.log" 2>&1
bash "$S/gates.sh" | grep -v INFO > "$W/gates.log" 2>&1
python3 -B "$S/high.py" > "$W/high.log" 2>&1
python3 -B "$S/widths.py" "$G" > "$W/widths.txt"; python3 -B "$S/limbs.py" "$G" "$P/review/claude/stop_a3/limbs.jpg" views=0,2 h=900
bash "$S/stop_a_films.sh"; python3 -B "$S/fixes3.py"; python3 -B "$S/stop_a.py" body head hands path
