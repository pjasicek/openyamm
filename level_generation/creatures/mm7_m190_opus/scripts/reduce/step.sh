#!/usr/bin/env bash
# step.sh <source.glb> <level 1|2|3> <choice, e.g. L2_1900> [out.glb]: one colour level of the dwarf from the triangles rd.py chose, normals fitted; in work/reduce/cand/<choice>.glb
set -e; S=$(cd "$(dirname "$0")" && pwd); P=$(cd "$S/../.." && pwd); T=$P/../mm7_m170_opus/scripts/reduce; V=$P/../lod_repair_claude/venv/bin/python; W=$P/work/reduce; J=$T/m190.json; o=${4:-$W/cand/$3.glb}; export TMPDIR=$P/work/tmp OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 LOD_CURVATURE_WEIGHT=0
if [[ $2 == 1 ]]; then PICK=$J:$W/rd/$3.json $V -B $T/build_rd.py $1 M190 $W/cand/raw_LOD1.glb 1:0.4 | grep -E "BUILT|LOD1|normals" | tail -3; $V -B $T/fit_normals.py $J $W/before/source_mm7_m190.glb $W/cand/raw_LOD1.glb $o 1 | tail -1
else $V -B $S/far_rd.py $J $1 $2 $W/rd/$3.json $o | grep -v "^LOD1\|over a chart"; fi
