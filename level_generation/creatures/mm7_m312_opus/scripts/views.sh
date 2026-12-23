#!/usr/bin/env bash
# views.sh : flat colours and the 40 renders for the paint-over
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus; export TMPDIR=$D/work/tmp; python3 $D/scripts/flat.py || exit 1; p=()
for s in "face curls handl handr shears" "dress apron sleevel sleever shoes"; do /snap/bin/blender --background --factory-startup --threads 5 --python-exit-code 1 --python $D/scripts/repaint_views.py -- $s > "$D/work/logs/views_${s%% *}.log" 2>&1 & p+=($!); done
r=0; for x in ${p[@]}; do wait $x || r=1; done; grep -h "^SET\|Error" $D/work/logs/views_*.log; exit $r
