#!/usr/bin/env bash
# round.sh <film tag> <lods> <name>...: build the plans that have no cand.glb yet, film them beside the installed model with the level above, print the numbers
P=$(realpath "$(dirname "$0")/../.."); R=$P/work/reduce; D=$P/scripts/reduce; t=$1; l=$2; shift 2; n=(); c=(); SW=${SW:-$R/before/mm7_m246_sword.glb}
for x in "$@"; do [[ -f $R/$x/cand.glb && $R/$x/cand.glb -nt $R/$x/plan.json ]] || n+=($x); c+=("$x=$R/$x/cand.glb+$SW"); done
[[ ${#n[@]} == 0 ]] || bash $D/many.sh ${n[@]}
python3 -B $D/film.py $R/config.json $t up lods=$l old=$R/before/mm7_m246.glb+$R/before/mm7_m246_sword.glb "${c[@]}" ${EXTRA:-}
python3 $D/compare.py $R/film/$t old "$@"
