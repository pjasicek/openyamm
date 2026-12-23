#!/usr/bin/env bash
# far.sh <name> : LOD2 and LOD3 with the plan of plans/<name>.sh (FARSET = triangles per garment for scripts/build_far.py, HEAD = the head's share at LOD2/LOD3, FIT = fit.py's settings) on work/lod/lods.glb,
# then the three calmed clips of the installed model -> work/reduce/cand/<name>/mm8_m412.glb. The plan "installed" gives the installed far levels.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m412_opus; F=$R/level_generation/creatures/lod_repair_claude; H=$P/../opus_wave/heavy3.sh; S=$P/scripts/reduce; D=$P/work/reduce/cand/$1; O=$P/work/reduce/before/source_mm8_m412.glb; V=$F/venv/bin/python; mkdir -p $D; export TMPDIR=$P/work/reduce/tmp OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
FARSET='{}'; HEADSET='{}'; HEAD=0.17/0.09; FIT=''; source $S/plans/$1.sh; export FARSET HEADSET; export FARLIMIT=$(python3 -c "a, b = '$HEAD'.split('/'); print((float(a) + float(b)) / 2)")      # build_far.py tells LOD3 from LOD2 by the share
r=r$(python3 -c "a, b = '$HEAD'.split('/'); print(f'{round(float(a) * 100)}_{round(float(b) * 100)}')")
if [[ ${2:-} != fit ]]; then (builtin cd $F; LOD_REPAIR_PYTHON=$V LOD_REPAIR_RUN=m412_rd_$1 LOD_RENDER_CULL=1 LOD_CURVATURE_LEVELS=2 $H 10 $V -B $S/repair_noaudit.py --world mm8 --ladder $HEAD --source $P/work/lod/lods.glb mm8_m412 > $D/repair.log 2>&1) || { tail -5 $D/repair.log; exit 1; }; fi
cp $F/work/m412_rd_$1/mm8_m412/$r.glb $D/baked.glb
if [[ $FIT ]]; then $V -B $S/fit.py $D/baked.glb $D/fitted.glb "$FIT" > $D/fit.log; else cp $D/baked.glb $D/fitted.glb; fi
python3 -B $S/graft.py $D/fitted.glb $O $D/mm8_m412.glb Walking Running Sprint > $D/graft.log
python3 -B $P/../opus_wave/check_glb.py $D/mm8_m412.glb | grep "FAIL\|_LOD[23]:"
