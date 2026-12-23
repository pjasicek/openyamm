#!/bin/bash
export TMPDIR="$(cd "$(dirname "$0")/.." && pwd)/work/tmp"
# the modelling chain up to the detailed mesh
D=$(cd "$(dirname "$0")/.." && pwd); set -e
for s in "$@"; do "$D/py" $s.py > "$D/work/logs/$s.log" 2>&1 || { tail -5 "$D/work/logs/$s.log"; exit 1; }; tail -1 "$D/work/logs/$s.log" | cut -c1-300; done
