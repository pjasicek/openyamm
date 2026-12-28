#!/bin/bash
# holes.sh <glb> <out> [clip...]: the shared see-through check on LOD0
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; G=$1; O=$2; shift 2
bash $C/opus_wave/lane_e.sh local 4 /snap/bin/blender --background --factory-startup -P $C/opus_wave/see_through.py -- $G LOD0 "$@" > $O 2>&1
