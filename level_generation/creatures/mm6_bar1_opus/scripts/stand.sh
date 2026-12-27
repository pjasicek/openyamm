#!/bin/bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus
$P/py rig_mesh.py | tail -1 && $P/py grip.py solve 2>&1 | tail -3 | cut -c1-300 && python3 $P/work/tmp/gsplit.py && $P/py clips.py Standing 2>&1 | tail -6 | cut -c1-420 && $P/py strip.py clips_body work/tmp/c1.png Standing n=1 res=900 wh=.62 views=front,right,tq size=1.9 | tail -1
