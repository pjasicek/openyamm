#!/usr/bin/env bash
# final.sh [LOD1 triangles]: the reduced model from work/reduce/before/source_mm6_arc1.glb (the installed export of 2026-12-23) and work/lod0.glb, all steps -> work/reduce/cand/${OUT:-final}/{mm6_arc1,mm6_arc1_bow}.glb; the arrow stays as it is. Installs nothing.
# c = budgets of LOD2 and LOD3 with their turned copies of open back faces; b = lighter budgets, only its LOD3 shadow is used; lod1 = texture-aware collapse of LOD0, eyes and lids exact; then light shadows, the installed hair back at LOD1 (5,588 with it), the crown point of LOD3 lowered, shadow doubles joined.
set -euo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; K=$W/cand; E=$K/${OUT:-final}; T=${1:-5150}; mkdir -p $E
bash $S/far.sh c; bash $S/far.sh b; bash $S/lod1.sh $T; $PY $S/write_lod.py $K/c.glb $K/final_lod1.glb Archer --set 1=$W/build/lod1/tris.npz:$T | grep "LOD1 "
$PY $S/light_shadow.py $P $K/final_lod1.glb $K/final_shadow.glb Archer 0=$K/c.glb:2 1=$K/c.glb:2 2=$K/c.glb:3 3=$K/b.glb:3; $PY $S/hair_back.py $K/final_shadow.glb $W/before/source_mm6_arc1.glb $K/final_hair.glb 1; $PY $S/crown.py $K/final_hair.glb $K/final_crown.glb; $PY $P/../opus_wave/merge_shadow_doubles.py $K/final_crown.glb $E/mm6_arc1.glb
$P/../lod_repair_claude/venv/bin/python -W ignore -B $S/bow_lods.py $W/before/source_mm6_arc1_bow.glb $E/mm6_arc1_bow.glb q300,2,1 2,2,2 3,3,3 | grep vertices; cp $W/before/source_mm6_arc1_arrow.glb $E/mm6_arc1_arrow.glb; sha256sum $E/*.glb
