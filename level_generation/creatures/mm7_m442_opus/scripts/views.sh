#!/usr/bin/env bash
# views.sh [set...]: pictures for the painter, on the second machine, here if it is busy
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; "$P/../opus_wave/on_server.sh" /snap/bin/blender --background --factory-startup --threads 6 --python "$P/scripts/repaint_views.py" -- "$@" > $P/work/logs/views.log 2>&1; c=$?
[[ $c == 75 ]] && { LIMIT=1200 "$P/scripts/b.sh" "repaint_views.py $*" > $P/work/logs/views.log 2>&1; c=$?; }; grep -E "^SET|rror" $P/work/logs/views.log; exit $c
