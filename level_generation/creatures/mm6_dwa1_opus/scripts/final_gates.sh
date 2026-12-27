#!/usr/bin/env bash
# final_gates.sh: every gate on export/mm6_dwa1.glb -> work/logs/fin_*.log
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm6_dwa1_opus; G=$P/export/mm6_dwa1.glb; L=$P/work/logs; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
$PY $C/opus_wave/check_glb.py $G > $L/fin_check.log 2>&1; grep -c FAIL $L/fin_check.log; tail -25 $L/fin_check.log | cut -c1-200
$PY $C/claude_shared/gait_gate.py $G > $L/fin_gait.log 2>&1; echo "gait gate exit $?"; tail -4 $L/fin_gait.log
$PY $C/claude_shared/postprocess/gait_gate.py --world mm6 --model mm6_dwa1.glb --candidate $G --set walking=Walk2 --set run=Run2 --set sprint=Sprint --set scale=102.8 --set stride_length=.9592 --set run_stride_length=1.522 --set sprint_stride_length=2.0055 > $L/fin_stride.log 2>&1; echo "stride gate exit $?"; tail -3 $L/fin_stride.log
for l in LOD0 LOD1 LOD2 LOD3; do bash $C/opus_wave/heavy3.sh 4 /snap/bin/blender --background --factory-startup --threads 2 --python $C/opus_wave/see_through.py -- $G $l > $L/fin_see_$l.log 2>&1 & done; wait
for l in LOD0 LOD1 LOD2 LOD3; do echo "== $l"; grep -i "^SEE\|Error\|total\|holes" $L/fin_see_$l.log | cut -c1-260 | tail -5; done
$PY - $G <<'E2'
import sys, json, struct, numpy as np
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); print('clips', {a['name']: round(max(d['accessors'][s['input']]['max'][0] for s in a['samplers']), 3) for a in d['animations']})
print('meshes', [(m['name'], sum(d['accessors'][p['indices']]['count'] // 3 for p in m['primitives'])) for m in d['meshes']]); print('nodes', [x.get('name') for x in d['nodes'] if x.get('name') in ('Axe', 'Dwarf', 'DwarfRoot', 'B_Neck', 'B_Head', 'B_Spine')])
E2
