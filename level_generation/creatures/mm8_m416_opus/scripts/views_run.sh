#!/bin/bash
# views_run.sh [set ...]: the pictures to paint over, in three processes
P=$(cd "$(dirname "$0")/.." && pwd); O=$P/../opus_wave; export TMPDIR=$P/work/tmp
one() { C="/snap/bin/blender --background --factory-startup --python-exit-code 1 --python $P/scripts/repaint_views.py -- $*"; bash $O/on_server.sh $C || { [ $? = 75 ] && bash $O/heavy3.sh 6 $C; }; }
if [ $# -gt 0 ]; then one "$@"; else one vest trousers thigh sash & one shoe arm hand glove & one face hair scarf quiver & wait; fi
