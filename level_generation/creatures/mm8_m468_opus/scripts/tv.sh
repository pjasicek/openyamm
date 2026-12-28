#!/usr/bin/env bash
# tv.sh <px> <glb> <out> <tiers> spec...: tview.py through the queue
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_opus; px=$1; shift
exec bash $P/../opus_wave/wave_heavy.sh g 6 env TMPDIR=$P/work/tmp FLAT=${FLAT:-} NONORM=${NONORM:-} CULL=${CULL:-1} PX=$px NOSHADOW=${NOSHADOW:-} SUN=${SUN:-2.6} /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/tview.py -- "$@" 2>&1 | grep "VIEW\|Error\|busy\|line "
