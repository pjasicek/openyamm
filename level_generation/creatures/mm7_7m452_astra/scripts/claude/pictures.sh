#!/bin/bash
# pictures.sh: donors on the present skeleton, then all films, before/after pictures and grey sheets
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_7m452_astra; K=$P/scripts/claude; PY=$C/claude_shared/gltf_venv/bin/python
$PY $K/attack.py ax5 > /dev/null; $PY $K/attack.py sw5 > /dev/null
bash $K/films.sh > $P/work/tmp/films.txt 2>&1; bash $K/fixes.sh > $P/work/tmp/fixes.txt 2>&1; bash $K/sheets.sh > $P/work/tmp/sheets.txt 2>&1; echo done
