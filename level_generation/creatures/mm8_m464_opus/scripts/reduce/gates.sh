#!/usr/bin/env bash
# gates.sh <glb> <before.glb> <out folder>: see-through on every level in all clips, new and old, on the bench server, then the open back faces
O=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave; C=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m464_opus/scripts/reduce; mkdir -p $3
cat > $3/see.sh <<S
for t in new:$1 old:$2; do for l in LOD0 LOD1 LOD2 LOD3; do timeout 1500 blender -b --factory-startup --threads 1 -P $O/see_through.py -- \${t#*:} \$l > $3/see_\${t%%:*}_\$l.txt 2>&1 & done; done; wait
S
$O/on_server.sh bash $3/see.sh || echo "server exit $?"
CAP=6 $O/on_server.sh bash $C/cover01.sh $1 || echo "server exit $?"
