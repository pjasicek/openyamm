#!/usr/bin/env bash
# tv.sh <px> <glb> <out> <tiers> spec...: tview.py on the server, else here with OpenGL
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_ratman_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp; px=$1; shift
A=(--background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/tex/tview.py -- "$@")
bash $W/on_server.sh env DECI=${DECI:-} PX=$px MAPS=${MAPS:-work/maps} NOSHADOW=${NOSHADOW:-} /snap/bin/blender "${A[@]}" 2>&1 | grep "VIEW\|Error\|busy\|line " ; c=${PIPESTATUS[0]}
[[ $c == 0 ]] || PX=$px bash $W/wave_heavy.sh h 6 /snap/bin/blender --gpu-backend opengl "${A[@]}" 2>&1 | grep "VIEW\|Error\|line "
