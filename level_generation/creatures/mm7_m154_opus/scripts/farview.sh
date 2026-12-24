#!/usr/bin/env bash
# farview.sh <out.png>: LOD2 and LOD3 with their own maps, large (hem, hands, face)
P=$(realpath "$(dirname "$0")/.."); timeout 600 $P/../opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup --threads 6 --python $P/scripts/farview.py -- $P/export/mm7_m154.glb $1 2>&1 | grep "^FAR\|rror"
