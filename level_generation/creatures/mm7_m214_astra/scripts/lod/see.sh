#!/bin/bash
# see.sh <glb> [LOD1 LOD2 LOD3]: see.py on each level side by side, results work/tmp/see_<level>.{txt,npz}; through lane_e.sh local 6
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra; export SEE_OUT=${SEE_OUT:-$P/work/tmp}; G=$1; shift
for l in ${@:-LOD1 LOD2 LOD3}; do nice /snap/bin/blender --background --factory-startup --threads 1 --python $P/scripts/lod/see.py -- $G $l 2>&1 | grep "SEE\|Error\|Trace" > $SEE_OUT/see_$l.txt & done; wait; grep -h "SEE Elf" $SEE_OUT/see_LOD*.txt
