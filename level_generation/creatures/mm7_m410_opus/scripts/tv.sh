#!/usr/bin/env bash
# tv.sh <px> <glb> <out> <tiers> spec...: tview.py here in a heavy slot
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; export TMPDIR=$P/work/tmp; px=$1; shift
PX=$px bash $P/../opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/tview.py -- "$@" 2>&1 | grep "VIEW\|Error\|line "
