#!/bin/bash
export TMPDIR="$(cd "$(dirname "$0")/.." && pwd)/work/tmp"
# game mesh -> rig -> clips -> numbers
D=$(cd "$(dirname "$0")/.." && pwd); T=4 bash "$D/scripts/all.sh" ${STEPS-low rig_mesh}; tail -n 2 "$D/work/logs/rig_mesh.log"; HIP=${HIP-hip} bash "$D/scripts/clipall.sh" > "$D/work/logs/clipall.out" 2>&1; bash "$D/scripts/gateall.sh" > "$D/work/logs/gates.out"; grep -i "error" "$D/work/logs/clipall.out" "$D/work/logs/gates.out"; echo ROUND DONE
