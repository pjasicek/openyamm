#!/usr/bin/env bash
# tv.sh <px> <out> <tiers> spec...: tview.py in a heavy place; the variables stand in the command, because the bench server does not get the caller's
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; export TMPDIR=$P/work/tmp; px=$1; shift
bash $P/../opus_wave/wave_heavy.sh g 6 env PX=$px ${EYE:+EYE=$EYE} ${DARK:+DARK=$DARK} ${DEC:+DEC=$DEC} /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python $P/scripts/tview.py -- "$@" 2>&1 | grep "VIEW\|Error\|line "
