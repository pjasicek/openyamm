#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
# the whole model from the hair on, all clips, gates, strips, holes. LOG in work/logs/all.txt
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}
[ -n "$HAIR" ] && $S/bl.sh hair.py; [ -n "$DRESS" ] && $S/bl.sh dress.py | tail -1
$S/mesh.sh > $P/work/logs/hm 2>&1; grep "LOW\|RIG\|Error" $P/work/logs/hm | cut -c1-600
$S/anim.sh; TAIL=70 LIMIT=560 $S/bl.sh see.py &
$S/bl.sh strip.py $P/review/cull_head.png Standing 1 rows=hf,hs,hq,hr cell=560 > /dev/null; wait
