#!/usr/bin/env bash
# film.sh <tag> <glb> [film.py options]: frozen poses in the game, every level beside LOD0 at the largest size the game shows it
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus; t=$1; g=$2; shift 2; V=sf,ss,sb,sq,wk,ws,rn,at,ab,ar,ca,cs,dh,dl,bf,bb,cf,cb; S=""; for v in ${V//,/ }; do S="$S,1:550:$v,0:550:$v,2:220:$v,0:220:$v,1:220:$v,3:88:$v,0:88:$v,2:88:$v"; done; S="$S,1:825:dd,0:825:dd,2:330:dd,0:330:dd,3:132:dd,0:132:dd"
S=$(echo "${S#,}" | tr ',' '\n' | sort -t: -k1,1n -s | paste -sd,); LOCAL=1 python3 -B $P/scripts/reduce/film.py mm8_m612 $t $g shots=$S "$@"
