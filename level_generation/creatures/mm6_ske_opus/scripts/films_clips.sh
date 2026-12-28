#!/usr/bin/env bash
# films_clips.sh: only the clip strips of review/stopA (painted or grey body, whatever work/film/body_All.glb holds), two at a time
S="$(cd "$(dirname "$0")" && pwd)"; P="$S/.."; export OPENBLAS_NUM_THREADS=2 GLB="$P/work/film/body_All.glb" OUT=review/stopA; b() { bash "$S/board.sh" "$@" | tail -1; }
b All 4_attack_1 eye,quarter,side 300 300 Attack -18,-16,-14,-12,-10,-8,-6,-4,-3,-2 & b All 4_attack_2 eye,quarter,side 300 300 Attack -1,0,1,2,3,5,8,12,16,20 & wait
b All 4_death ffront,floor,fside 300 260 Death even:12 & b All 4_hit front,quarter,side 270 270 Hit even:10 & wait
b All 4_fidget front,quarter,side 270 270 Fidget even:10 & b All 4_run quarter,side 270 270 Running,Sprint even:10 & wait
