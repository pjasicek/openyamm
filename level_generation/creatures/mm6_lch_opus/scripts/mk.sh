#!/bin/bash
# game mesh, rig and two quick looks at them
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures; S=$D/mm6_lch_opus
$D/claude_shared/meshlab_venv/bin/python -W ignore $S/scripts/low.py > $S/work/logs/low.log 2>&1 || tail -n 5 $S/work/logs/low.log
tail -n 2 $S/work/logs/low.log; python3 $S/scripts/rig.py
python3 $S/scripts/clay.py $S/review/l_body.png s_low.npz views=front,tq,left,back zoom=body res=${1:-700} > /dev/null &
python3 $S/scripts/clay.py $S/review/l_head.png s_low.npz views=front,tq,left at=0,-.01,1.70 size=.50 res=760 > /dev/null & wait; echo done
