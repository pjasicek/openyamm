#!/usr/bin/env bash
# gates.sh <candidate folder>: gates of the reduced levels against work/before_reduce; logs work/reduce/gate_*.log
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m410_opus; G=$1/mm7_m410.glb; L=$P/work/reduce; B=$P/work/before_reduce; export TMPDIR=$L/tmp OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
$PY $C/opus_wave/check_glb.py $G > $L/gate_check.log 2>&1 &
$PY $C/opus_wave/check_glb.py $1/mm7_m410_dagger_opus.glb > $L/gate_check_dagger.log 2>&1 &
$PY $P/scripts/verify_glb.py $G > $L/gate_pose.log 2>&1 &
$PY $P/scripts/reduce/verify.py $B/mm7_m410.glb $G > $L/gate_same.log 2>&1 &
$PY $C/opus_wave/same_but_lods.py $B/mm7_m410.glb $G > $L/gate_lods.log 2>&1 &
$PY $C/opus_wave/same_but_lods.py $B/mm7_m410_dagger_opus.glb $1/mm7_m410_dagger_opus.glb > $L/gate_lods_dagger.log 2>&1 &
$PY $P/scripts/reduce/geomgate.py $B/mm7_m410.glb $G > $L/gate_geom.log 2>&1 &
$PY $P/scripts/gait_rows.py $P/work/cand/actors_new.yml $G > $L/gate_feet.log 2>&1 &
($PY $C/claude_shared/gait_gate.py $G; echo "gait_gate exit $?") > $L/gate_gait.log 2>&1 &
wait; for k in check check_dagger pose same lods lods_dagger geom feet gait; do echo "== $k"; tail -${2:-34} $L/gate_$k.log | cut -c1-330; done; for f in $B/mm7_m410.glb $G; do $PY $C/opus_wave/stand_height.py $f 112.3; done
