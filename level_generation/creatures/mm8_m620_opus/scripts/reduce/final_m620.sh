#!/usr/bin/env bash
# final_m620.sh <out.glb>: the reduction candidate of 2026-12-23 from the model before it (work/reduce/before). LOD0 stays as it was. Tools: mm8_m464_opus/scripts/reduce (S).
# LOD1 = the old one without the triangles that no picture of any clip shows (a real collapse, k3.json / k4.json, opens slits at the cloth rims: 2,995 open rays against 692). LOD2 = a1.json, LOD3 = a5.json: the
# project's own far builders (strap repair, own maps) fitted back onto LOD0; the cap in a5 leaves room for the turned back faces that close the waist and trousers (cap 1600: 1,581 open rays).
# Shadows: 0 = k1.json, 1 = LOD2, 2 = LOD2 of a5.json, 3 = LOD3; doubles joined. About 25 min when the far builds are missing.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus; S=$P/../mm8_m464_opus/scripts/reduce; H=$P/scripts/reduce; Q=$P/work/reduce; W=$Q/build; B=$Q/before/source/mm8_m620.glb; PY=$P/../claude_shared/gltf_venv/bin/python; mkdir -p $W $Q/lod0; export OPENBLAS_NUM_THREADS=2
for n in a1 a5; do [ -f $Q/v/$n/cand.glb ] || bash $H/m620_variant.sh $n; done
$PY -B $H/parts.py; cp $Q/lod0/parts.npz $H/k1.json $W/; python3 -B $S/openness.py $B $W/open.npz
python3 -B $S/unseen.py $B $W/l1.glb --levels 1 --all --threads 4
for n in a1 a5; do $PY -B $S/fit.py $Q/v/$n/cand.glb $W/$n.glb $W/open.npz 2:5 3:8 | grep FIT; done
$PY -B $S/lod0.py $B $W/k1.glb $W/k1.json | tail -n 1; python3 -B $S/graft.py $B $W/g_k1.glb 1=$W/k1.glb:0 > /dev/null; $PY -B $S/fit.py $W/g_k1.glb $W/s0.glb $W/open.npz 1:3 | grep FIT
python3 -B $S/graft.py $B $W/raw.glb 1=$W/l1.glb 2=$W/a1.glb 3=$W/a5.glb s0=$W/s0.glb:c1 s1=$W/a1.glb:c2 s2=$W/a5.glb:c2 s3=$W/a5.glb:c3; python3 -B $S/weld.py $W/raw.glb "$1" --shadows
