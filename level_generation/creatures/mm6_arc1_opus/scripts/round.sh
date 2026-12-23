#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus/work/tmp
# round.sh: all.sh, then the gate for every clip and two attack strips; everything into work/logs/round.txt
D=$(dirname "$(realpath "$0")"); L=$D/../work/logs/round.txt
{ [ "$1" = clips ] && TAIL=60 bash "$D/bl.sh" "py:clips.py" || bash "$D/all.sh"
TAIL=60 bash "$D/bl.sh" "gate.py Attack" -- "gate.py Standing Walking Running Fidget" -- "gate.py Hit Death" "strip.py work/s_c.png Attack:back:.13,.2,.27,.36,.5,.67,.8,.9,1.0,1.07,1.2 Attack:-140/20:.13,.2,.27,.36,.5,.67,.8,.9,1.0,1.07,1.2 Attack:right:.13,.2,.27,.36,.5,.67,.8,.9,1.0,1.07,1.2 Attack:tqr:.13,.2,.27,.36,.5,.67,.8,.9,1.0,1.07,1.2 zoom=.9,.9,1.3" "strip.py work/s_d.png Attack:-60/0:.27,.33,.36,.5,.63,.7,.8,1,1.03,1.07 Attack:30/0:.27,.33,.36,.5,.63,.7,.8,1,1.03,1.07 Attack:top:.27,.33,.36,.5,.63,.7,.8,1,1.03,1.07 at=B_R_Hand zoom=.34,.34,0"; } > "$L" 2>&1
