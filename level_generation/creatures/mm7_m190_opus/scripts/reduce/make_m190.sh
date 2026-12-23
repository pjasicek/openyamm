#!/usr/bin/env bash
# make_m190.sh [out.glb]: the reduced dwarf from the heavy file of before 23 Dec 2026 (work/reduce/before/source_mm7_m190.glb, sha256 ceb4e6b1...): LOD1, LOD3, LOD2 with the triangles kept in kept_m190.py, the four shadow meshes, then vertices that
# differ only in what nobody reads are joined. LOD0 keeps its triangles. The tools are the monk's (mm7_m170_opus/scripts/reduce); far_rd.py keeps this project's own rings, lofts, unwrap and bake (scripts/far.py).
set -e; S=$(cd "$(dirname "$0")" && pwd); P=$(cd "$S/../.." && pwd); T=$P/../mm7_m170_opus/scripts/reduce; O=$P/../opus_wave/heavy3.sh; V=$P/../lod_repair_claude/venv/bin/python; W=$P/work/reduce; C=$W/cand; B=$W/before/source_mm7_m190.glb; J=$T/m190.json; out=${1:-$W/mm7_m190_final.glb}; mkdir -p $C
L1=L1_5300; $V $T/keep.py restore $S/kept_m190.py
$O 10 bash $S/step.sh $B 1 $L1 $C/M1.glb
$O 10 bash $S/step.sh $C/M1.glb 3 L3_1300 $C/M3.glb      # LOD3 before LOD2: the builder wants falling counts
$O 10 bash $S/step.sh $C/M3.glb 2 L2_1920 $C/M2.glb
bash $T/py.sh build_shadow.py $J $C/M2.glb $C/M.glb 0:S0_2500,1:S1_1300,2:S2_1000,3:S3_800
$V $P/../mm6_lch_opus/scripts/reduce/write_lod.py $C/M.glb $out M190 --weld 25 --merge-shadows
$V $T/corners.py $C/M.glb $out; sha256sum $out
