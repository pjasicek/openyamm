#!/usr/bin/env bash
# limit_test.sh <project folder> <model.glb> [primitive]: how many LOD0 triangles can leave before it can be seen close up? Free collapse of the whole LOD0 in poses of every clip; no point of the old surface (corners, edge middles,
# centres) may move, turn its shading or slide its texture further than the limit: 1 mm / 10 degrees / 1 mm ("not seen at 1,400 px body height"), then 2 mm / 15 degrees / 2.5 mm (already seen). Under 10 % in both: keep LOD0.
# [primitive]: number of the material part that must stay exact whatever the limit (the head: face, ears, hair; hands count on top), e.g. 1.
# Needs <project>/work/reduce/config.json with "node" (name of the LOD0 mesh) and "hz" (poses per second, 4). Installs and writes nothing but <project>/work/reduce/limit_*. About 2 minutes per limit.
set -euo pipefail; H=$(realpath "$(dirname "$0")"); P=$(realpath "$1"); G=$(realpath "$2"); W=$P/work/reduce; C=$H/../../..; export REDUCE_PROJECT=$P MP_TEX_MAX=70 MP_TEX_MEAN=25 OPENBLAS_NUM_THREADS=2
X=""; [[ -n ${3:-} ]] && X="\"exact\": [{\"prim\": $3}], "
echo "{\"parts\": false, $X"'"guard": {"d": 0.001, "deg": 10, "uv": 0.001}}' > $W/limit_1mm.json; echo "{\"parts\": false, $X"'"guard": {"d": 0.002, "deg": 15, "uv": 0.0025}}' > $W/limit_2mm.json
for n in 1mm 2mm; do $C/opus_wave/heavy3.sh 8 $C/claude_shared/gltf_venv/bin/python -W ignore $H/near.py $G $W/limit_$n.npz 100 $W/limit_$n.json > $W/limit_$n.txt 2>&1; echo "$n $(grep '^primitive' $W/limit_$n.txt | awk '{s+=$3} END {print s}') -> $(grep RESULT $W/limit_$n.txt | awk '{print $4}') triangles"; done
