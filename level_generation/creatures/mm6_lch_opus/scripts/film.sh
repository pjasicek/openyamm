#!/bin/bash
# film.sh <clip> <azimuth/elevation> <out> <size> <times...>: whole body strip
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; c=$1; v=$2; o=$3; z=$4; shift 4; a=(); for t in "$@"; do a+=("$c:$t:$v:0,-.15,.95:$z"); done
python3 $S/scripts/strip.py $S/review/$o "${a[@]}" cols=${COLS:-8} res=${RES:-300}
