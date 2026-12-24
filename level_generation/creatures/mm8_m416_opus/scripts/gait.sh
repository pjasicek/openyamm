#!/bin/bash
# both gait gates on work/clay.glb; tier A binding (run Walking) and tier B/C binding (run Jog2)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures; V=$P/claude_shared/gltf_venv/bin/python; G=$P/mm8_m416_opus/work/clay.glb
$V -W ignore $P/claude_shared/gait_gate.py $G; echo "bob gate exit $?"
for r in Walking Jog2; do $V -W ignore $P/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m416.glb --candidate $G --set walking=Walk2 --set run=$r --set sprint=Sprint > $P/mm8_m416_opus/work/logs/gait_$r.log 2>&1; echo "stride gate run=$r exit $?"; grep -A40 "^1. stride" $P/mm8_m416_opus/work/logs/gait_$r.log; done
