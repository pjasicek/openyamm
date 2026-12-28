#!/usr/bin/env bash
# leadj_film.sh <model> <body.glb> <out dir> <clip,clip|all> [held.glb node]: lead J's films of one GLB: the blow from the victim's eyes and three-quarter, every named clip from the side.
# Views run side by side inside one place of wave_heavy.sh. Sheets in <out dir>/{front,quarter,side}/.
set -u
D="$(cd "$(dirname "$0")" && pwd)"; M=$1; G=$2; O=$3; C=$4; shift 4
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$D/wave_heavy.sh" j 6 env STEP="${STEP:-2}" FOCUS="${FOCUS:-}" FRAMES="${FRAMES:-}" "$0" "$M" "$G" "$O" "$C" "$@"; fi
BL=/snap/bin/blender; [ -x "$BL" ] || BL=blender
mkdir -p "$O/front" "$O/quarter" "$O/side"
f() { "$BL" -b --factory-startup -t 2 --python-exit-code 1 -P "$D/leadg_film.py" -- "$G" "$O/$1" "$C" "${STEP:-2}" "$2" "${@:3}" > "$O/$1.log" 2>&1; }
f front 0:6 "$@" & a=$!
f quarter 35:12 "$@" & b=$!
f side 270:3 "$@" & c=$!
r=0; for p in $a $b $c; do wait $p || r=1; done
grep -hE '^(SHEET|[A-Z][A-Za-z]*Error)' "$O"/{front,quarter,side}.log | cut -c1-200
exit $r
