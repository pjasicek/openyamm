#!/usr/bin/env bash
# vestrun.sh <tag>: new vest from the outline to work/<tag>.npz and parts/Vest.npz, then skin and rig
S="$(cd "$(dirname "$0")" && pwd)"; L="$S/../work/tmp"
bash "$S/build.sh" skin & k=$!
python3 "$S/cloth_in.py" > "$L/ci.log" 2>&1 && LOCAL=1 bash "$S/sims.sh" vest "$1" loose=.10 bend=.4 over=p5.npz > "$L/$1.log" 2>&1
python3 "$S/garment.py" vest "$1" > "$L/b_vest.log" 2>&1; wait $k
bash "$S/build.sh" rig "${2:-4950}"
