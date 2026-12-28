#!/bin/bash
# the shared motion gates on export/mm8_m604.glb (copy of the last clay export); logs in work/logs/g_*.out
P=$(dirname "$(readlink -f "$0")"); C=$(dirname "$P"); V=$C/claude_shared/gltf_venv/bin/python; L=$P/work/logs; T=$P/work/tools; mkdir -p "$P/export"
cp --remove-destination "$P/work/clay.glb" "$P/export/mm8_m604.glb"; cp --remove-destination "$P/work/mm8_m604_sword_opus.glb" "$P/export/mm8_m604_sword_opus.glb"; "$P/py" shared_copies.py; sed -i "s/Staff/Sword/g" "$T/arm_in_body.py"; G=$P/export/mm8_m604.glb
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
"$V" "$T/energy.py" mm8_m604_opus mm8_m604.glb mm8_m604_sword_opus.glb R .98 > "$L/g_energy.out" 2>&1 &
"$V" "$T/trace.py" "$P/export" mm8_m604 Attack Sword mm8_m604_sword_opus.glb > "$L/g_trace.out" 2>&1 &
for c in Attack Hit Fidget; do "$V" "$T/arm_in_body.py" $c .98 > "$L/g_arm_$c.out" 2>&1 & done
"$V" "$T/scan.py" "$G" > "$L/g_scan.out" 2>&1 &
"$V" "$T/arm_spin.py" > "$L/g_spin.out" 2>&1 &
S=$("$V" -c "import numpy as np; d=np.load('$P/work/clips_body.npz'); print(' '.join(f'{c}:{float(d[c+\"|v\"][0])*float(d[c+\"|s\"][-1]):.4f}' for c in ('Walk2','Jog','Sprint')))"); echo "strides $S"
"$V" "$T/toe_drag.py" "$G" $S > "$L/g_toe.out" 2>&1 &
"$V" "$T/robe_wobble.py" "$G" Standing Walk2 Jog Sprint Attack Hit Fidget > "$L/g_wobble.out" 2>&1 &
wait; tail -n 3 "$L"/g_*.out | cut -c1-300
