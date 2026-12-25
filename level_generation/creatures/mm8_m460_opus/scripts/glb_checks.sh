#!/bin/bash
# the Blender checks on a GLB: see_through.py per clip and look_check.py. glb_checks.sh <glb>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m460_opus; C=$P/..; G=$1; export TMPDIR=$P/work/tmp; X=/snap/bin/blender
$X -b --factory-startup -t 4 -P $C/opus_wave/see_through.py -- "$G" > $P/work/logs/see.log 2>&1 &
$X -b --factory-startup -t 4 -P $C/claude_shared/look_check.py -- "$G" $P/review/look_check.png --turns "0,0;25,0;-25,0;25,-15;-25,-15;25,15;-25,15;0,-15" > $P/work/logs/look.log 2>&1 &
wait; grep SEE $P/work/logs/see.log | cut -c1-330; tail -1 $P/work/logs/look.log
