#!/usr/bin/env bash
# all.sh [ao] [noproject]: occlusion again | every painted picture onto the texels, merge, compose (in parallel), ramps, GLB, close-ups
T=$(dirname "$(realpath "$0")"); L=$(readlink -f $T/../../../work/tex/logs); set -e
par() { local ps=() r=0; for c in "$@"; do $c > "$L/par_${#ps[@]}.log" 2>&1 & ps+=($!); done; for p in "${ps[@]}"; do wait $p || r=1; done; for i in "${!ps[@]}"; do tail -${K:-3} "$L/par_$i.log" | cut -c1-160; done; return $r; }
[[ " $* " != *" ao "* ]] || TH=6 bash $T/steps.sh "bake.py Body ao | bake.py Head ao"
if [[ " $* " != *" noproject "* ]]; then
    K=2 par "python3 -B $T/project.py face beard nape cap" "python3 -B $T/project.py vest fleece cuffs sleeves" "python3 -B $T/project.py shirt trousers bracers belt" "python3 -B $T/project.py hands boots club"
    K=2 par "python3 -B $T/merge.py Body" "python3 -B $T/merge.py Head" "python3 -B $T/merge.py Club"
fi
K=14 par "env ONLY=Body python3 -B $T/compose.py" "env ONLY=Head python3 -B $T/compose.py" "env ONLY=Club python3 -B $T/compose.py"
python3 -B $T/ramps.py | grep middle | cut -c1-150; python3 -B $T/glb.py | tail -2; python3 -B $T/look.py
