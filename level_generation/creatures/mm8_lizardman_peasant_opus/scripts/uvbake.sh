#!/usr/bin/env bash
# uvbake.sh: UVs of both sets (once only: frozen after the paint), geometry dumps, normal and AO bakes
P=$(dirname "$(dirname "$(readlink -f "$0")")"); export TMPDIR=$P/work/tmp LIMIT=1500; B=$P/scripts/bl.sh
for w in Head Body; do ( $B 6 uv.py $w && $B 6 geo.py $w && $B 10 bake.py $w ) & done; wait
