#!/usr/bin/env bash
# step.sh <source.glb> <level 1|2|3> <choice, e.g. L2_1900> [out.glb]: one colour level of the mage from the triangles rd.py chose; normals fitted to LOD0's shading. Always in work/reduce/cand/<choice>.glb unless named.
# LOD1 keeps LOD0's atlas, skirt and linings are LOD0's own and the cape is layers1.py's; LOD2 and LOD3 get the project's own unwrap (head 256 px in LOD3) and texture transfer (by part, lit hair only).
set -e; S=$(cd "$(dirname "$0")" && pwd); P=$(cd "$S/../.." && pwd); T=$P/../mm7_m170_opus/scripts/reduce; L=$P/../lod_repair_claude; V=$L/venv/bin/python; W=$P/work/reduce; J=$T/m274.json; N=M274; o=${4:-$W/cand/$3.glb}; D=$W/steps/$3; mkdir -p $D $P/work/tmp
export TMPDIR=$P/work/tmp OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 LOD_CURVATURE_WEIGHT=0; export PICK=$J:$W/rd/$3.json
if [[ $2 == 1 ]]; then $V -B $T/build_rd.py $1 $N $D/built.glb 1:0.4 | tail -3; $V -W ignore -B $P/scripts/layers1.py $D/built.glb ${CAPE:-} | tail -2; cp $D/built.glb $D/baked.glb
else $V -B $T/build_rd.py $1 $N $D/built.glb $2:0.05 | tail -2; $V -B $P/scripts/unwrap_far.py $D/built.glb $N $D 2:512,3:512 | tail -2; if [[ $2 == 3 ]]; then export ONLY3=1; fi; $V -W ignore -B $P/scripts/transfer_far.py $D/built.glb $N $D | tail -2; $V -B $L/scripts/apply_bake.py $D/built.glb $N $D $D/baked.glb $2 | tail -1; fi
$V -B $T/fit_normals.py $J $W/before/source_mm7_m274.glb $D/baked.glb $o $2 | tail -1
