#!/bin/bash
# body clips, then what hangs; logs in work/tmp
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus
$P/py clips.py "$@" > $P/work/tmp/clips.log 2>&1 || { tail -5 $P/work/tmp/clips.log; echo CLIPS FAILED; exit 1; }
CAP=6 $P/py hang.py > $P/work/tmp/hang.log 2>&1 || { tail -8 $P/work/tmp/hang.log | cut -c1-600; echo HANG FAILED; exit 1; }
grep -v pelvis $P/work/tmp/hang.log | cut -c1-520
