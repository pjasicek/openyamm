#!/bin/bash
# checks.sh: every check of the finished state, in groups of parallel jobs -> work/logs/checks.txt (ends "CHECK fin"). Needs a fresh export/ (gates.sh reads it); loops and flips on export/.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m270_opus; S=$P/scripts; L=$P/work/logs; K=$L/ck; mkdir -p $K; export OMP_NUM_THREADS=2; V=$C/claude_shared/gltf_venv/bin/python
r() { n=$1; shift; "$@" > $K/$n.txt 2>&1; }
py() { n=$1; shift; r $n python3 -W ignore -B "$@"; }
W=1.23 J=1.55 bash $S/gates.sh > $L/gates.txt 2>&1
py stretch $S/stretch.py Standing Attack Walking Jog Hit Fidget Death Dead & py wingcut $S/wingcut.py & py cast $S/castcheck.py & py relief $S/relief.py & py fall $S/fall.py & wait
py hand $S/handbelt.py & py cover $S/cover.py & py quarter $S/quarter.py & py skprof $S/check/skprof.py $P/work & py jag $S/jag.py & py contact $S/contact.py & wait
py slits $S/slits.py & py through $S/through.py & wait
py keep $S/check/keep.py & r loops $V -B $C/opus_wave/leadg_loops.py $P/export/mm7_m270.glb & r flips $V -B $C/opus_wave/leadg_flips.py $P/export/mm7_m270.glb 60 & wait
py halfskirt $S/check/halfskirt.py & py castprof $S/check/castprof.py & wait
py lining $S/check/lining_look.py
py daylight $S/backface.py
for f in $K/*.txt; do echo "=== $(basename $f .txt)"; cut -c1-330 $f | tail -40; done > $L/checks.txt; echo "CHECK fin" >> $L/checks.txt
