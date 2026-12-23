#!/usr/bin/env bash
# make_m170.sh [out.glb]: the reduced m170 from the heavy file of before 23 Dec 2026 (work/reduce/before/source_mm7_m170.glb, sha256 82b59055...). LOD1, LOD3, LOD2 with the triangles kept in kept_m170.py, the four shadow meshes, normals of the far levels
# fitted to LOD0's shading, then vertices that differ only in what nobody reads are joined. LOD0 keeps its triangles.
set -e; S=$(cd "$(dirname "$0")" && pwd); P=$(cd "$S/../.." && pwd); O=$P/../opus_wave/heavy3.sh; V=$P/../lod_repair_claude/venv/bin/python; C=$P/work/reduce/cand; B=$P/work/reduce/before/source_mm7_m170.glb; J=$S/m170.json; out=${1:-$P/work/reduce/mm7_m170_final.glb}; mkdir -p $C
$V $S/keep.py restore $S/kept_m170.py
$O 12 bash $S/steps.sh $B 1 L1_4130
$O 12 bash $S/steps.sh $C/L1_4130.glb 3 L3_850      # LOD3 before LOD2: the builder wants falling counts
$O 12 bash $S/steps.sh $C/L3_850.glb 2 L2_1750
bash $S/py.sh build_shadow.py $J $C/L2_1750.glb $C/Y0.glb 0:S0_2500,1:S1_1300,2:S2_800,3:S3_500
for l in 1 2 3; do bash $S/py.sh fit_normals.py $J $B $C/Y$((l-1)).glb $C/Y$l.glb $l; done
$V $P/../mm6_lch_opus/scripts/reduce/write_lod.py $C/Y3.glb $out M170 --weld ${WELD:-25} --merge-shadows
$V $S/corners.py $C/Y3.glb $out
