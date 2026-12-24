#!/bin/bash
# see_through on the clay GLB, clips in four lots side by side (server first, else here)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures; G=${1:-$P/mm8_m416_opus/work/clay_body.glb}; L=$P/mm8_m416_opus/work/logs; i=0
for c in "Standing Walk2 Walking" "Jog2 Sprint Hit" "Attack Fidget" "Death Dead"; do i=$((i+1)); (bash $P/opus_wave/on_server.sh /snap/bin/blender --background --factory-startup --python $P/opus_wave/see_through.py -- $G ${2:-LOD0} $c > $L/see_$i.log 2>&1; r=$?; [ $r = 0 ] || bash $P/opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup --python $P/opus_wave/see_through.py -- $G ${2:-LOD0} $c > $L/see_$i.log 2>&1) & done; wait; grep -hi "hole\|error\|SEE\|  " $L/see_[1-4].log | grep -v "^Info\|Blender quit" | cut -c1-260
