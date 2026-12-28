#!/usr/bin/env bash
# tune.sh "<sets>" [boards ...]: grade again (compose, ramps, GLB) without projecting, then the named boards of stop_b.py
T=$(dirname "$(realpath "$0")"); set -e
for w in $1; do ONLY=$w python3 -B $T/compose.py | cut -c1-150; done; shift
python3 -B $T/ramps.py | grep "b1" | cut -c1-150; python3 -B $T/glb.py | tail -2
[ $# -eq 0 ] || python3 -B $T/stop_b.py "$@"
