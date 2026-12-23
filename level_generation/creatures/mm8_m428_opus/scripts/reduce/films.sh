#!/usr/bin/env bash
# films.sh <char> <levels> <name or name=run folder to use again ...>: films cand/<name>.glb one after the other, then the numbers against "old" and the sheets
S=$(builtin cd "$(dirname "$0")" && pwd); c=$1; l=$2; shift 2; W=$(python3 -B -c "import sys; sys.path.insert(0,'$S'); from chars import CH; print(CH['$c']['dir'])")/work/reduce
for n in "$@"; do k=${n#*=}; timeout 600 python3 -B $S/film.py $c $k $W/cand/${n%%=*}.glb levels=$l $FILM; for q in ${l//,/ }; do python3 -B $S/cmp.py $c ${OLD:-old} $k $q $W/sheet_${k}_L$q.png > $W/num_${k}_L$q.txt; tail -n 2 $W/num_${k}_L$q.txt | head -1; done; done
