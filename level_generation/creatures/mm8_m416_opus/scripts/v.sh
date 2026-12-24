#!/usr/bin/env bash
# view.py in Blender, on the server or here: v.sh <glb> <out.png> <tier> args...
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus; export TMPDIR=$P/work/tmp; O=$P/../opus_wave
[[ ${SERVER:-} ]] && CAP=4 $O/on_server.sh blender -b --factory-startup --threads 6 -P $P/scripts/view.py -- "$@" > $P/work/tmp/v_$(basename "$2").log 2>&1 || $O/heavy3.sh 5 /snap/bin/blender -b --factory-startup --threads 6 -P $P/scripts/view.py -- "$@" > $P/work/tmp/v_$(basename "$2").log 2>&1
grep -E "^VIEW|Error" $P/work/tmp/v_$(basename "$2").log
