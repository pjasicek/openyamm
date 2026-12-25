#!/usr/bin/env bash
# gates.sh: every gate on export/ (G, SWORD: other files) against work/before_reduce -> work/reduce/gate_*.log
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m432_opus; L=$P/work/reduce; G=${G:-$P/export/mm8_m432.glb}; B=$P/work/before_reduce/mm8_m432.glb; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=2; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"; S=mm8_m432_sword_opus.glb; X=${SWORD:-$P/export/$S}
$PY $C/opus_wave/check_glb.py $G > $L/gate_check.log 2>&1
$PY $C/opus_wave/check_glb.py $X > $L/gate_check_sword.log 2>&1
$PY $P/scripts/verify_glb.py $G > $L/gate_pose.log 2>&1
$PY $C/opus_wave/same_but_lods.py $B $G > $L/gate_same.log 2>&1
$PY $C/opus_wave/same_but_lods.py $P/work/before_reduce/$S $X > $L/gate_same_sword.log 2>&1
$PY $P/scripts/reduce/verify.py $B $G > $L/gate_verify.log 2>&1
$PY $P/scripts/reduce/geomgate.py $B $G > $L/gate_geom.log 2>&1
$PY $C/claude_shared/reduction_uv_audit.py $G $B > $L/gate_uv.log 2>&1
$PY $C/opus_wave/stand_height.py $B 143.97 $G 143.97 > $L/gate_height.log 2>&1
for k in check check_sword pose same same_sword verify geom uv height; do echo "== $k"; tail -${N:-30} $L/gate_$k.log | cut -c1-330; done
