#!/usr/bin/env bash
# final_gates.sh [glb]: every gate on the finished file, side by side; logs in work/logs/fin_*.log, summary on the screen
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; C=$P/..; G=${1:-$P/export/mm7_m218.glb}; L=$P/work/logs; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=3 OMP_NUM_THREADS=3; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
$PY "$C/opus_wave/check_glb.py" "$G" > "$L/fin_check.log" 2>&1 &
$PY "$P/scripts/verify_glb.py" "$G" > "$L/fin_verify.log" 2>&1 &
$PY "$C/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m218.glb --candidate "$G" --set walking=Walking --set run=Running --set stride_length=1.6995 --set run_stride_length=3.1027 --set sprint_stride_length=3.7969 > "$L/fin_gait1.log" 2>&1 &
$PY "$C/claude_shared/gait_gate.py" "$G" > "$L/fin_gait2.log" 2>&1 &
$PY "$C/claude_shared/reduction_uv_audit.py" "$G" "$P/work/lod0.glb" > "$L/fin_uv.log" 2>&1 &
$PY "$C/claude_shared/texture_quality.py" "$G" > "$L/fin_tex.log" 2>&1 &
$PY "$C/mm8_m656_opus/scripts/wax.py" "$G" > "$L/fin_wax.log" 2>&1 &
for l in LOD0 LOD1 LOD2 LOD3; do "$C/opus_wave/heavy3.sh" 5 /snap/bin/blender --background --factory-startup --threads 3 --python "$C/opus_wave/see_through.py" -- "$G" $l > "$L/fin_see_$l.log" 2>&1 & done
wait
for k in check verify gait1 gait2 uv tex wax; do echo "== $k"; tail -${TAIL:-18} "$L/fin_$k.log" | cut -c1-230; done; for l in LOD0 LOD1 LOD2 LOD3; do echo "== $l"; grep "^SEE\|Error" "$L/fin_see_$l.log" | cut -c1-230; done
