#!/usr/bin/env bash
# liz_far.sh <out.glb> [budget.json]: LOD1-3 of the lizardman peasant with other budgets, by the project's own builder (work/lod is not touched)
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_lizardman_peasant_opus; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4 LOD_CURVATURE_WEIGHT=8 LOD_CURVATURE_LEVELS=1,2; [[ -n ${2:-} ]] && export LIZ_BUDGET=$2
$P/../opus_wave/heavy3.sh 8 $P/../lod_repair_claude/venv/bin/python -B $P/scripts/build_far.py $P/work/lod/lods.glb $1 | grep -v tone
