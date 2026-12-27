#!/usr/bin/env bash
# tv.sh <px> <glb> <out> <tiers> spec...: tview.py on the server, else here with OpenGL
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp; px=$1; shift
A=(--background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/tview.py -- "$@")
bash $W/on_server.sh env PX=$px NOSHADOW=${NOSHADOW:-} LOD=${LOD:-} /snap/bin/blender "${A[@]}" 2>&1 | grep "VIEW\|LEVEL\|Error\|busy\|line " ; c=${PIPESTATUS[0]}
[[ $c == 0 ]] || PX=$px bash $W/heavy3.sh 6 /snap/bin/blender --gpu-backend opengl "${A[@]}" 2>&1 | grep "VIEW\|LEVEL\|Error\|line "
