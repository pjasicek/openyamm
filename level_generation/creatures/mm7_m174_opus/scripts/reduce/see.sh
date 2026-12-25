#!/usr/bin/env bash
# see.sh <tag> <level>: films one level of work/reduce/<tag>/mm7_m174.glb and compares it with the film "old" -> work/reduce/sheets/<tag>_L<level>.png
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m174_opus; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"; case $2 in 3) S=3:88,3:132:dd;; 2) S=2:220,2:330:dd;; 1) S=1:550,1:825:dd;; esac
$PY $P/scripts/reduce/film.py mm7_m174 $1 $P/work/reduce/$1/mm7_m174.glb shots=$S; $PY $P/scripts/reduce/cmp.py mm7_m174 old $1 $2 $P/work/reduce/sheets/$1_L$2.png
