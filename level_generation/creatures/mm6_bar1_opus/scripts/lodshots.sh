#!/usr/bin/env bash
# lodshots.sh [levels]: the far levels close up -> work/tmp/L<n>.png and Lall.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; $P/py lodview.py
for l in ${@:-1 2 3}; do LOD=$l bash $P/scripts/tv.sh 700 $P/work/tmp/level$l.glb $P/work/tmp/L$l.png a Standing:0:0:0:0,-.05,1.38:.55 Standing:0:-60:0:0,0,1.05:.6 Standing:0:0:0:0,0,.65:.85 Walking:8:25:0:0,0,.62:.85; done
$P/py lodsheet.py; echo SHOTSDONE
