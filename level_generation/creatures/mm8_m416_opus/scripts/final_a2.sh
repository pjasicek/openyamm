#!/bin/bash
# rig, clips, every check and board of STOP A2 in one go
cd "$(dirname "$0")/.."; ./py rig_mesh.py; bash scripts/allclips.sh | tail -1 | cut -c1-120; grep -h "deep\|CLASH [1-9]\|Error" work/logs/k_*.log work/logs/c_*.log; bash scripts/stopa.sh
grep -h "holes" work/logs/see_glb.log; tail -1 work/logs/check_glb.log; grep "exit" work/logs/gait.log; grep "FAIL" work/logs/gait_*.log | cut -c1-140; echo "head turns clear: $(grep -c 'clear at' work/logs/look.log) of 8"; tail -1 work/logs/clash.log; ./py poke.py | grep -v "mm 0 " | cut -c1-90; ./py pit.py; ./py ends.py | cut -c1-120
