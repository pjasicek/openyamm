#!/usr/bin/env bash
# build.sh <tag> <level ...>: a candidate -> work/reduce/cand/<tag>/mm8_m456.glb (+ sword). Levels not named keep the triangles of folder FROM (default work/lod, the approved light levels). Budgets and weights through LOD_SET, LOD_KEEP, LOD_W (lods.py), PROP_SET (props_glb.py)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m456_opus; t=$1; shift; W=$P/work/reduce/lod_$t; O=$P/work/reduce/cand/$t; mkdir -p $W $O $P/work/reduce/tmp; export TMPDIR=$P/work/reduce/tmp LOD_DIR=$W LOD_OUT=$O/mm8_m456.glb PROP_OUT=$O; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; F=${FROM:-$P/work/lod}
for k in LOD0 LOD1 LOD2 LOD3 S0 S1 S2 S3; do case " $* " in *" $k "*) ;; *) [ -f $F/$k.npz ] && [ $F != $W ] && cp $F/$k.npz $W/;; esac; done
$PY $P/scripts/lods.py "$@" > $P/work/reduce/build_$t.log 2>&1 || { tail -5 $P/work/reduce/build_$t.log; exit 1; }
if [ -n "$PROP_SET" ]; then $PY $P/scripts/props_glb.py >> $P/work/reduce/build_$t.log 2>&1 || { tail -5 $P/work/reduce/build_$t.log; exit 1; }; mv $O/mm8_m456_sword_opus.glb $O/mm8_m456_sword.glb; else cp ${SWORD:-$P/work/before_reduce/mm8_m456_sword_opus.glb} $O/mm8_m456_sword.glb; fi
$PY $P/scripts/reduce/count.py $W; grep "^Sword\|have" $P/work/reduce/build_$t.log | cut -c1-200; ls -la $O | tail -2
