#!/usr/bin/env bash
# shape_gates.sh: contact and coverage on the clay export, before UVs are frozen; then the sculpt for the paint (detail.py)
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/scripts; T=$S/../work/tmp
export NATF_DIR=export NATF_REPORT=../work/tmp/shape OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=2; mkdir -p $T/shape
python3 $S/contact.py > $T/contact.log 2>&1 & a=$!
NATF_BEFORE=work/stop_b_keep/export python3 $S/bare.py > $T/bare.log 2>&1 & b=$!
python3 $S/detail.py > $T/detail.log 2>&1; echo "detail $?"
wait $a; echo "contact $?"; wait $b; echo "bare $?"
python3 $S/exposure_uv.py > $T/exposure.log 2>&1; echo "exposure $?"
