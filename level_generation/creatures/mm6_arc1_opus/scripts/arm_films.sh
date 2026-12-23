#!/usr/bin/env bash
# arm_films.sh <name> [--cand]: Attack with LOD1, 2 and 3 forced, from the side (90) and obliquely behind (140), one figure, tier B; and at the real distance of LOD2 and LOD3 -> review/ingame/<name>_<side><lod>/, <name>_far<lod>/
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; n=$1; shift; export TMPDIR=$P/work/tmp
one() { r=$1; shift; for i in 1 2; do python3 -B $P/scripts/ingame.py $P $r --world mm6 --ids 476 --clip Attack "$@" 2>&1 | tail -1 | cut -c1-200; ls $P/review/ingame/$r/*.png > /dev/null 2>&1 && break; done; }
wait_() { while (( $(jobs -rp | wc -l) >= 3 )); do sleep 1; done; }
[[ ${FARONLY:-} ]] || for l in 1 2 3; do for s in 90 140; do wait_; one ${n}_s$s-$l --side $s --lod $l "$@" & done; done
wait_; one ${n}_far2 --side 90 --spot shore --dist ${FAR2:-1000} "$@" & wait_; one ${n}_far3 --side 90 --spot shore --dist ${FAR3:-2300} "$@" & wait
