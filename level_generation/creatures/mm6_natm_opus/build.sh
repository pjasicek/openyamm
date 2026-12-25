#!/bin/bash
# everything up to the rigged game mesh; build.sh [first step: body sculpt garments low rig_mesh relax; relax needs work/clips_body.npz]
D=$(dirname "$(readlink -f "$0")"); on=${1:-body}; go=0
for s in body sculpt garments low rig_mesh relax; do [[ $s == "$on" ]] && go=1; [[ $go == 0 ]] || { echo "== $s"; "$D/py" $s.py || exit 1; }; done
