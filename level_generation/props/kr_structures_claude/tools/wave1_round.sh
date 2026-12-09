#!/bin/bash
# Round 2 (stint 3): rebuild structures and set pieces (cap 4), install, check, test field build, capture, sheets.
set -u
P=/home/pjasicek/github/OpenYAMM/level_generation/props/kr_structures_claude
R=/home/pjasicek/github/OpenYAMM
cd $P
echo "== build $(date +%H:%M)"
tools/build_structures.sh models/wave1_structures.py setpieces/wave1_kit_c.py 2>&1 | grep -E "wrote|EXPORTED|Error|Traceback" | cut -c60-220
tools/p_heavy.sh 4 /snap/bin/blender -b --factory-startup --python setpieces/wave1_rind3.py -- fin 2>&1 | grep -E "EXPORTED|Error|Traceback" | cut -c60-220
echo "== install $(date +%H:%M)"
cd $R && $P/tools/install.sh kr_radiator_fin kr_radiator_fin_door kr_pressure_tank kr_ice_spike 2>&1 | grep -v "^Model cook"
cd $P
echo "== overlap $(date +%H:%M)"
python3 tools/overlap_check.py testfield/gen.py 2>&1 | tail -1
python3 tools/overlap_check.py ../../projects/web_world2/kore/maps/firstleaf/gen.py 2>&1 | tail -1
echo "== field $(date +%H:%M)"
(cd testfield && ./build.sh 2>&1 | grep -E "^warning|^built|rror" | cut -c1-220)
echo "== capture $(date +%H:%M)"
testfield/capture.sh 120 2>&1 | tail -2
tools/wave1_sheet.sh
echo "== looks $(date +%H:%M)"
tools/look.sh export/kr_radiator_fin.glb export/kr_radiator_fin_door.glb export/kr_pressure_tank.glb export/kr_ice_spike.glb | grep LOOK
python3 tools/contact.py rind d01
echo "== done $(date +%H:%M)"
