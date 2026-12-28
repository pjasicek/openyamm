#!/bin/bash
# bigfilm.sh <out.mp4> [clip] [hit] [clips.npz]: one large view per picture (960 px): front, the victim's eye, his left, his right, from above; each at normal speed twice, then five times slower
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra; K=$P/scripts/claude; PY=$P/../claude_shared/gltf_venv/bin/python; W=$P/work/claude; T=$P/work/tmp/big; mkdir -p $T; export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
C=${2:-Attack}; H=${3:-.8}; N=${4:-$W/clips.npz}; V="0:4 eye 90:4 270:4 0:75"; [ "$C" = Attack ] || V="45:6 90:4 180:4"
i=0; : > $T/list.txt
for v in $V; do i=$((i+1)); $PY $K/movie.py $T/$i.mp4 960 $C "$W/rig.npz:$W/bill.npz:$N" --views $v --path --hit $H --slow 5 --loops 2 --size 3.1 > /dev/null & echo "file '$T/$i.mp4'" >> $T/list.txt; done; wait
ffmpeg -y -loglevel error -f concat -safe 0 -i $T/list.txt -c copy "$1"; echo "FILM $1"
