#!/usr/bin/env bash
# trial.sh <name> VAR=x ...: Death alone with other settings of final.py, into work/tmp/<name>, then the gate of 21 on every third frame
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; V=$P/../claude_shared/gltf_venv/bin/python; O=$P/work/tmp/$1; shift; mkdir -p $O; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
if env OUT=$O "$@" $V $P/scripts/final.py Death > $O/log.txt 2>&1; then BY=1 STEP=3 $V $P/scripts/through.py $O Death 2>&1 | grep -v -i warn > $O/thr.txt; else echo "final.py failed" > $O/thr.txt; fi
echo "== $O $*"; grep skirt $O/log.txt; cut -c1-250 $O/thr.txt
FIN=${O#$P/} $V $P/scripts/glb_grey.py $O/b.glb > /dev/null && $V $P/../opus_wave/motion_trace/robe_wobble.py $O/b.glb Death 2>/dev/null | grep robe | cut -c1-420
