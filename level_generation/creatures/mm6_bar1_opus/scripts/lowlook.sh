#!/bin/bash
# builds the game mesh and, only when that worked, three pictures of it
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus
$P/py low.py > $P/work/tmp/low.log 2>&1 || { tail -5 $P/work/tmp/low.log | cut -c1-400; echo BUILD FAILED; exit 1; }
tail -14 $P/work/tmp/low.log | cut -c1-420
TINT=1 $P/py look.py work/tmp/l1.png front,left,back,tq .86 1.8 low > /dev/null
TINT=1 RES=1000 COLS=4 $P/py look.py work/tmp/l2.png front,btq,left,tq 1.02 .7 low > /dev/null
TINT=1 RES=1000 COLS=3 $P/py look.py work/tmp/l3.png front,btq,tq 1.36 .55 low > /dev/null
ls -la --time-sync 2>/dev/null; ls -l $P/work/tmp/l1.png $P/work/tmp/l2.png $P/work/tmp/l3.png
