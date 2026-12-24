#!/usr/bin/env bash
# gates.sh <glb>: the gates of the reduced levels; logs work/reduce/gate_*.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; C=$P/..; G=$1; L=$P/work/reduce; B=$L/before/source_mm7_m218.glb; export TMPDIR=$L/tmp OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
$PY "$C/opus_wave/check_glb.py" "$G" > "$L/gate_check.log" 2>&1 &
$PY "$P/scripts/verify_glb.py" "$G" > "$L/gate_pose.log" 2>&1 &
$PY "$P/scripts/reduce/verify.py" "$B" "$G" > "$L/gate_same.log" 2>&1 &
$PY "$P/scripts/reduce/geomgate.py" "$B" "$G" > "$L/gate_geom.log" 2>&1 &
$PY "$C/claude_shared/reduction_uv_audit.py" "$G" "$B" > "$L/gate_uv.log" 2>&1 &
"$C/opus_wave/heavy3.sh" 12 bash "$P/scripts/reduce/see.sh" "$G"
wait; for k in check pose same uv; do echo "== $k"; tail -14 "$L/gate_$k.log" | cut -c1-260; done
for l in LOD1 LOD2 LOD3; do echo "== $l installed, then new"; grep "^SEE" "$P/work/logs/fin_see_$l.log" | cut -c1-230; grep "^SEE\|Error" "$L/gate_see_$l.log" | cut -c1-230; done
