#!/usr/bin/env bash
# gates.sh <glb> [LOD...] : checker, gait gate, see-through (one job per clip) -> work/logs/gate_gait.log, see_<LOD>_<clip>.log
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m274_opus; W=$D/../opus_wave; C=$D/../claude_shared; export TMPDIR=$D/work/tmp OPENBLAS_NUM_THREADS=2; g=$1; shift; PY="$C/gltf_venv/bin/python -W ignore -B"
$PY $W/check_glb.py $g; $PY $D/scripts/verify_glb.py $g 2>&1 | tail -12
$PY $C/postprocess/gait_gate.py --world mm7 --model mm7_m274.glb --candidate $g --set walking=Walking --set run=Jog --set stride_length=1.294 --set run_stride_length=1.846 > $D/work/logs/gate_gait.log 2>&1 & pg=$!
pids=(); for L in ${@:-LOD0}; do for c in "Standing Walking" "Jog Hit" Attack Strike Cast Fidget Death; do
( A=(/snap/bin/blender --background --factory-startup --threads 2 --python-exit-code 1 --python $W/see_through.py -- $g $L $c); l="$D/work/logs/see_${L}_${c// /_}.log"; $D/scripts/job.sh 4 "$l" "${A[@]}" ) & pids+=($!)
done; done; f=0; for p in ${pids[@]}; do wait $p || f=$((f+1)); done; echo "see-through jobs failed: $f"; wait $pg; echo "gait gate exit $?"
tail -25 $D/work/logs/gate_gait.log; for L in ${@:-LOD0}; do echo "== $L"; cat $D/work/logs/see_${L}_*.log | grep "M274\|Error" | cut -c1-330; done
