#!/usr/bin/env bash
# tv.sh <px> <glb> <out> <tiers> spec...: textured pictures (tview.py) as a heavy job
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus; px=$1; shift; export TMPDIR=$P/work/tmp
LOCAL=1 bash $P/../opus_wave/wave_heavy.sh h 6 env FLAT=${FLAT:-} NONORM=${NONORM:-} CULL=${CULL:-} MAPS=${MAPS:-} NOCOPY=${NOCOPY:-} PX=$px NOSHADOW=${NOSHADOW:-} /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/tview.py -- "$@" 2>&1 | grep "VIEW\|Error\|line "
