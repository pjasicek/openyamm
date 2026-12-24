#!/usr/bin/env bash
# lod1.sh <tag> <rest triangles>: LOD1 candidate -> work/reduce/cand/<tag>/mm8_m472.glb, filmed against work/reduce/before (tag old), numbers and sheet. Installs nothing.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m472_opus; W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; t=$1; mkdir -p $W/cand/$t
LOD1_REST=$2 LOD_OUT=$W/cand/$t/mm8_m472.glb bash $P/../opus_wave/heavy3.sh 8 $PY $P/scripts/lods.py > $W/$t.log 2>&1; grep "^LOD1\|WROTE\|Error" $W/$t.log
[[ -f $W/film/old/sf_550_L1.png ]] || $PY $P/scripts/reduce/film.py mm8_m472 old $W/before/mm8_m472.glb levels=1
$PY $P/scripts/reduce/film.py mm8_m472 $t $W/cand/$t/mm8_m472.glb levels=1
$PY $P/scripts/reduce/cmp.py mm8_m472 old $t 1 $W/sheets/lod1_$t.png
