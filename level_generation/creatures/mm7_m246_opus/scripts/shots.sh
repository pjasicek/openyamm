#!/usr/bin/env bash
# shots.sh <blend in work/> "<name in review/> <shot.py arguments>" ...
D=$(dirname "$(realpath "$0")"); R=$(realpath "$D/.."); b=$1; shift; b2=(); for x in "$@"; do set -- $x; o=$1; shift; b2+=("$R/review/$o.png $*"); done
"$D/bl.sh" 6 shots.py "$R/work/$b.blend" "${b2[@]}" | grep SHOT
