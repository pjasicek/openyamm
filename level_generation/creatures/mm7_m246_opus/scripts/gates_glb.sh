#!/usr/bin/env bash
# gates_glb.sh <glb> [LOD ...]: shared see_through.py per LOD, look_check.py and gait_gate.py on a finished GLB -> work/logs/st_<LOD>.txt, look_check.txt, gait_gate.txt
P=$(realpath "$(dirname "$0")/.."); C=$P/..; W=$C/opus_wave; L=$P/work/logs; g=$1; shift; export TMPDIR=$P/work/tmp
bl() { $W/on_server.sh /snap/bin/blender --background --factory-startup --threads 4 "$@"; c=$?; [[ $c == 75 ]] && { $W/heavy3.sh 6 /snap/bin/blender --background --factory-startup --threads 4 "$@"; c=$?; }; return $c; }
for l in ${*:-LOD0 LOD1 LOD2 LOD3}; do bl --python $W/see_through.py -- $g $l > $L/st_$l.txt 2>&1 & done
bl --python $C/claude_shared/look_check.py -- $g $P/review/look_check.png --neck B_Neck --head B_Head --clip Standing > $L/look_check.txt 2>&1 &
$C/claude_shared/gltf_venv/bin/python $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m246.glb --candidate $g --set walking=Walking --set run=Jog --set sprint=Sprint --set stride_length=1.3035 --set run_stride_length=2.8785 --set sprint_stride_length=4.4423 > $L/gait_gate.txt 2>&1 &
wait; for f in ${*:-LOD0 LOD1 LOD2 LOD3}; do echo "== $f"; grep -v "Fra:\|Blender\|^$\|Saved" $L/st_$f.txt | tail -5 | cut -c1-500; done; for f in look_check gait_gate; do echo "== $f"; grep -v "Fra:\|Blender\|^$\|Saved" $L/$f.txt | tail -18 | cut -c1-300; done
