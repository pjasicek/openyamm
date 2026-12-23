#!/usr/bin/env bash
# far.sh <name> : LOD2 and LOD3 with the budgets of work/reduce/cand/<name>/far.json, on work/lod/lods.glb (or $SRC) -> work/reduce/cand/<name>/mm6_lch.glb
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_lch_opus; F=$R/level_generation/creatures/lod_repair_claude; H=$P/../opus_wave/heavy3.sh; D=$P/work/reduce/cand/$1; export TMPDIR=$P/work/tmp LCH_FAR=$D/far.json
[ "${2:-}" = line ] || (cd $F; LOD_REPAIR_PYTHON=$F/venv/bin/python LOD_REPAIR_RUN=lch_rd_$1 LOD_RENDER_CULL=1 LOD_CURVATURE_LEVELS=2 $H 10 $F/venv/bin/python -B $P/scripts/reduce/repair_noaudit.py --ladder c0.17/0.085 --source ${SRC:-$P/work/lod/lods.glb} mm6_lch > $D/repair.log 2>&1 || { tail -5 $D/repair.log; exit 1; })
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
cp $F/work/lch_rd_$1/mm6_lch/c17_8.glb $D/lined.glb; $F/venv/bin/python -B $P/scripts/prefit.py $D/lined.glb > $D/fit.log; $F/venv/bin/python -B $P/scripts/line.py $D/lined.glb > $D/line.log; python3 -B $P/../opus_wave/check_glb.py $D/lined.glb | grep -v LOOK > $D/check.log || true; mv $D/lined.glb $D/mm6_lch.glb; grep "FAIL\|_LOD" $D/check.log
