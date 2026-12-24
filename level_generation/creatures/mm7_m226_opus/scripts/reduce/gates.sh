#!/usr/bin/env bash
# gates.sh <tag>: the gates of the lighter levels against the first installed file (work/before_reduce); logs work/reduce/gate_*.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus; C=$P/..; W=$P/work/reduce; G=$W/cand/$1/mm7_m226.glb; B=$P/work/before_reduce; export TMPDIR=$W/tmp OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"; T=$P/scripts/reduce
$PY "$C/opus_wave/check_glb.py" "$G" > "$W/gate_check.log" 2>&1 &
$PY "$P/scripts/verify_glb.py" "$G" > "$W/gate_pose.log" 2>&1 &
$PY "$T/verify.py" "$B/source_mm7_m226.glb" "$G" > "$W/gate_same.log" 2>&1 &
$PY "$T/verify.py" "$B/source_mm7_m226_sword_opus.glb" "$W/cand/$1/mm7_m226_sword_opus.glb" > "$W/gate_same_sword.log" 2>&1 &
$PY "$T/geomgate.py" "$W/old/mm7_m226.glb" "$G" > "$W/gate_geom.log" 2>&1 &
$PY "$C/claude_shared/reduction_uv_audit.py" "$G" "$B/source_mm7_m226.glb" > "$W/gate_uv.log" 2>&1 &
wait; [[ ${2:-} == quick ]] && exit 0
for l in LOD1 LOD2 LOD3; do /snap/bin/blender --background --factory-startup --threads 2 --python "$C/opus_wave/see_through.py" -- "$G" $l > "$W/gate_see_$l.log" 2>&1 & done; wait; echo GATESDONE
