#!/usr/bin/env bash
# gates.sh <candidate folder>: gates of the reduced levels against work/before_reduce; logs work/reduce/gate_*.log
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m456_opus; G=$1/mm8_m456.glb; L=$P/work/reduce; B=$P/work/before_reduce/mm8_m456_opus.glb; export TMPDIR=$L/tmp OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
$PY $C/opus_wave/check_glb.py $G > $L/gate_check.log 2>&1 &
$PY $C/opus_wave/check_glb.py $1/mm8_m456_sword.glb > $L/gate_check_sword.log 2>&1 &
$PY $P/scripts/verify_glb.py $G > $L/gate_pose.log 2>&1 &
$PY $P/scripts/reduce/verify.py $B $G > $L/gate_same.log 2>&1 &
$PY $P/scripts/same_shape.py $B $G > $L/gate_shape.log 2>&1 &
$PY $P/scripts/reduce/geomgate.py $L/cand/old/mm8_m456.glb $G > $L/gate_geom.log 2>&1 &
$PY $C/claude_shared/reduction_uv_audit.py $G $B > $L/gate_uv.log 2>&1 &
wait; for k in check check_sword pose same shape uv geom; do echo "== $k"; tail -34 $L/gate_$k.log | cut -c1-330; done
