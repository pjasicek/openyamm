#!/usr/bin/env bash
# The shared see-through test on every LOD of the export, side by side -> review/see_through.txt
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; O=$P/../opus_wave; export TMPDIR=$P/work/tmp; G=$P/export/mm6_arc1.glb; j=()
run() { $O/on_server.sh timeout 1500 blender -b --factory-startup --threads 4 -P $O/see_through.py -- $G "$@" > $P/work/tmp/see_$1_$2.txt 2>&1 || $O/heavy3.sh 4 timeout 1500 /snap/bin/blender -b --factory-startup --threads 4 -P $O/see_through.py -- $G "$@" > $P/work/tmp/see_$1_$2.txt 2>&1; }
for l in LOD0 LOD1 LOD2 LOD3; do run $l Attack Hit Standing Walking & j+=($!); run $l Death Dead Fidget Running Cast & j+=($!); done; for x in ${j[@]}; do wait $x || echo "a job failed"; done
for l in LOD0 LOD1 LOD2 LOD3; do for c in Attack Death; do echo "== $l $c.."; grep -h SEE $P/work/tmp/see_${l}_$c.txt; done; done > $P/review/see_through.txt; cat $P/review/see_through.txt
