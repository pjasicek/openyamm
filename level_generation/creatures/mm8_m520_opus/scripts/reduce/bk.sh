#!/usr/bin/env bash
# bk.sh <level> ...: textures of the far levels from LOD0 -> work/reduce/maps
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus; O=$P/work/reduce/${T:-}maps; mkdir -p $O; export OPENBLAS_NUM_THREADS=3; for l in "$@"; do [ -e $P/work/reduce/tmp/skip_${T:-}$l ] && continue; $P/../claude_shared/gltf_venv/bin/python -W ignore $P/scripts/reduce/bake.py $l $P/work/reduce/${T:-}u$l.npz $O > $P/work/reduce/tmp/${T:-}b$l.txt 2>&1 & done; wait; for l in "$@"; do tail -3 $P/work/reduce/tmp/${T:-}b$l.txt | cut -c1-400; done

