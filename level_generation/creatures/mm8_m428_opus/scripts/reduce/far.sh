#!/usr/bin/env bash
# far.sh <cfg> [tail]: LOD2 and LOD3 with cfg/<cfg>.json from before/source_mm8_m428.glb -> cand/<cfg>.glb (LOD0, LOD1, clips stay; verify.py proves it)
set -euo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; F=$P/../lod_repair_claude; PY="$F/venv/bin/python -W ignore -B"; GP="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; mkdir -p $W/tmp $W/build/$1; export TMPDIR=$W/tmp RED=$S/cfg/$1.json LOD_CURVATURE_LEVELS=2 LOD_CURVATURE_WEIGHT=0 OPENBLAS_NUM_THREADS=6; B=$W/build/$1
{ [[ ${2:-} == tail ]] || {
$PY $S/red_far.py $W/before/source_mm8_m428.glb M428 $B/built.glb 2:0.18,3:0.09
$PY $P/scripts/unwrap_far.py $B/built.glb M428 $B/bake 2:512,3:256
$PY $P/scripts/transfer_far.py $B/built.glb M428 $B/bake
$PY $F/scripts/apply_bake.py $B/built.glb M428 $B/bake $B/baked.glb 2,3; }
cp $B/baked.glb $B/done.glb; $GP $S/unmark.py $B/done.glb; $GP $P/scripts/far_chin.py $B/done.glb; $GP $P/scripts/far_sink.py $B/done.glb; $GP $P/scripts/far_ears.py $B/done.glb; } > $B/log${2:-}.txt 2>&1 || { tail -5 $B/log${2:-}.txt; exit 1; }
$PY $S/red_fit.py $B/baked.glb $B/done.glb $W/cand/$1.glb
