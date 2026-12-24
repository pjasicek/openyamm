#!/usr/bin/env bash
# build.sh <name> '<budget json per part, LOD1,LOD2,LOD3>' "<levels, e.g. l=1 l=2>" "<bow LOD1 LOD2 LOD3>" "<arrow LOD1 LOD2 LOD3>": candidate -> work/reduce/cand/<name>/. Levels not named are the installed ones (work/lod). SHADOW_FROM as in assemble.py. Installs nothing.
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m154_opus; W=$P/work/reduce; n=$1; B=$W/build/$n; O=$W/cand/$n; V="$P/../claude_shared/gltf_venv/bin/python -B -W ignore"; mkdir -p $B $O; export TMPDIR=$W/tmp LOD_DIR=$B
cp $P/work/lod/* $B/
[[ -z ${SHADOWS:-} ]] || cp $SHADOWS/shadow?.npz $B/      # SHADOWS=<folder of shadows.py>
[[ -z ${LOD1:-} ]] || cp $LOD1 $B/lod1.npz
[[ -z $3 ]] || OPENBLAS_NUM_THREADS=1 $P/../opus_wave/heavy3.sh 8 $P/../lod_repair_claude/venv/bin/python -B $P/scripts/lods.py "budget=$2" $3 | tee $B/lods.log | grep "^LOD"
$V $P/scripts/string_far.py $B
$P/../lod_repair_claude/venv/bin/python -B -W ignore $P/scripts/uv_inside.py $B/lod1.npz
$V $P/scripts/assemble.py $P/work/lod0.glb $O/mm7_m154.glb
$P/../lod_repair_claude/venv/bin/python -B -W ignore $P/scripts/reduce/props_far.py $W/before/source_mm7_m154_bow_opus.glb $O/mm7_m154_bow_opus.glb $4
$P/../lod_repair_claude/venv/bin/python -B -W ignore $P/scripts/reduce/props_far.py $W/before/source_mm7_m154_arrow_opus.glb $O/mm7_m154_arrow_opus.glb $5
$V $P/scripts/reduce/same.py $O
