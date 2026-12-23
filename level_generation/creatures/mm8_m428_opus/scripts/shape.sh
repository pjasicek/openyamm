#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
# only the mesh changed, clips stay: low, rig, holes, gates
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; $S/bl.sh low.py | grep LOW | cut -c1-500 || exit 1; $S/bl.sh rig_mesh.py | grep RIG; TAIL=90 LIMIT=560 $S/bl.sh see.py | head -${N:-16} 
