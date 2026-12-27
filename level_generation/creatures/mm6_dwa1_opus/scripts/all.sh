#!/usr/bin/env bash
# all.sh [LOD1 LOD2 LOD3 S0 ...]: maps -> LOD0 -> LODs, then finish.sh: lighter LOD0 and second clip names (the named levels are collapsed again, the others keep their triangle lists) -> cooked candidate, all inside this project
P=$(dirname "$(dirname "$(readlink -f "$0")")"); export TMPDIR=$P/work/tmp PYTHONDONTWRITEBYTECODE=1; H="$P/../opus_wave/heavy3.sh 8"
$H bash $P/scripts/c_paint.sh compose > $P/work/logs/paint.log 2>&1 && grep -q tier_dwa1_dwa1_c $P/work/logs/paint.log || { echo PAINT FAILED; tail -5 $P/work/logs/paint.log; exit 1; }
$H $P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/lods.py "$@" > $P/work/logs/lods.log 2>&1 || { echo LODS FAILED; tail -5 $P/work/logs/lods.log; exit 1; }
bash $P/scripts/finish.sh > $P/work/logs/finish.log 2>&1 || { echo FINISH FAILED; tail -5 $P/work/logs/finish.log; exit 1; }
bash $P/scripts/candidate.sh > $P/work/logs/candidate.log 2>&1 || { echo CANDIDATE FAILED; tail -5 $P/work/logs/candidate.log; exit 1; }; tail -1 $P/work/logs/lods.log
