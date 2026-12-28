#!/usr/bin/env bash
# uv.sh [again]: UVs of both texture sets on the frozen mesh, through lane E; logs work/pt/uv_*.txt
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m214_astra; export TMPDIR=$P/work/tmp
for s in ${SETS:-Head Body}; do bash $C/opus_wave/lane_e.sh local 8 /snap/bin/blender --background --factory-startup -t 6 --python-exit-code 1 --python $P/scripts/pt/uv.py -- $s "$@" > $P/work/pt/uv_$s.txt 2>&1 & done
wait; grep -h "^COVER\|^SEAMS\|^UV \|px per metre\|FALLBACK\|Error\|assert\|lids" $P/work/pt/uv_Head.txt $P/work/pt/uv_Body.txt | cut -c1-900
