#!/usr/bin/env bash
# clips.py, then the hand gate with one process per clip (seconds, not minutes)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus; cd $P
[ "${1:-}" = gate ] || ../claude_shared/gltf_venv/bin/python -W ignore scripts/clips.py 2>&1 | grep -v "RuntimeWarn\|frozen site" | grep -i "error\|Trace\|line\|Attack\|Hit\|death roll" | cut -c1-260
printf "%s\n" Standing Walking Running Sprint Attack Hit Fidget Look Death Dead | xargs -P 5 -I{} sh -c "scripts/shim/blender --background --factory-startup --threads 2 --python scripts/hand_gate.py -- {} > work/logs/hg_{}.log 2>&1"
for k in Standing Walking Running Sprint Attack Hit Fidget Look Death Dead; do grep "^==\|^   \|Error" work/logs/hg_$k.log | cut -c1-420; done
