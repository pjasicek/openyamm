#!/usr/bin/env bash
# views.sh [set ...]: rasters and bakes of both texture sets, then the renders for the painter. Logs work/pt/bake_*.txt
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m214_astra; PY="$C/claude_shared/gltf_venv/bin/python -W ignore"; export OMP_NUM_THREADS=${T:-4} TMPDIR=$P/work/tmp
if [ $# = 0 ]; then for w in Head Body; do { $PY $P/scripts/pt/raster.py $w && $PY $P/scripts/pt/bake.py $w; } > $P/work/pt/bake_$w.txt 2>&1 & done; wait; cat $P/work/pt/bake_Head.txt $P/work/pt/bake_Body.txt; $PY $P/scripts/pt/sets.py; fi
$PY $P/scripts/pt/repaint_views.py "$@"
