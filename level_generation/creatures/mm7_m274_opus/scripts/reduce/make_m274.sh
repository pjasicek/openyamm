#!/usr/bin/env bash
# make_m274.sh [out.glb]: the reduced mage from the heavy file of before 23 Dec 2026 (work/reduce/before/source_mm7_m274.glb): LOD1, LOD3, LOD2 with the triangles kept in kept_m274.py, the four shadow meshes, then vertices that differ only in what
# nobody reads are joined. LOD0 keeps its triangles. The tools are the monk's (mm7_m170_opus/scripts/reduce); step.sh keeps this project's own linings of LOD1 (layers1.py), unwrap and texture transfer.
set -e; S=$(cd "$(dirname "$0")" && pwd); P=$(cd "$S/../.." && pwd); T=$P/../mm7_m170_opus/scripts/reduce; O=$P/../opus_wave/heavy3.sh; V=$P/../lod_repair_claude/venv/bin/python; W=$P/work/reduce; C=$W/cand; B=$W/before/source_mm7_m274.glb; J=$T/m274.json; out=${1:-$W/mm7_m274_final.glb}; mkdir -p $C
$V $T/keep.py restore $S/kept_m274.py
$O 10 bash $S/step.sh $B 1 L1_3850 $C/M1.glb
$O 10 bash $S/step.sh $C/M1.glb 3 L3_1200 $C/M3.glb
$O 10 bash $S/step.sh $C/M3.glb 2 L2_2450 $C/M2.glb
bash $T/py.sh build_shadow.py $J $C/M2.glb $C/M.glb 0:S0_2100,1:S1_1200,2:S2_800,3:S3_500
$V $P/../mm6_lch_opus/scripts/reduce/write_lod.py $C/M.glb $out M274 --weld 25 --merge-shadows
$V $T/corners.py $C/M.glb $out; sha256sum $out
