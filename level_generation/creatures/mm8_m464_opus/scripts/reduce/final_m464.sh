#!/usr/bin/env bash
# final_m464.sh <out.glb> : the installed reduction (2026-12-23) from the model before it (work/reduce/before) and work/lod0.glb. LOD0 stays as it was. LOD1: m464/lod1_mix.sh. LOD2-3: project builder with the budgets of m464/m5.json, own maps, fitted back onto LOD0.
# Shadows: 0 = collapse of LOD0 (m464/lod1_i4.json), 1 = the new LOD2, 2 and 3 = coarser far meshes (s2.json, m1.json); shadow vertices joined. About 20 min when the three far builds are missing.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m464_opus; S=$P/scripts/reduce; C=$P/work/reduce; PY=$P/../claude_shared/gltf_venv/bin/python; B=$C/before/source/mm8_m464.glb; V=$C/v; W=$C/build; mkdir -p $W; export OPENBLAS_NUM_THREADS=2
for n in m5 s2 m1; do [ -f $V/$n/cand.glb ] || bash $S/m464_variant.sh $n; done
python3 -B $S/m464/parts.py; cp $S/m464/lod1_i4.json $W/; $PY -B $S/lod0.py $B $W/i4.glb $W/lod1_i4.json | tail -n 1
python3 -B $S/graft.py $B $W/p0.glb 1=$W/i4.glb:0 2=$V/m5/cand.glb 3=$V/m5/cand.glb > /dev/null; $PY -B $S/fit.py $W/p0.glb $W/p1.glb $P/work/lod/open.npz 1:3 2:5 3:8 | grep FIT
python3 -B $S/graft.py $B $W/p2.glb 2=$V/s2/cand.glb 3=$V/m1/cand.glb > /dev/null; $PY -B $S/fit.py $W/p2.glb $W/p3.glb $P/work/lod/open.npz 2:5 3:5 | grep FIT
python3 -B $S/graft.py $B $W/raw.glb 2=$W/p1.glb 3=$W/p1.glb s0=$W/p1.glb:c1 s1=$W/p1.glb:c2 s2=$W/p3.glb:c2 s3=$W/p3.glb:c3
python3 -B $S/weld.py $W/raw.glb $W/far.glb --shadows; bash $S/m464/lod1_mix.sh $W/far.glb "$1"; $PY -B $S/same.py $B "$1" | grep -v "^ "
