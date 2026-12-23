#!/usr/bin/env bash
# far.sh <cfg>: LOD2 and LOD3 with the budgets of cfg/<cfg>.json from work/reduce/before/source_mm8_m424.glb -> work/reduce/cand/<cfg>.glb. LOD0, LOD1, clips stay byte for byte (verify.py proves it).
set -euo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; F=$P/../lod_repair_claude; PY="$F/venv/bin/python -W ignore -B"; export TMPDIR=$W/tmp RED=$S/cfg/$1.json LOD_LINING_FIX=0 OPENBLAS_NUM_THREADS=6; B=$W/build/$1; mkdir -p $B $W/cand $W/tmp
$PY $S/red_far.py $W/before/source_mm8_m424.glb M424 $B/built.glb 2:0.18,3:0.09 > $B/log.txt 2>&1 || { tail -5 $B/log.txt; exit 1; }
$PY $P/scripts/unwrap_far.py $B/built.glb M424 $B/bake 2:512,3:256 >> $B/log.txt 2>&1
$PY $P/scripts/transfer_far.py $B/built.glb M424 $B/bake >> $B/log.txt 2>&1
$PY $F/scripts/apply_bake.py $B/built.glb M424 $B/bake $B/baked.glb 2,3 >> $B/log.txt 2>&1
$PY $S/red_line.py $B/baked.glb $W/cand/$1.glb >> $B/log.txt; grep "BUDGET\|LOD[23] [0-9]" $B/log.txt
