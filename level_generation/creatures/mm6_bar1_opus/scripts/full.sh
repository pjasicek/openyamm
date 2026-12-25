#!/bin/bash
# everything after the shape: full.sh [low] : (game mesh,) skeleton and weights, body clips, hanging pieces, gates, back faces seen, GLB. Logs in work/tmp; stops at the first failure
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; T=$P/work/tmp
step() { local n=$1; shift; "$@" > "$T/$n.log" 2>&1 || { tail -5 "$T/$n.log" | cut -c1-500; echo "$n FAILED"; exit 1; }; }
if [[ ${1:-} == low ]]; then step low "$P/py" low.py; grep "LOW\|moved" "$T/low.log" | cut -c1-120; fi
step rig "$P/py" rig_mesh.py; tail -1 "$T/rig.log"
step clips "$P/py" clips.py; tail -1 "$T/clips.log"
step all bash "$P/scripts/hangall.sh"; grep "^==\|FAILED" "$T/all.log" | cut -c1-420
step holes "$P/py" holes.py; grep -v "lifted\|busy" "$T/holes.log" | head -13 | cut -c1-260
step export "$P/py" export_clay.py; tail -3 "$T/export.log"
