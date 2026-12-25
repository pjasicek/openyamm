#!/usr/bin/env bash
# gates.sh [glb] [axe]: every gate on the lighter candidate (default work/reduce/mm6_dwa1.glb), compared with work/before_reduce -> work/reduce/logs/*.log. After final_gates.sh.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm6_dwa1_opus; G=${1:-$P/work/reduce/mm6_dwa1.glb}; X=${2:-$P/work/reduce/mm6_dwa1_axe_opus.glb}; B=$P/work/before_reduce/mm6_dwa1.glb; L=$P/work/reduce/logs; mkdir -p $L; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
$PY $C/opus_wave/check_glb.py $G > $L/fin_check.log 2>&1; grep -c FAIL $L/fin_check.log; tail -25 $L/fin_check.log | cut -c1-200
$PY $C/claude_shared/gait_gate.py $G > $L/fin_gait.log 2>&1; echo "gait gate exit $?"; tail -4 $L/fin_gait.log
$PY $C/claude_shared/postprocess/gait_gate.py --world mm6 --model mm6_dwa1.glb --candidate $G --set walking=Walk2 --set run=Run2 --set sprint=Sprint --set scale=102.8 --set stride_length=.9592 --set run_stride_length=1.522 --set sprint_stride_length=2.0055 > $L/fin_stride.log 2>&1; echo "stride gate exit $?"; tail -3 $L/fin_stride.log
for l in LOD0 LOD1 LOD2 LOD3; do bash $C/opus_wave/heavy3.sh 4 /snap/bin/blender --background --factory-startup --threads 2 --python $C/opus_wave/see_through.py -- $G $l > $L/fin_see_$l.log 2>&1 & done; wait
for l in LOD0 LOD1 LOD2 LOD3; do echo "== $l"; grep -i "^SEE\|Error\|total\|holes" $L/fin_see_$l.log | cut -c1-260 | tail -5; done
echo "== winding"; $PY $P/scripts/winding_glb.py $G $X
echo "== every frame of every clip"; for l in 0 1 2 3; do $PY $P/scripts/reduce/holes.py $l old=$B new=$G | sed 's/np.str_//g' > $L/holes_$l.log; grep "^LOD" $L/holes_$l.log; done
echo "== UV charts"; $PY $C/claude_shared/reduction_uv_audit.py $G $B > $L/uv.log 2>&1; tail -25 $L/uv.log | cut -c1-220
echo "== what stayed the same"; $PY $P/scripts/reduce/verify.py $B $G | tee $L/verify.log | cut -c1-420
sha256sum $G $X
